# Calendar Banner

A simple, transparent banner that displays your current and next tasks from a markdown calendar file. Built with Python and Tkinter for cross-platform compatibility.

## Features
We are a creature of habit. If you want a minimalist approach on what to do next, this might come handy:
- **Minimalist Design**: Clean, transparent banner that stays on top without blocking your workflow
- **Markdown-Based**: Define your schedule in a simple markdown table format (or ask AI to do it for you then save it here)
- **Smart Parsing**: Handles multi-hour blocks, 30-minute slots, and flexible time formats
- **Persistent Position**: Remembers window position between sessions
- **Low Opacity**: Configurable transparency (default 70%) so it doesn't obstruct your screen
- **Auto-Update**: Refreshes display every minute and checks for calendar file changes daily
- **FOSS**: 100% free and open-source software - no telemetry, no nothing
- **Zero Dependencies**: Uses only Python standard library (Tkinter is built-in)

## Installation

### Using uv (Recommended)

```bash
# Clone or download the repository
cd calendar-banner

# Install with uv
uv pip install -e .

# Or install with dev dependencies for testing
uv pip install -e ".[dev]"
```

### Using pip

```bash
# Install in development mode
pip install -e .
```

### From Source (Manual)

Since this project has zero runtime dependencies, you can also run it directly:

```bash
python -m calendar_banner
```

## Usage

### Quick Start

1. Create a `calendar.md` file in your current directory with your schedule (see format below)
2. Run the application:

```bash
calendar-banner
```

The banner will appear on your screen showing your current task and the next upcoming task.

### Calendar File Format

Create a markdown table with the following structure:

```markdown
| Hour\Day | Monday | Tuesday | Wednesday | Thursday | Friday | Saturday | Sunday |
|---:|---|---|---|---|---|---|---|
| 06:00 | Wake / 45m routine | Wake / 45m routine | ... |
| 07:00 | Workout (1–1.5h) | Side project | ... |
| 08:00 | Breakfast | Breakfast | ... |
...
```

**Key Points:**
- First column: Time in `HH:MM` format (supports both hourly and 30-minute slots)
- Each row represents a time slot
- Each column represents a day of the week
- Use `—` for empty/free time slots
- Multi-hour blocks are supported (e.g., "Work (11:00–20:00)")

### Configuration

The configuration is stored in the project directory as `config.json`.

Default configuration:
```json
{
  "window_x": 100,
  "window_y": 50,
  "opacity": 0.85,
  "update_interval_seconds": 60,
  "calendar_file": "calendar.md",
  "check_file_interval_hours": 24
}
```

**Settings:**
- `window_x`, `window_y`: Banner position (automatically updated when you drag the window)
- `opacity`: Window transparency (0.0 = invisible, 1.0 = opaque)
- `update_interval_seconds`: How often to refresh the display
- `calendar_file`: Path to your calendar markdown file
- `check_file_interval_hours`: How often to check if calendar file has been modified

### Customizing Calendar Location

You can specify a custom calendar file location by editing the config file:

```json
{
  "calendar_file": "/path/to/your/custom-calendar.md"
}
```

Or use an absolute path directly in the config.

### Interacting with the Banner

- **Drag to Move**: Click and drag the banner to reposition it (position is saved automatically)
- **Always on Top**: The banner stays visible above other windows
- **Transparent**: Default 70% opacity allows you to see content behind it

## Development

### Project Structure

```
calendar-banner/
├── src/
│   └── calendar_banner/
│       ├── __init__.py
│       ├── __main__.py      # Entry point
│       ├── parser.py         # Markdown table parser
│       ├── scheduler.py      # Task scheduling logic
│       ├── banner.py         # Tkinter GUI
│       └── config.py         # Configuration management
├── tests/
│   ├── __init__.py
│   ├── test_parser.py
│   ├── test_scheduler.py
│   └── test_config.py
├── calendar.md               # Sample calendar
├── pyproject.toml
└── README.md
```

### Running Tests

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=calendar_banner --cov-report=html
```

### Code Formatting

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/
```

## How It Works

1. **Parser** ([parser.py](src/calendar_banner/parser.py)): Reads your markdown calendar file and extracts time slots and tasks for each day
2. **Scheduler** ([scheduler.py](src/calendar_banner/scheduler.py)): Determines what task is currently active and what's coming next based on the current time
3. **Banner** ([banner.py](src/calendar_banner/banner.py)): Displays the information in a transparent, always-on-top window
4. **Config** ([config.py](src/calendar_banner/config.py)): Manages settings and persists window position

## Requirements

- Python 3.9 or higher
- Tkinter (usually included with Python)
- Linux or macOS

### Installing Tkinter

**Ubuntu/Debian:**
```bash
sudo apt-get install python3-tk
```

**Fedora:**
```bash
sudo dnf install python3-tkinter
```

**macOS:**
Tkinter is included with Python from python.org or Homebrew.

## Examples

### 30-Minute Time Slots

```markdown
| Hour\Day | Monday |
|---:|---|
| 08:00 | Morning routine |
| 08:30 | Breakfast |
| 09:00 | Deep work session |
| 09:30 | Continue deep work |
```

### Multi-Hour Blocks

```markdown
| Hour\Day | Monday |
|---:|---|
| 09:00 | Work (9:00–17:00) |
| 10:00 | Work |
| 11:00 | Work |
...
```

The banner will show "Work" from 9:00 until the next different task.

## Troubleshooting

### Banner doesn't appear
- Check that `calendar.md` exists in your current directory
- Verify Tkinter is installed: `python -c "import tkinter"`
- Check the terminal for error messages

### Calendar not updating
- The file check runs once per day by default
- Restart the application to force a reload
- Or modify `check_file_interval_hours` in config

### Window position resets
- Ensure `~/.config/calendar-banner/` is writable
- Check that the config file is being created

## License

MIT License - feel free to use, modify, and distribute as you wish.

## Contributing

Contributions welcome! This project follows the KISS principle - keep solutions simple and focused.

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Philosophy

This project embraces:
- **FOSS**: 100% free and open-source
- **KISS**: No over-engineering
- **Privacy**: All data stays local, no telemetry

## Acknowledgments

Built with Python's excellent standard library and Tkinter for GUI.
