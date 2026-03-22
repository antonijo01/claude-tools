#!/usr/bin/env python3
"""
BFL.ai FLUX.2 Image Generation Tool for Claude Code
────────────────────────────────────────────────────
Usage:
  generate_image.py --prompt '<json>' --output ./assets/hero.png [options]

Claude passes a rich inner JSON prompt (FLUX.2 structured format).
The tool handles the full async flow: submit → poll → download.

Requires: BFL_API_KEY env var
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# ── Model registry ────────────────────────────────────────────────────────────

MODELS: dict[str, dict[str, Any]] = {
    "flux-2-pro-preview": {
        "endpoint": "https://api.bfl.ai/v1/flux-2-pro-preview",
        "supports_steps": False,
        "supports_guidance": False,
        "supports_transparent_bg": True,
        "max_refs": 8,
        "upsampling_param": "disable_pup",
    },
    "flux-2-pro": {
        "endpoint": "https://api.bfl.ai/v1/flux-2-pro",
        "supports_steps": False,
        "supports_guidance": False,
        "supports_transparent_bg": True,
        "max_refs": 8,
        "upsampling_param": "disable_pup",
    },
    "flux-2-flex": {
        "endpoint": "https://api.bfl.ai/v1/flux-2-flex",
        "supports_steps": True,
        "supports_guidance": True,
        "supports_transparent_bg": False,
        "max_refs": 8,
        "upsampling_param": "prompt_upsampling",
    },
    "flux-kontext-pro": {
        "endpoint": "https://api.bfl.ai/v1/flux-kontext-pro",
        "supports_steps": False,
        "supports_guidance": False,
        "supports_transparent_bg": False,
        "max_refs": 10,
        "upsampling_param": None,
    },
    "flux-2-max": {
        "endpoint": "https://api.bfl.ai/v1/flux-2-max",
        "supports_steps": False,
        "supports_guidance": False,
        "supports_transparent_bg": False,
        "max_refs": 8,
        "upsampling_param": None,
    },
}

ASPECT_RATIOS: dict[str, tuple[int, int]] = {
    "1:1":  (1024, 1024),
    "16:9": (1440, 816),
    "9:16": (816, 1440),
    "4:5":  (896, 1120),
    "5:4":  (1120, 896),
    "3:2":  (1200, 800),
    "2:3":  (800, 1200),
    "4:3":  (1024, 768),
    "3:4":  (768, 1024),
    "21:9": (1680, 720),
    "3:1":  (1536, 512),
}

RESULT_URL = "https://api.bfl.ai/v1/get_result"


# ── Helpers ───────────────────────────────────────────────────────────────────

def nearest_multiple_of_16(n: int) -> int:
    return max(64, (n // 16) * 16)


def validate_dimensions(w: int, h: int) -> tuple[int, int]:
    w16, h16 = nearest_multiple_of_16(w), nearest_multiple_of_16(h)
    if w16 != w or h16 != h:
        print(f"  ⚠️  Dimensions adjusted to ×16: {w}×{h} → {w16}×{h16}", file=sys.stderr)
    return w16, h16


def resolve_dimensions(prompt_data: dict, width_arg: int | None, height_arg: int | None) -> tuple[int, int]:
    if width_arg and height_arg:
        return validate_dimensions(width_arg, height_arg)
    ar = prompt_data.get("aspect_ratio")
    if isinstance(ar, str) and ar in ASPECT_RATIOS:
        return ASPECT_RATIOS[ar]
    w, h = prompt_data.get("width"), prompt_data.get("height")
    if w and h:
        return validate_dimensions(int(w), int(h))
    return 1024, 1024


def parse_prompt(raw: str) -> tuple[str, dict]:
    stripped = raw.strip()
    try:
        data = json.loads(stripped)
        return json.dumps(data, ensure_ascii=False), data
    except json.JSONDecodeError:
        return stripped, {}


def load_reference_image(ref: str) -> str:
    """URL → returned as-is. Local file → base64 encoded string."""
    if ref.startswith("http://") or ref.startswith("https://"):
        return ref
    p = Path(ref)
    if not p.exists():
        raise FileNotFoundError(f"Reference image not found: {ref}")
    return base64.b64encode(p.read_bytes()).decode("ascii")


# ── HTTP (stdlib only) ────────────────────────────────────────────────────────

def http_post(url: str, payload: dict, api_key: str) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json", "x-key": api_key},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code}: {err_body}") from e


def http_get(url: str, api_key: str) -> dict:
    req = urllib.request.Request(
        url, method="GET",
        headers={"accept": "application/json", "x-key": api_key},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def poll_result(submit_response: dict, api_key: str,
                poll_interval: float = 2.0, timeout: int = 300) -> str:
    """
    Poll until status == 'Ready'. Handles polling_url (current BFL contract)
    and falls back to get_result?id= if polling_url is absent.
    Returns the sample image URL.
    """
    polling_url = submit_response.get("polling_url")
    if not polling_url:
        request_id = submit_response.get("id")
        if not request_id:
            raise RuntimeError(f"No polling_url or id in response: {submit_response}")
        polling_url = f"{RESULT_URL}?id={request_id}"

    deadline = time.time() + timeout
    while time.time() < deadline:
        result = http_get(polling_url, api_key)
        status = result.get("status", "")

        if status == "Ready":
            sample = result.get("result", {}).get("sample")
            if not sample:
                raise RuntimeError(f"Ready but no sample URL: {result}")
            return sample

        if status in ("Error", "Failed", "Content Moderated", "Request Moderated"):
            raise RuntimeError(f"Generation failed — status '{status}': {result}")

        print(f"  ⏳ {status or 'Pending'}… retrying in {poll_interval}s", file=sys.stderr)
        time.sleep(poll_interval)

    raise TimeoutError(f"Timed out after {timeout}s")


def download_image(image_url: str, output_path: str) -> None:
    """Download immediately — BFL delivery URLs expire in 10 minutes."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(image_url, output_path)


