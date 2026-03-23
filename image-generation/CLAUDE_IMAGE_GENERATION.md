# Image Generation — BFL.ai FLUX.2 Tool

## Tool location
`tools/image-generation/generate_image.py`
Requires: `BFL_API_KEY` env var. Zero dependencies beyond Python stdlib.

---

## When to use
- Any website asset needing a real image: hero banners, product shots,
  section backgrounds, UI illustrations, team photos, icons
- Always prefer this over placeholder services

---

## Model selection — PICK THE RIGHT MODEL FOR THE JOB

### Decision flow
1. **Need speed/low cost?** (thumbnails, previews, placeholders, batch) → use **Klein** models
2. **Need reference-image consistency?** → use **Kontext** models
3. **Need maximum quality?** → use **Max** models
4. **Need structured JSON control?** → use **Flex** (default)
5. **Need transparent background?** → use **Pro** or **Klein**

### Fast tier — sub-second generation, ~$0.01-0.02/megapixel — PLAIN TEXT PROMPTS ONLY

**Klein models do NOT support structured JSON prompts.** Write a detailed descriptive plain-text string instead.
Use smaller dimensions (`--width 512 --height 512`) for maximum speed.

| Model | Speed | Best for |
|---|---|---|
| `flux-2-klein-4b` | <1s | Fastest & cheapest. 4B params. Good enough for previews and placeholders. |
| `flux-2-klein-9b` | <1s | Better quality than 4b, still sub-second. Small web images, social media, icons. Supports transparent bg. |

**Klein prompt example** (plain text, NOT JSON):
```bash
python3 tools/image-generation/generate_image.py \
  --prompt 'A minimalist product shot of a green hiking backpack on a white studio background, soft studio lighting from the left, 85mm lens, sharp focus, commercial photography style' \
  --output ./assets/thumb.webp \
  --model flux-2-klein-9b \
  --width 512 --height 512
```

### Standard tier — 5-10s generation, $0.03-0.05 base
Use for: production website assets, hero banners, product shots, brand materials.

| Model | Speed | Best for |
|---|---|---|
| `flux-2-flex` **(default)** | 5-10s | Best structured JSON prompt adherence. Typography, brand colors, exact layout control. Only model with `--steps`/`--guidance`. 32B params. |
| `flux-2-pro-preview` | 5-10s | Latest internal optimizations (rolling updates). Hero shots, natural language prompts. Supports transparent bg. 32B params. |
| `flux-2-pro` | 5-10s | Pinned snapshot — use when seed reproducibility across sessions matters. Supports transparent bg. 32B params. |
| `flux-kontext-pro` | 5-8s | Character/product consistency with reference images (up to 4 refs). |

### Premium tier — 5-10s generation, $0.07 base
Use for: marketing hero images, print-quality assets, maximum fidelity.

| Model | Speed | Best for |
|---|---|---|
| `flux-2-max` | 5-10s | Highest quality output. Grounding Search for real-world accuracy. 32B params. |
| `flux-kontext-max` | 5-10s | Best reference-image consistency + highest quality. Premium product/character variations. |

### Pricing details

**Pricing depends on output resolution + number of reference images.**
- Resolution is rounded UP to next megapixel (1MP = 1024x1024 pixels)
- Each reference image counts as 1MP regardless of actual size
- Images exceeding 4MP are resized down to 4MP

| Model | Params | Prompt | 1st output MP | Extra output MP | Per ref image | 1MP no-ref |
|---|---|---|---|---|---|---|
| `flux-2-klein-4b` | 4B | **plain text** | $0.014 | +$0.001 | $0.001 | **$0.014** |
| `flux-2-klein-9b` | 9B | **plain text** | $0.015 | +$0.002 | $0.002 | **$0.015** |
| `flux-2-pro` / `pro-preview` | 32B | JSON | $0.030 | +$0.015 | $0.015 | **$0.030** |
| `flux-kontext-pro` | — | JSON | ~$0.04 flat | — | included | **~$0.04** |
| `flux-2-flex` | 32B | JSON | $0.050/MP flat (output + input) | $0.050 | $0.050 | **$0.050** |
| `flux-2-max` | 32B | JSON | $0.070 | +$0.030 | $0.030 | **$0.070** |
| `flux-kontext-max` | — | JSON | ~$0.07 flat | — | included | **~$0.07** |

