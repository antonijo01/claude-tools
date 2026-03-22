# Image Generation — FLUX.2 Tool

Generate images using [BFL.ai](https://bfl.ai/) FLUX.2 models directly from Claude Code. Supports product shots, hero banners, lifestyle scenes, transparent cutouts, and more.

## Features

- Structured JSON prompts for deterministic, brand-consistent results
- Multiple models: `flux-2-flex`, `flux-2-pro-preview`, `flux-2-pro`, `flux-kontext-pro`, `flux-2-max`
- Reference images for product/character consistency
- Transparent backgrounds
- Auto aspect ratio to pixel resolution mapping
- Zero dependencies beyond Python stdlib

## Prerequisites

- Python 3.10+
- A [BFL.ai API key](https://api.bfl.ml/)

## Setup

### 1. Set your API key

```bash
export BFL_API_KEY="your-key-here"
```

### 2. Copy into your project

```bash
cp -r image-generation/ your-project/tools/image-generation/
```

### 3. Register the Claude Code skill

```bash
mkdir -p your-project/.claude/skills/
cp your-project/tools/image-generation/SKILL.md your-project/.claude/skills/generating-flux-images.md
```

### 4. Reference instructions in CLAUDE.md

Add to your project's `CLAUDE.md`:

```markdown
See [tools/image-generation/CLAUDE_IMAGE_GENERATION.md](tools/image-generation/CLAUDE_IMAGE_GENERATION.md)
```

## Quick usage

```bash
python3 tools/image-generation/generate_image.py \
  --prompt '{"scene": "studio product shot", "subjects": [{"description": "white ceramic mug"}], "aspect_ratio": "1:1"}' \
  --output ./images/mug.png
```

## Models

| Model | Best for |
|-------|----------|
| `flux-2-flex` (default) | JSON prompts, typography, brand colors, exact control |
| `flux-2-pro-preview` | Hero shots, fast natural language generation |
| `flux-2-pro` | Reproducible output (pinned version) |
| `flux-kontext-pro` | Product/character consistency with reference images |
| `flux-2-max` | Maximum quality |

## Files

| File | Purpose |
|------|---------|
| `generate_image.py` | The tool script |
| `SKILL.md` | Claude Code skill definition — copy to `.claude/skills/` |
| `CLAUDE_IMAGE_GENERATION.md` | Detailed instructions Claude Code reads at runtime |
| `EXAMPLES.md` | Ready-to-use prompt examples |
