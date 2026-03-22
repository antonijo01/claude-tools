# Claude Tools

A collection of tools that extend [Claude Code](https://docs.anthropic.com/en/docs/claude-code) with new capabilities.

## Available Tools

| Tool | Description |
|------|-------------|
| [image-generation](./image-generation/) | Generate images using BFL.ai FLUX.2 models — product shots, hero banners, lifestyle scenes, and more |

## Quick Start

1. Clone this repo
2. Pick a tool folder (e.g. `image-generation/`)
3. Follow the tool's own `README.md` for setup and usage

See [INSTALL.md](./INSTALL.md) for detailed installation instructions.

## Contributing

Each tool lives in its own folder with:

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