**Cost examples:**
- `klein-9b` 512x512, no refs → **$0.015**
- `pro` 1024x1024, no refs → **$0.030**
- `pro` 1024x1024 + 4 refs → $0.030 + 4×$0.015 = **$0.090**
- `flex` 1440x816 (2MP), no refs → 2×$0.05 = **$0.100**
- `max` 1024x1024 + 4 refs → $0.070 + 4×$0.030 = **$0.190**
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
- **`png`** — lossless, supports transparency (default)
- **`jpeg`** — smaller file size, no transparency, good for photos
- **`webp`** — smallest file size, excellent for web delivery (client-side conversion, requires `pip install Pillow`)

### Cost optimization rules — ALWAYS FOLLOW

**1. Resolution floor trap — never generate below 1MP for no reason.**
Billing uses ceiling rounding: 512x512 and 1024x1024 both bill as 1MP (same cost). If paying for 1MP, always generate at 1024x1024 to maximize pixel value. Only use smaller dimensions with Klein models when you need speed, not to save money.

**2. Flex-Max cost inversion — use Max instead of Flex above 2MP.**
Flex charges flat $0.05/MP. Max charges $0.07 first + $0.03 each additional. At higher resolutions, Max becomes CHEAPER:

| Output size | Billed MP | Flex cost | Max cost | Winner |
|---|---|---|---|---|
| 1024x1024 | 1MP | $0.05 | $0.07 | Flex cheaper |
| 1440x816 | 2MP | $0.10 | $0.10 | Tie |
| 1920x1080 | 2MP | $0.10 | $0.10 | Tie |
| ~1800x1800 | 3MP | $0.15 | $0.13 | **Max saves 13%** |
| 2048x2048 | 4MP | $0.20 | $0.16 | **Max saves 20%** |

**Rule: For images above 2MP that don't need `--steps`/`--guidance`, prefer `flux-2-max` over `flux-2-flex`.** Higher quality AND lower cost.

**3. Reference image collage packing — consolidate small refs.**
Each reference image = MINIMUM 1MP billed, regardless of actual size. Five 200x200 pixel thumbnails = 5MP billed. But stitching them into a single 1024x1024 collage = 1MP billed. **80% savings on input costs.**
When multiple small references are needed, create a single reference sheet before submitting.

**4. Stay at megapixel boundaries.**
Billing rounds UP aggressively: 1025x1024 pixels = 2MP billed (double the cost of 1024x1024). Always target exact MP boundaries:
- **1MP max**: 1024x1024, 1280x768, 1440x720 (stay under 1,048,576 total pixels)
- **2MP max**: 1440x1024, 1920x1080 (stay under 2,097,152 total pixels)
- Use `aspect_ratio` in the JSON prompt — it auto-resolves to optimized dimensions that respect these boundaries.

**5. Multi-stage pipeline for cost-efficient iteration.**
Never iterate with expensive models. Use this cascade:
1. **Ideation** → `flux-2-klein-4b` at 1024x1024 — $0.014/image, sub-second, generate 10-20 variants
2. **Refinement** → `flux-2-flex` with `--steps 50 --guidance 5.0` — finalize typography, layout, brand colors
3. **Hero render** → `flux-2-max` at final resolution — one high-quality pass on the validated composition

This approach means 20 ideation images + 3 refinements + 1 hero = ~$0.50 total instead of 24 × $0.07+ = $1.68+ with Max for everything.

---

## Basic call

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '<FLUX_JSON>' \
  --output ./public/images/hero.png
