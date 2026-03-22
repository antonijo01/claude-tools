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

## Model selection

| Model | Use when | Upsampling |
|---|---|---|
| `flux-2-flex` **(default)** | JSON prompts, typography, brand colors, exact control | `prompt_upsampling=false` |
| `flux-2-pro-preview` | Hero shots, fast natural language generation | `disable_pup=true` |
| `flux-2-pro` | Same as preview but pinned — use when seed reproducibility matters | `disable_pup=true` |
| `flux-kontext-pro` | Character/product consistency across variations | — |
| `flux-2-max` | Maximum quality | — |

**Default is `flux-2-flex`** — it's best for structured JSON prompts.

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

Pass up to 8 reference images (local paths or URLs).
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
1. **Always write a full JSON prompt** — never pass plain text for production assets
2. **Always use HEX codes** — link them explicitly to the object they describe
3. **Always set `aspect_ratio`** in the JSON — tool auto-resolves pixels
4. **No negative prompts** — describe what you want positively
5. **Match the site's design system** — pull exact HEX values from design tokens
6. **Parse the `output` field** from the tool's JSON stdout for the saved file path
7. **flux-2-flex is default** — switch to `flux-kontext-pro` when reference images are needed
