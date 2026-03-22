# Installation Guide

## Prerequisites

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) installed and working
- Python 3.10+ (for Python-based tools)

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/claude-tools.git
```

### 2. Copy the tool into your project

Each tool is self-contained. Copy the entire tool folder into your project's `tools/` directory:

```bash
cp -r claude-tools/image-generation/ your-project/tools/image-generation/
```

### 3. Register the skill

Copy the `SKILL.md` file to your project's `.claude/skills/` directory so Claude Code can discover it:

```bash
mkdir -p your-project/.claude/skills/
cp your-project/tools/image-generation/SKILL.md your-project/.claude/skills/generating-flux-images.md
```

### 4. Set environment variables

Each tool lists its required env vars in its README. For example, the image generation tool needs:

```bash
export BFL_API_KEY="your-key-here"
```

### 5. Reference the instructions

Add a pointer in your project's `CLAUDE.md` so Claude Code loads the detailed instructions:

```markdown
## Image Generation
See [tools/image-generation/CLAUDE_IMAGE_GENERATION.md](tools/image-generation/CLAUDE_IMAGE_GENERATION.md) for image generation instructions.
```

## Folder structure after install

```
your-project/
├── .claude/
│   └── skills/
│       └── generating-flux-images.md    # copied from SKILL.md
├── tools/
│   └── image-generation/
│       ├── generate_image.py
│       ├── CLAUDE_IMAGE_GENERATION.md
│       └── EXAMPLES.md
└── ...
```
