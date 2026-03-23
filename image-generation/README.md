# Image Generation — FLUX.2 Tool

Generate images using [BFL.ai](https://bfl.ai/) FLUX.2 models directly from Claude Code. Supports product shots, hero banners, lifestyle scenes, transparent cutouts, and more.

## Features

- **8 models** across 3 tiers — from sub-second thumbnails to premium marketing assets
- Structured JSON prompts for deterministic, brand-consistent results (32B models)
- Plain-text prompts for fast/cheap generation (Klein models)
- Reference images for product/character consistency
- Transparent backgrounds (Pro, Klein)
- Output formats: PNG, JPEG, WebP
- Auto aspect ratio to pixel resolution mapping
- Zero required dependencies beyond Python stdlib

## Prerequisites

- Python 3.10+
- A [BFL.ai API key](https://api.bfl.ml/)

### Optional

- **[Pillow](https://pillow.readthedocs.io/)** — required for WebP output format

```bash
pip install Pillow
```

WebP produces significantly smaller files than PNG, ideal for web delivery. Without Pillow, the tool falls back to PNG and prints a warning.

## Setup

Set your API key:

```bash
export BFL_API_KEY="your-key-here"
```

Then follow the [main README](../README.md#installation) for global or project-level install.

## Quick usage

**Production asset (JSON prompt, standard tier):**
```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{"scene": "studio product shot", "subjects": [{"description": "white ceramic mug"}], "aspect_ratio": "1:1"}' \
  --output ./images/mug.png
```

**Quick thumbnail (plain text, fast tier):**
```bash
python3 tools/image-generation/generate_image.py \
  --prompt 'A white ceramic mug on a clean studio background, soft lighting, commercial photography' \
  --output ./images/thumb.webp \
  --model flux-2-klein-9b \
  --width 512 --height 512
```

## Models

### Fast tier — sub-second

Plain text prompts only. Best for thumbnails, previews, placeholders, batch generation.

| Model | Speed | Transparent BG | Max Refs | Base cost (1MP) |
|-------|-------|----------------|----------|-----------------|
| `flux-2-klein-4b` | <1s | Yes | 4 | $0.014 |
| `flux-2-klein-9b` | <1s | Yes | 4 | $0.015 |

### Standard tier — 5-10s

JSON structured prompts. Best for production website assets, hero banners, brand materials.

| Model | Speed | Transparent BG | Max Refs | Base cost (1MP) | Key feature |
|-------|-------|----------------|----------|-----------------|-------------|
| `flux-2-pro` / `pro-preview` | 5-10s | Yes | 8 | $0.030 | Cheapest JSON model, transparent bg |
| `flux-kontext-pro` | 5-8s | — | 4 | ~$0.04 | Character/product consistency |
| `flux-2-flex` **(default)** | 5-10s | — | 8 | $0.050 | `--steps`/`--guidance` control, best text rendering |

### Premium tier — 5-10s

JSON structured prompts. Best for marketing hero images, print-quality, maximum fidelity.

| Model | Speed | Transparent BG | Max Refs | Base cost (1MP) | Key feature |
|-------|-------|----------------|----------|-----------------|-------------|
| `flux-2-max` | 5-10s | — | 8 | $0.070 | Highest quality + Grounding Search |
| `flux-kontext-max` | 5-10s | — | 4 | ~$0.07 | Best reference-image consistency |

### Pricing

Cost depends on **output resolution + reference images**, not just a flat rate.

- Resolution is rounded UP to next megapixel (1MP = 1024x1024 = 1,048,576 pixels)
- Each reference image counts as minimum 1MP regardless of actual size
- Most models charge a **higher rate for the 1st MP** and a lower rate for additional MPs
- Images exceeding 4MP are resized down to 4MP before processing
- See [CLAUDE_IMAGE_GENERATION.md](CLAUDE_IMAGE_GENERATION.md) for detailed pricing formulas and cost examples

### Cost optimization tips

1. **Resolution floor trap**: 512x512 costs the same as 1024x1024 (both = 1MP). Always generate at full MP boundary to maximize value.

2. **Flex-Max inversion at 2MP+**: At 3MP+, `flux-2-max` is actually cheaper than `flux-2-flex` — AND higher quality. Flex's flat $0.05/MP overtakes Max's tiered $0.07 + $0.03/MP.

3. **Reference image collage**: Each ref = minimum 1MP billed. Five tiny thumbnails = 5MP. Stitch them into one 1024x1024 sheet = 1MP. 80% savings.

4. **Multi-stage pipeline**: Iterate with `klein-4b` ($0.014), refine with `flex`, final render with `max`. Don't use expensive models for ideation.

## Output formats

| Format | Support | Notes |
|--------|---------|-------|
| **PNG** | Native (API) | Lossless, supports transparency. Default. |
| **JPEG** | Native (API) | Smaller files, no transparency. |
| **WebP** | Client-side conversion | Smallest files, great for web. Requires `pip install Pillow`. |

Use `--format webp` or name your output file `.webp` — the tool downloads PNG from the API and converts automatically.

## Files

| File | Purpose |
|------|---------|
| `generate_image.py` | The tool script |
| `SKILL.md` | Claude Code skill definition — copy to `.claude/skills/` |
| `CLAUDE_IMAGE_GENERATION.md` | Detailed instructions Claude Code reads at runtime |
| `EXAMPLES.md` | Ready-to-use prompt examples |
