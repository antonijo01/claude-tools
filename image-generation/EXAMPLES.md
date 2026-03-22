# FLUX.2 Image Generation — Examples

Copy, adapt, and pass as `--prompt '<JSON>'`.

---

## 1. E-commerce product shot (1:1)

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "minimalist studio product shot, white seamless backdrop",
    "subjects": [{
      "type": "Product",
      "description": "premium hiking backpack, deep forest green #1B4332 cordura fabric, brass #D4A853 zippers, ergonomic shoulder straps",
      "position": "center frame",
      "action": "standing upright, slightly angled 30 degrees",
      "detail_preservation": "high",
      "color_match": "exact"
    }],
    "style": "commercial product photography, crisp edges, high micro-contrast, no motion blur",
    "lighting": {"type": "studio softbox", "direction": "camera left 45 degrees", "mood": "clean neutral professional"},
    "camera": {"lens": "85mm", "f-number": "f/5.6", "ISO": 100, "angle": "eye level", "focus": "pin-sharp on entire product"},
    "color_palette": ["#1B4332", "#D4A853", "#FFFFFF"],
    "background": "pure white #FFFFFF seamless studio surface, subtle soft shadow directly beneath product",
    "composition": "centered, slight negative space on all sides",
    "aspect_ratio": "1:1"
  }' \
  --output ./public/images/product-hero.png \
  --model flux-2-flex \
  --steps 50 --guidance 5.0
```

---

## 2. Website hero banner — lifestyle scene (16:9)

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "modern bright office, floor-to-ceiling windows with coastal city view, morning",
    "subjects": [{
      "type": "Person",
      "description": "professional woman, late 20s, business casual cream blouse, confident focused expression, working at minimal white desk",
      "position": "center left, rule of thirds",
      "action": "looking at laptop screen, relaxed posture",
      "detail_preservation": "high"
    }],
    "style": "lifestyle editorial photography, natural and authentic, not stock-photo-like",
    "lighting": {"type": "natural window light", "direction": "camera left", "mood": "warm golden morning"},
    "camera": {"lens": "35mm", "f-number": "f/1.8", "ISO": 200, "angle": "eye level", "depth_of_field": "shallow, background softly blurred"},
    "color_palette": ["#0F172A", "#3B82F6", "#F8FAFC", "#E2C97E"],
    "background": "bright interior, blurred coastal view through windows, plants visible, clean and uncluttered",
    "composition": "rule of thirds, subject left, negative space right for text overlay",
    "mood": "professional, aspirational, warm",
    "aspect_ratio": "16:9"
  }' \
  --output ./public/images/hero-banner.png \
  --model flux-2-flex \
  --steps 50 --guidance 5.0
```

---

## 3. Product variant with reference images (16:9)

Use when you have an existing product photo and need lifestyle variations.

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "product from image 1 placed on a polished concrete desk inside a modern architectural office",
    "subjects": [{
      "type": "Product",
      "description": "exact product from reference image 1 — preserve all geometry, label text, finish, and brand colors precisely",
      "position": "foreground center-right",
      "action": "resting naturally on surface",
      "detail_preservation": "high",
      "color_match": "exact"
    }],
    "style": "commercial lifestyle photography, architectural context, editorial quality",
    "lighting": {"type": "natural diffused overhead", "direction": "slightly left", "mood": "cool neutral contemporary"},
    "camera": {"lens": "50mm", "f-number": "f/4", "ISO": 100, "angle": "slight high angle 15 degrees", "depth_of_field": "medium, background softly blurred"},
    "background": "polished dark concrete surface, modern interior architecture blurred, minimal",
    "composition": "product right of center, clear negative space left",
    "aspect_ratio": "16:9"
  }' \
  --output ./public/images/product-lifestyle.png \
  --model flux-kontext-pro \
  --reference ./assets/product-studio.jpg \
  --reference ./assets/product-angle.jpg