```

The tool prints JSON to stdout on success:
```json
{
  "success": true,
  "output": "./public/images/hero.png",
  "model": "flux-2-flex",
  "dimensions": "1440x816",
  "format": "png",
  "steps": 50,
  "guidance": 5.0,
  "task_id": "abc-123"
}
```

---

## Reference images (character/product consistency)

Pass reference images (local paths or URLs). Max 8 refs (pro/flex/max), max 4 (kontext/klein).
**Describe their role explicitly in the JSON prompt.**

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '<FLUX_JSON>' \
  --output ./assets/product-variant.png \
  --model flux-kontext-pro \
  --reference ./assets/product-studio.jpg \
  --reference ./assets/product-angle.jpg
```

In the JSON prompt reference them by index:
```json
{
  "scene": "product from image 1 placed on a marble kitchen counter, morning light",
  "subjects": [{
    "type": "Product",
    "description": "The exact product from reference image 1, same geometry and label",
    "position": "center foreground",
    "action": "resting on surface",
    "detail_preservation": "high"
  }]
}
```

---

## Writing the Flux 2 JSON prompt

FLUX.2 natively parses structured JSON passed as the prompt string.
**Always use this format** — it gives deterministic, brand-consistent results.

### CRITICAL: No negative prompts
FLUX.2 does not support negative prompts. Use constructive, positive language only.

| ❌ Don't | ✅ Do instead |
|---|---|
| `"negative": "blurry"` | `"style": "sharp focus, high micro-contrast, crisp edges"` |
| `"negative": "no text"` | `"background": "clean, completely blank, no text or graphics"` |
| `"negative": "bad hands"` | `"subjects[0].action": "hands relaxed, resting naturally out of frame"` |

### Full schema

```json
{
  "scene": "Overall setting, environment, atmosphere",
  "subjects": [
    {
      "type": "Primary Subject",
      "description": "Detailed physical attributes, materials, textures",
      "pose": "Specific action or stance",
      "position": "Placement (center foreground, background left, etc.)",
      "color_match": "exact",
      "detail_preservation": "high",
      "colors": ["#HEX1", "#HEX2"]
    }
  ],
  "style": "Ultra-realistic commercial photography, crisp edges, high micro-contrast",
  "color_palette": ["#HEX1", "#HEX2", "#HEX3"],
  "lighting": {
    "type": "natural window | studio softbox | three-point | golden hour | dramatic",
    "direction": "camera left | backlit | rim | overhead",
    "mood": "warm | cool | neutral | dramatic"
  },
  "camera": {
    "lens": "85mm",
    "angle": "eye level | low angle | high angle | overhead",
    "f-number": "f/1.8",
    "ISO": 100,
    "depth_of_field": "shallow, background smoothly blurred",
    "focus": "pin-sharp on subject eyes"
  },
  "mood": "professional, clean, premium",
  "background": "Simple neutral studio, no distracting elements, clean and unblemished",
  "composition": "rule of thirds | symmetrical | golden ratio",
  "aspect_ratio": "16:9"
}
```

### Color control
Always use exact HEX codes — never vague color names.
Link the hex to a specific object explicitly:

```json
{
  "color_palette": ["#1B4332", "#FFFFFF", "#D4A853"],
  "subjects": [{
    "description": "backpack with deep forest green #1B4332 cordura fabric, brass #D4A853 zippers"
  }],
  "background": "clean white #FFFFFF seamless studio surface"
}
```

### Aspect ratio → dimensions (auto-resolved)

| Ratio | Pixels | Use for |
|---|---|---|
| `16:9` | 1440×816 | Hero banners, desktop |
| `1:1` | 1024×1024 | Product shots, social |
| `9:16` | 816×1440 | Mobile hero, stories |
| `4:5` | 896×1120 | Portrait, Instagram |
| `3:2` | 1200×800 | Blog headers |
| `21:9` | 1680×720 | Cinematic banners |

---

## flex-only parameters

`flux-2-flex` exposes `--steps` and `--guidance` for fine control:

```bash
# Max detail (default, best for production)
--steps 50 --guidance 5.0

# Quick iteration / layout testing
--steps 15 --guidance 4.0

# Force strict JSON adherence (may reduce photorealism)
--steps 50 --guidance 7.5
```

---

## Transparent background (product cutouts)

Supported by: `flux-2-pro`, `flux-2-pro-preview`, `flux-2-klein-9b`, `flux-2-klein-4b`.

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '<JSON>' \
  --output ./assets/product-cutout.png \
  --model flux-2-pro-preview \
  --transparent-bg
