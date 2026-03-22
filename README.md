# Claude Tools

A collection of tools that extend [Claude Code](https://docs.anthropic.com/en/docs/claude-code) with new capabilities.

## Available Tools

| Tool | Description |
|------|-------------|
| [image-generation](./image-generation/) | Generate images using BFL.ai FLUX.2 models — product shots, hero banners, lifestyle scenes, and more |

## Installation

### 1. Clone this repo

```bash
git clone https://github.com/antonijo01/claude-tools.git
```

### 2. Choose install scope

Claude Code loads skills from two locations. Pick the one that fits your use case:

| Scope | Skill path | Instructions path | Best for |
|-------|-----------|-------------------|----------|
| **Global** | `~/.claude/skills/` | `~/.claude/CLAUDE.md` | Use the tool in every project |
| **Project** | `your-project/.claude/skills/` | `your-project/CLAUDE.md` | Use the tool in one project only |

#### Option A — Global install (available in all projects)

```bash
# Copy the tool to a permanent location
mkdir -p ~/claude-tools
cp -r claude-tools/image-generation/ ~/claude-tools/image-generation/

# Register the skill globally
mkdir -p ~/.claude/skills/
cp ~/claude-tools/image-generation/SKILL.md ~/.claude/skills/generating-flux-images.md

# Add instructions to global CLAUDE.md
echo 'See ~/claude-tools/image-generation/CLAUDE_IMAGE_GENERATION.md' >> ~/.claude/CLAUDE.md
```

**Important — update script paths to absolute:**

The skill and instruction files ship with relative paths (`tools/image-generation/generate_image.py`).
For global install, Claude Code needs absolute paths to find the script from any project.

Update the path in these files:

| File | Replace | With |
|------|---------|------|
| `~/.claude/skills/generating-flux-images.md` | `tools/image-generation/generate_image.py` | `~/claude-tools/image-generation/generate_image.py` |
| `~/claude-tools/image-generation/CLAUDE_IMAGE_GENERATION.md` | `tools/image-generation/generate_image.py` | `~/claude-tools/image-generation/generate_image.py` |
| `~/claude-tools/image-generation/EXAMPLES.md` | `tools/image-generation/generate_image.py` | `~/claude-tools/image-generation/generate_image.py` |

Or run this to do it in one shot:

```bash
sed -i 's|tools/image-generation/generate_image.py|~/claude-tools/image-generation/generate_image.py|g' \
  ~/.claude/skills/generating-flux-images.md \
  ~/claude-tools/image-generation/CLAUDE_IMAGE_GENERATION.md \
  ~/claude-tools/image-generation/EXAMPLES.md
```

#### Option B — Project install (one project only)

```bash
# Copy the tool into your project
cp -r claude-tools/image-generation/ your-project/tools/image-generation/

# Register the skill for this project
mkdir -p your-project/.claude/skills/
cp your-project/tools/image-generation/SKILL.md your-project/.claude/skills/generating-flux-images.md

# Add instructions to project CLAUDE.md
echo 'See tools/image-generation/CLAUDE_IMAGE_GENERATION.md' >> your-project/CLAUDE.md
```

No path changes needed — the relative paths work as-is when the tool lives inside the project.

### 3. Set environment variables

Each tool lists its required env vars in its own README. For example, the image generation tool needs a [BFL.ai API key](https://api.bfl.ml/).

You can set it in one of three ways:

**Option 1 — Claude Code settings (recommended)**

Add it to `~/.claude/settings.json` so it's available in every session:

```json
{
  "env": {
    "BFL_API_KEY": "your-key-here"
  }
}
```

If the file already has an `env` block, just add the `BFL_API_KEY` line to it.

**Option 2 — Shell profile**

Add to your `~/.bashrc`, `~/.zshrc`, or equivalent:

```bash
export BFL_API_KEY="your-key-here"
```

**Option 3 — Current session only**

```bash
export BFL_API_KEY="your-key-here"
```

This only lasts until you close the terminal.

### 4. Verify

Open Claude Code and ask it to generate an image. The skill should activate automatically.

## Tool folder structure

Each tool is self-contained:

```
tool-name/
├── README.md                    # Setup, usage, quick start
├── SKILL.md                     # Claude Code skill definition
├── CLAUDE_<TOOL_NAME>.md        # Detailed Claude Code instructions
├── EXAMPLES.md                  # Ready-to-use examples
└── <script files>               # The tool itself
```

## License

MIT