```

---

## 4. Transparent background cutout (1:1)

For product images needing custom backgrounds later.

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "clean studio product shot, subject isolated",
    "subjects": [{
      "type": "Product",
      "description": "minimalist ceramic coffee mug, matte white #F5F5F0 finish, simple cylindrical form, subtle rim highlight",
      "position": "center",
      "action": "standing upright",
      "detail_preservation": "high"
    }],
    "style": "commercial product photography, pure product isolation, no shadows on subject",
    "lighting": {"type": "soft diffused studio", "direction": "all sides even", "mood": "clean flat"},
    "camera": {"lens": "85mm", "f-number": "f/8", "ISO": 100, "angle": "eye level", "focus": "sharp full product"},
    "background": "completely transparent, no ground shadow, perfect product isolation",
    "aspect_ratio": "1:1"
  }' \
  --output ./public/images/mug-cutout.png \
  --model flux-2-pro-preview \
  --transparent-bg
```

---

## 5. Full-width cinematic section background (21:9)

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "dramatic mountain landscape at golden hour, wide panoramic view",
    "subjects": [{
      "type": "Environment",
      "description": "rugged limestone peaks, alpine meadow in foreground, scattered wildflowers #E8C547 and #FFFFFF",
      "position": "full frame",
      "action": "static natural scene"
    }],
    "style": "cinematic landscape photography, editorial quality, filmic color grade",
    "lighting": {"type": "golden hour", "direction": "low sun from right", "mood": "warm dramatic"},
    "camera": {"lens": "24mm", "f-number": "f/11", "ISO": 100, "angle": "eye level", "depth_of_field": "deep, all in focus"},
    "color_palette": ["#1A2744", "#E8C547", "#8BA888", "#F5E6D0"],
    "background": "atmospheric sky gradient, subtle clouds, deep blue #1A2744 at top fading to warm amber at horizon",
    "composition": "wide panoramic, strong horizontal thirds, sky top third, peaks middle, meadow bottom",
    "mood": "adventurous, expansive, aspirational",
    "aspect_ratio": "21:9"
  }' \
  --output ./public/images/bg-mountains.png \
  --model flux-2-flex \
  --steps 50 --guidance 4.5
```

---

## 6. Typography / text overlay image (4:5)

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{
    "scene": "minimal poster composition with bold typography as primary visual element",
    "subjects": [
      {
        "type": "Typography",
        "description": "large headline text SPRING 2026 in ultra-bold geometric sans-serif, perfectly legible, crisp edges",
        "position": "top center, large, dominant",
        "action": "static layout element",
        "detail_preservation": "high"
      },
      {
        "type": "Typography",
        "description": "secondary subtitle New Collection in elegant thin serif, smaller scale",
        "position": "below headline, centered",
        "action": "static layout element"
      }
    ],
    "style": "graphic design poster, editorial fashion, clean grid-based layout",
    "lighting": {"type": "flat even", "direction": "frontal", "mood": "clean minimal"},
    "camera": {"lens": "50mm", "f-number": "f/8", "angle": "straight on"},
    "color_palette": ["#0D0D0D", "#FFFFFF", "#C9A96E"],
    "background": "off-white #F7F5F2 clean background, subtle paper texture",
    "composition": "centered symmetrical, generous whitespace around text",
    "aspect_ratio": "4:5"
  }' \
  --output ./public/images/poster-spring.png \
  --model flux-2-flex \
  --steps 50 --guidance 6.0
```

Higher `--guidance` (6.0) for text-heavy compositions to enforce strict layout adherence.

---

## Quick aspect ratio reference

| Ratio | Pixels | Use for |
|---|---|---|
| `1:1` | 1024×1024 | Product shots, social, icons |
| `16:9` | 1440×816 | Hero banners, desktop backgrounds |
| `9:16` | 816×1440 | Mobile hero, stories |
| `4:5` | 896×1120 | Portrait, Instagram, posters |
| `3:2` | 1200×800 | Blog headers, cards |
| `21:9` | 1680×720 | Cinematic section backgrounds |
