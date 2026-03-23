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

## Model selection — PICK THE RIGHT MODEL FOR THE JOB

### Decision flow
1. **Need speed/low cost?** (thumbnails, previews, placeholders, batch) → **Klein**
2. **Need reference-image consistency?** → **Kontext**
3. **Need maximum quality?** → **Max**
4. **Need structured JSON control?** → **Flex** (default)
5. **Need transparent background?** → **Pro** or **Klein**

### Fast tier — sub-second, ~$0.01-0.02/megapixel — PLAIN TEXT PROMPTS ONLY
**Klein models do NOT support structured JSON prompts.** Pass a detailed descriptive plain-text string instead.

| Model | Speed | Best for |
|---|---|---|
| `flux-2-klein-4b` | <1s | Fastest & cheapest. Thumbnails, placeholders, rapid prototyping, batch generation. Use `--width 512 --height 512` for max speed. |
| `flux-2-klein-9b` | <1s | Better quality than 4b, still very fast. Small web images, social previews, icons. Supports transparent bg. |

**Klein prompt example** (plain text, NOT JSON):
```bash
python3 tools/image-generation/generate_image.py \
  --prompt 'A minimalist product shot of a green hiking backpack on a white studio background, soft studio lighting from the left, 85mm lens, sharp focus, commercial photography style' \
  --output ./assets/thumb.webp \
  --model flux-2-klein-9b \
  --width 512 --height 512
```

### Standard tier — 5-10s, $0.03-0.05 base
| Model | Speed | Best for |
|---|---|---|
| `flux-2-flex` **(default)** | 5-10s | Best for structured JSON prompts. Typography, brand colors, exact layout control. Only model with `--steps`/`--guidance`. |
| `flux-2-pro-preview` | 5-10s | Latest optimizations. Hero shots, natural language prompts. Supports transparent bg. |
| `flux-2-pro` | 5-10s | Pinned version. Use when seed reproducibility across sessions matters. Supports transparent bg. |
| `flux-kontext-pro` | 5-8s | Character/product consistency with reference images (up to 4 refs). |

### Premium tier — 5-10s, $0.07 base
| Model | Speed | Best for |
|---|---|---|
| `flux-2-max` | 5-10s | Highest quality. Grounding Search for real-world accuracy. Marketing hero images, print-quality. |
| `flux-kontext-max` | 5-10s | Best reference-image consistency + highest quality. Premium product/character variations. |

### Pricing details

**Pricing depends on output resolution + number of reference images.** Resolution is rounded UP to next megapixel (1MP = 1024x1024). Each reference image = 1MP. Max 4MP per image.

| Model | Prompt | 1st output MP | Extra output MP | Per ref image | 1MP no-ref example |
|---|---|---|---|---|---|
| `flux-2-klein-4b` | plain text | $0.014 | +$0.001 | $0.001 | **$0.014** |
| `flux-2-klein-9b` | plain text | $0.015 | +$0.002 | $0.002 | **$0.015** |
| `flux-2-pro` / `pro-preview` | JSON | $0.030 | +$0.015 | $0.015 | **$0.030** |
| `flux-kontext-pro` | JSON | ~$0.04 flat | — | — | **~$0.04** |
| `flux-2-flex` | JSON | $0.050/MP flat (output + input) | $0.050 | $0.050 | **$0.050** |
| `flux-2-max` | JSON | $0.070 | +$0.030 | $0.030 | **$0.070** |
| `flux-kontext-max` | JSON | ~$0.07 flat | — | — | **~$0.07** |

**Cost examples:**
- `klein-9b` 512x512 (1MP), no refs → **$0.015**
- `pro` 1024x1024 (1MP), no refs → **$0.030**
- `pro` 1024x1024 (1MP) + 4 refs → $0.030 + 4×$0.015 = **$0.090**
- `flex` 1440x816 (2MP), no refs → 2×$0.05 = **$0.100**
- `max` 1024x1024 (1MP) + 4 refs → $0.070 + 4×$0.030 = **$0.190**
- `max` 2048x2048 (4MP) + 4 refs → $0.070 + 3×$0.030 + 4×$0.030 = **$0.280**

### Quick reference: model → features

| Model | Prompt | Steps/Guidance | Transparent BG | Max Refs |
|---|---|---|---|---|
| `flux-2-klein-4b` | plain text | — | ✅ | 4 |
| `flux-2-klein-9b` | plain text | — | ✅ | 4 |
| `flux-2-flex` | JSON | ✅ | — | 8 |
| `flux-2-pro-preview` | JSON | — | ✅ | 8 |
| `flux-2-pro` | JSON | — | ✅ | 8 |
| `flux-kontext-pro` | JSON | — | — | 4 |
| `flux-kontext-max` | JSON | — | — | 4 |
| `flux-2-max` | JSON | — | — | 8 |

### Output formats
- **`png`** — lossless, supports transparency
- **`jpeg`** — smaller files, no transparency
- **`webp`** — smallest files, great for web (client-side conversion, requires `pip install Pillow`)

### Cost optimization rules — ALWAYS FOLLOW

**1. Resolution floor trap — never generate below 1MP for no reason.**
512x512 and 1024x1024 both cost exactly the same (1MP). If paying for 1MP, always generate at 1024x1024 to get full value. Only use smaller dimensions with Klein models for speed, not to save money.

**2. Flex-Max cost inversion — use Max instead of Flex at 2MP+.**
Flex charges flat $0.05/MP. Max charges $0.07 first MP + $0.03 each additional. At high resolutions, Max is CHEAPER and BETTER:

| Resolution | Flex cost | Max cost | Winner |
|---|---|---|---|
| 1MP (1024x1024) | $0.05 | $0.07 | Flex |
| 2MP (1440x816) | $0.10 | $0.10 | Tie |
| 3MP (1920x1080) | $0.15 | $0.13 | **Max saves 13%** |
| 4MP (2048x2048) | $0.20 | $0.16 | **Max saves 20%** |

**Rule: For images above 2MP that don't need `--steps`/`--guidance` control, prefer `flux-2-max` over `flux-2-flex`.** You get higher quality AND lower cost.

**3. Reference image collage packing — consolidate small refs.**
Each reference image is billed as MINIMUM 1MP, regardless of actual size. Five 200x200 thumbnails = 5MP billed ($0.15 on Max). But stitching them into one 1024x1024 collage = 1MP ($0.03 on Max). **80% savings.**
When multiple small reference images are needed, consider creating a single reference sheet first.

**4. Stay at megapixel boundaries.**
Billing rounds UP: 1025x1024 = 2MP (double the cost of 1024x1024). Always target exact MP boundaries:
- 1MP: 1024x1024, 1280x768, 1440x720
- 2MP: 1440x1024, 1920x1080
- Use `aspect_ratio` in JSON to auto-resolve to optimized dimensions.

**5. Multi-stage pipeline for iteration.**
Don't iterate with expensive models. Use this cascade:
1. **Ideation**: `klein-4b` at 1024x1024 ($0.014/image) — generate many variants fast
2. **Refinement**: `flex` with `--steps`/`--guidance` — finalize typography/layout
3. **Hero render**: `max` at final resolution — one final high-quality pass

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

Max 8 references (`flux-2-flex`, `flux-2-pro`, `flux-2-max`), max 4 (`flux-kontext-pro/max`, `flux-2-klein-*`).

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

Returns RGBA PNG. Supported by `flux-2-pro`, `flux-2-pro-preview`, `flux-2-klein-9b`, and `flux-2-klein-4b`.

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
