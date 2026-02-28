# Claude Usage Widget

A desktop widget for tracking Claude Code token usage in real-time.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Features

- **Real-time token tracking** - Monitor daily and weekly usage
- **Session tracking** - See how many tokens you've used this session vs previous
- **Dual-color progress bars** - Visual distinction between previous and current session
- **Reset countdowns** - Know when daily/weekly limits reset
- **Subscription forecasting** - Predict when you'll hit your monthly limit
- **7-day activity chart** - Visual history of your usage
- **Draggable & resizable** - Position anywhere on screen
- **Always-on-top** - Stays visible while you work
- **Click-to-copy** - Copy stats to clipboard

## Screenshot

```
┌─────────────────────────────────┐
│ ◆ Claude                    – × │
├─────────────────────────────────┤
│ Today's Usage • Feb 28, 2026    │
│                                 │
│ 245.3K                          │
│ 245,312 tokens (+12,450 session)│
│ ████████████░░░░░░░░  49.1%     │
│ ■ Previous  ■ This Session      │
│                                 │
│   1,234        89               │
│  Messages   Tool Calls          │
├─────────────────────────────────┤
│ Last 7 Days           32.4%     │
│ 810.5K  (+245.3K session)       │
│ ████████░░░░░░░░░░░░            │
└─────────────────────────────────┘
```

## Installation

1. **Requirements**: Python 3.8+ with tkinter (included in standard Python)

2. **Download**: Clone or download `claude-usage-widget.pyw`

3. **Run**:
   ```bash
   python claude-usage-widget.pyw
   ```
   Or double-click the `.pyw` file on Windows.

## How It Works

The widget reads Claude Code's stats cache file located at:
```
~/.claude/stats-cache.json
```

This file is automatically updated by Claude Code as you use it.

## Configuration

Default limits (edit in code if needed):
- Daily limit: 500,000 tokens
- Weekly limit: 2,500,000 tokens
- Monthly limit: 10,000,000 tokens

## Controls

| Action | Result |
|--------|--------|
| Drag title bar | Move window |
| Click `–` | Toggle compact/expanded view |
| Click `⟳` | Manual refresh |
| Click `×` | Close widget |
| Drag corner | Resize window |
| Click token number | Copy stats to clipboard |

## Auto-Start on Windows

1. Create a shortcut to the `.pyw` file
2. Press `Win + R`, type `shell:startup`
3. Move the shortcut to the Startup folder

## License

MIT License - Use freely, modify as needed.

## Author

Created for tracking Claude Code usage efficiently.