```

---

## Full examples

### E-commerce product hero
```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "minimalist studio product shot",
    "subjects": [{
      "type": "Product",
      "description": "premium hiking backpack, deep forest green #1B4332 cordura, brass zippers",
      "position": "center",
      "detail_preservation": "high"
    }],
    "style": "commercial product photography, crisp edges, no motion blur",
    "color_palette": ["#1B4332", "#FFFFFF"],
    "lighting": {"type": "studio softbox", "direction": "camera left 45deg", "mood": "clean neutral"},
    "camera": {"lens": "85mm", "f-number": "f/5.6", "ISO": 100, "angle": "eye level"},
    "background": "pure white seamless studio surface, subtle soft shadow beneath product",
    "composition": "centered, rule of thirds",
    "aspect_ratio": "1:1"
  }' \
  --output ./public/images/product-hero.png \
  --model flux-2-flex \
  --steps 50 --guidance 5.0
```

### Lifestyle hero banner with brand colors
```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "modern workspace, large windows overlooking Croatian coast",
    "subjects": [{
      "type": "Person",
      "description": "professional woman, late 20s, business casual, focused at minimal desk",
      "position": "center frame, rule of thirds",
      "detail_preservation": "high"
    }],
    "style": "lifestyle photography, editorial, natural and authentic",
    "color_palette": ["#0F172A", "#3B82F6", "#F8FAFC"],
    "lighting": {"type": "natural window light", "direction": "camera left", "mood": "warm golden hour"},
    "camera": {"lens": "35mm", "f-number": "f/1.8", "ISO": 200, "depth_of_field": "shallow"},
    "background": "bright office interior, coastal view, soft and out of focus",
    "aspect_ratio": "16:9"
  }' \
  --output ./public/images/hero-banner.png \
  --model flux-2-flex
```

### Product variant consistency (with reference)
```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "product from image 1 on a polished concrete desk in architectural office",
    "subjects": [{
      "type": "Product",
      "description": "exact product from reference image 1, same geometry, label, and finish",
      "position": "foreground center",
      "detail_preservation": "high",
      "color_match": "exact"
    }],
    "style": "commercial lifestyle photography, architectural context",
    "lighting": {"type": "natural diffused", "direction": "overhead left", "mood": "cool neutral"},
    "camera": {"lens": "50mm", "f-number": "f/4", "angle": "slight high angle"},
    "background": "polished concrete surface, minimal modern interior, blurred",
    "aspect_ratio": "16:9"
  }' \
  --output ./public/images/product-lifestyle.png \
  --model flux-kontext-pro \
  --reference ./assets/product-studio.jpg
```

---

## Rules
1. **Always write a full JSON prompt** — never pass plain text for production assets (except Klein models which require plain text)
2. **Always use HEX codes** — link them explicitly to the object they describe
3. **Always set `aspect_ratio`** in the JSON — tool auto-resolves pixels to optimized MP boundaries
4. **No negative prompts** — describe what you want positively
5. **Match the site's design system** — pull exact HEX values from design tokens
6. **Parse the `output` field** from the tool's JSON stdout for the saved file path
7. **Pick the right model** — use Klein for speed/cost, Flex for JSON control, Pro for transparent bg, Kontext for consistency, Max for best quality
8. **Use Klein for small/fast images** — thumbnails, previews, placeholders don't need premium models. Use `--model flux-2-klein-9b --width 512 --height 512`
9. **Use webp for web delivery** — `--format webp` produces smaller files (requires Pillow)
10. **Use Max over Flex at 2MP+** — Max becomes cheaper AND better above 2MP due to tiered pricing
11. **Consolidate reference images** — each ref = minimum 1MP billed. Stitch small refs into one 1024x1024 sheet to save 80%+
12. **Never generate below 1MP to save money** — 512x512 costs the same as 1024x1024 (both = 1MP). Always fill the MP boundary
13. **Iterate cheap, render expensive** — use Klein for ideation ($0.014), Flex for refinement, Max for final hero render
