---
name: generating-flux-images
description: Generates images using BFL.ai FLUX.2 models via the generate_image.py tool. Use when the project needs real images: hero banners, product shots, section backgrounds, UI illustrations, or any visual asset. Activates on requests like "generate an image", "create a hero banner", "add product photos", or "I need images for the website".
---

# FLUX.2 Image Generation

## Tool

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '<JSON>' \
  --output ./path/to/image.png \
  --model flux-2-flex
```

Requires `BFL_API_KEY` env var. Stdout returns JSON — parse the `output` field for the saved path.

## Model selection

| Task | Model |
|---|---|
| Brand assets, typography, structured layouts | `flux-2-flex` **(default)** |
| Fast hero shots, natural language prompts | `flux-2-pro-preview` |
| Product/character consistency across variations | `flux-kontext-pro` |
| Reproducible output (pinned version) | `flux-2-pro` |

## Prompt format

Always pass a structured JSON object — never plain text for production assets.
The JSON is passed as a string to `--prompt`.

**Minimum viable prompt:**
```json
{
  "scene": "single sentence setting",
  "subjects": [{"description": "what/who", "position": "where", "action": "doing what"}],
  "style": "commercial product photography, crisp edges",
  "lighting": {"type": "studio softbox", "direction": "camera left", "mood": "neutral"},
  "camera": {"lens": "85mm", "f-number": "f/5.6", "angle": "eye level"},
  "color_palette": ["#HEX1", "#HEX2"],
  "background": "clean white seamless studio",
  "aspect_ratio": "16:9"
}
```

**Full schema** — add fields as needed:
```json
{
  "scene": "...",
  "subjects": [
    {
      "type": "Product | Person | Typography | UI Element",
      "description": "materials, textures, exact details",
      "pose": "stance or action",
      "position": "center foreground | background left | ...",
      "detail_preservation": "high",
      "color_match": "exact",
      "colors": ["#HEX"]
    }
  ],
  "style": "...",
  "lighting": {"type": "...", "direction": "...", "mood": "..."},
  "camera": {
    "lens": "24mm | 35mm | 50mm | 85mm | 200mm",
    "f-number": "f/1.4 to f/16",
    "ISO": 100,
    "angle": "eye level | low | high | overhead",
    "depth_of_field": "shallow | deep",
    "focus": "pin-sharp on ..."
  },
  "color_palette": ["#HEX1", "#HEX2", "#HEX3"],
  "mood": "clean | warm | dramatic | ...",
  "background": "explicit description of background",
  "composition": "rule of thirds | centered | symmetrical",
  "aspect_ratio": "16:9 | 1:1 | 9:16 | 4:5 | 3:2 | 21:9"
}
```

`aspect_ratio` auto-resolves dimensions. No need to pass `--width`/`--height` manually.

## Color control

Link HEX codes directly to the object they describe — vague references produce inconsistent results:

```json
// Good
"description": "backpack in deep forest green #1B4332 cordura, brass #D4A853 zippers"

// Bad
"color_palette": ["#1B4332"]  (with no link to what it applies to)
```

## Reference images (product/character consistency)

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '<JSON>' \
  --output ./assets/variant.png \
  --model flux-kontext-pro \
  --reference ./assets/product-front.jpg \
  --reference ./assets/product-angle.jpg
```

In the JSON prompt, reference images by index and describe exactly what to preserve:

```json
{
  "subjects": [{
    "description": "exact product from reference image 1, same geometry, label, and finish",
    "detail_preservation": "high",
    "color_match": "exact"
  }]
}
```

Max 8 references (`flux-2-flex`, `flux-2-pro`), max 10 (`flux-kontext-pro`).

## flex-only parameters

`flux-2-flex` accepts `--steps` (1–50) and `--guidance` (1.5–10):

```bash
--steps 50 --guidance 5.0    # Production (default — max detail)
--steps 15 --guidance 4.0    # Fast iteration / layout testing
--steps 50 --guidance 7.5    # Force strict JSON adherence
```

## Transparent background

```bash
--model flux-2-pro-preview --transparent-bg
```

Returns RGBA PNG. Only supported by `flux-2-pro` and `flux-2-pro-preview`.

## Reproducibility

Pass `--seed <integer>` to reproduce the exact same output given the same prompt.

---

## ⛔ Forbidden

**1. Never use negative prompts**
FLUX.2 does not support them. Describe what you want, not what you don't want.

| ❌ Wrong | ✅ Correct |
|---|---|
| `"negative": "blurry, low quality"` | `"style": "sharp focus, high micro-contrast, crisp edges"` |
| `"negative": "no text on wall"` | `"background": "completely blank wall, no text, no graphics"` |
| `"negative": "bad hands"` | `"subjects[0].action": "hands relaxed, naturally out of frame"` |

**2. Never use non-multiple-of-16 dimensions**
Tool auto-corrects, but set `aspect_ratio` in the JSON to avoid surprises.
Direct width/height overrides must be multiples of 16.

**3. Never omit `aspect_ratio`**
Always set it. An unset ratio defaults to 1:1 (1024×1024) which may crop your intended composition.

**4. Never use vague color descriptions**
`"blue background"` ≠ `"background #1E3A5F deep navy"`. Use HEX codes linked to specific objects.

**5. Never pass plain text for production assets**
Plain text prompts produce inconsistent results. Structured JSON is required.

**6. Never use `--steps` or `--guidance` with non-flex models**
These params are silently ignored on `flux-2-pro`, `flux-2-pro-preview`, `flux-kontext-pro`, `flux-2-max`.

---

## Concrete examples

See [EXAMPLES.md](EXAMPLES.md) for ready-to-use prompts covering:
- E-commerce product shot (1:1)
- Website hero banner with lifestyle scene (16:9)
- Product variant with reference images
- Transparent background cutout
- Typography / text-heavy asset