# ── CLI ───────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate images via BFL.ai FLUX.2 from Claude Code",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Model guide:
  flux-2-flex         BEST FOR JSON PROMPTS (default). Exposes --steps/--guidance.
                      Use for brand assets, typography, structured layouts.
  flux-2-pro-preview  Latest pro. Natural language + JSON. Fast. Internal optimisation.
  flux-2-pro          Pinned pro snapshot. Use when reproducibility matters.
  flux-kontext-pro    Character/product consistency. Accepts up to 10 reference images.
  flux-2-max          Maximum quality + Grounding Search.

Reference images (--reference / -r):
  Local files auto-encoded to base64. URLs passed through.
  Describe their role in the JSON prompt:
    "subject from image 1, outfit from image 2, background from image 3"
  Max 8 refs (10 for flux-kontext-pro).

Dimensions:
  MUST be multiples of 16 — tool auto-adjusts.
  Set aspect_ratio inside the JSON prompt for auto resolution mapping.

Upsampling:
  Disabled by default for exact JSON adherence (--allow-upsampling to enable).
        """,
    )

    parser.add_argument("--prompt", "-p", required=True,
        help="FLUX.2 inner JSON prompt or plain text")
    parser.add_argument("--output", "-o", required=True,
        help="Output file path, e.g. ./assets/hero.png")
    parser.add_argument("--model", "-m", default="flux-2-flex",
        choices=list(MODELS.keys()),
        help="FLUX.2 model (default: flux-2-flex)")
    parser.add_argument("--width", type=int, default=None)
    parser.add_argument("--height", type=int, default=None)
    parser.add_argument("--steps", type=int, default=50,
        help="Steps 1–50 (flex only, default 50 = max detail)")
    parser.add_argument("--guidance", type=float, default=5.0,
        help="Guidance 1.5–10 (flex only, default 5.0)")
    parser.add_argument("--reference", "-r", action="append", default=[],
        metavar="IMG",
        help="Reference image (local path or URL). Repeat for multiple.")
    parser.add_argument("--transparent-bg", action="store_true",
        help="RGBA PNG with transparent background (pro/pro-preview only)")
    parser.add_argument("--allow-upsampling", action="store_true",
        help="Enable prompt upsampling (disabled by default)")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--safety-tolerance", type=int, default=2,
        choices=range(0, 7), metavar="{0-6}")
    parser.add_argument("--format", default=None, choices=["png", "jpeg"])
    parser.add_argument("--poll-interval", type=float, default=2.0)
    parser.add_argument("--timeout", type=int, default=300)

    args = parser.parse_args()

    api_key = os.environ.get("BFL_API_KEY")
    if not api_key:
        print("❌ BFL_API_KEY not set. Run: export BFL_API_KEY=your_key", file=sys.stderr)
        sys.exit(1)

    cfg = MODELS[args.model]

    if len(args.reference) > cfg["max_refs"]:
        print(f"❌ {args.model} supports max {cfg['max_refs']} reference images.", file=sys.stderr)
        sys.exit(1)

    prompt_str, prompt_data = parse_prompt(args.prompt)
    width, height = resolve_dimensions(prompt_data, args.width, args.height)

    out_ext = Path(args.output).suffix.lower()
    if args.format:
        output_format = args.format
    elif out_ext in (".jpg", ".jpeg"):
        output_format = "jpeg"
    else:
        output_format = "png"

    payload: dict[str, Any] = {
        "prompt": prompt_str,
        "width": width,
        "height": height,
        "safety_tolerance": args.safety_tolerance,
        "output_format": output_format,
    }

    if args.seed is not None:
        payload["seed"] = args.seed

    # Upsampling control (inverted param naming per model)
    up_param = cfg["upsampling_param"]
    if up_param == "disable_pup":
        payload["disable_pup"] = not args.allow_upsampling
    elif up_param == "prompt_upsampling":
        payload["prompt_upsampling"] = args.allow_upsampling

    # steps/guidance — flex only
    if cfg["supports_steps"]:
        payload["steps"] = max(1, min(50, args.steps))
    if cfg["supports_guidance"]:
        payload["guidance"] = max(1.5, min(10.0, args.guidance))

    # Transparent background
    if args.transparent_bg:
        if cfg["supports_transparent_bg"]:
            payload["transparent_bg"] = True
            payload["output_format"] = "png"
            output_format = "png"
        else:
            print(f"  ⚠️  --transparent-bg not supported by {args.model}, ignored.", file=sys.stderr)

    # Reference images
    if args.reference:
        print(f"  📎 Loading {len(args.reference)} reference image(s)…", file=sys.stderr)
        for i, ref in enumerate(args.reference, start=1):
            key = "input_image" if i == 1 else f"input_image_{i}"
            try:
                payload[key] = load_reference_image(ref)
                label = Path(ref).name if not ref.startswith("http") else ref[:70]
                print(f"     [{i}] {label}", file=sys.stderr)
            except FileNotFoundError as e:
                print(f"❌ {e}", file=sys.stderr)
                sys.exit(1)

    # Submit
    up_status = "on" if args.allow_upsampling else "off"
    ref_info = f" | {len(args.reference)} ref(s)" if args.reference else ""
    print(
        f"🚀 {args.model} | {width}×{height} | {output_format} | upsampling={up_status}{ref_info}",
        file=sys.stderr,
    )
    if cfg["supports_steps"]:
        print(f"   steps={payload['steps']} | guidance={payload['guidance']}", file=sys.stderr)

    submit_response = http_post(cfg["endpoint"], payload, api_key)
    print(f"   Task: {submit_response.get('id', '?')}", file=sys.stderr)

    # Poll
    image_url = poll_result(submit_response, api_key,
                            poll_interval=args.poll_interval, timeout=args.timeout)

    # Download immediately (10-min expiry)
    print(f"⬇️  Saving → {args.output}", file=sys.stderr)
    download_image(image_url, args.output)

    result: dict[str, Any] = {
        "success": True,
        "output": args.output,
        "model": args.model,
        "dimensions": f"{width}x{height}",
        "format": output_format,
        "task_id": submit_response.get("id"),
        "source_url": image_url,
    }
    if cfg["supports_steps"]:
        result["steps"] = payload["steps"]
        result["guidance"] = payload["guidance"]
    if args.seed is not None:
        result["seed"] = args.seed
    if args.reference:
        result["references_used"] = len(args.reference)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
