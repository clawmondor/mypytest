# timefmt

A Python CLI tool to print the current time and date in custom formats.

## Installation

```bash
pip install -r requirements.txt
chmod +x timefmt.py
```

Or run directly:

```bash
python timefmt.py [options]
```

## Usage

### Custom Format String

Pass any strftime format string:

```bash
$ timefmt "%Y-%m-%d %H:%M:%S"
2026-02-25 01:15:09

$ timefmt "%B %d, %Y"
February 25, 2026

$ timefmt "%I:%M %p"
01:15 AM
```

### Preset Formats

Use the `-p` or `--preset` flag for quick access to common formats:

```bash
$ timefmt -p iso
2026-02-25T01:15:09

$ timefmt -p date
2026-02-25

$ timefmt -p time
01:15:09

$ timefmt -p 12h
01:15 AM

$ timefmt -p us
02/25/2026

$ timefmt -p eu
25/02/2026

$ timefmt -p verbose
Wednesday, February 25, 2026 at 01:15 AM

$ timefmt -p compact
20260225011509

$ timefmt -p unix
1739958909
```

### List All Presets

```bash
$ timefmt -l
Available Preset Formats:
===============================

  iso         -> %Y-%m-%dT%H:%M:%S      = 2026-02-25T01:15:09
  date        -> %Y-%m-%d              = 2026-02-25
  time        -> %H:%M:%S              = 01:15:09
  12h         -> %I:%M %p              = 01:15 AM
  us          -> %m/%d/%Y              = 02/25/2026
  eu          -> %d/%m/%Y              = 25/02/2026
  verbose     -> %A, %B %d, %Y at %I:%M %p = Wednesday, February 25, 2026 at 01:15 AM
  compact     -> %Y%m%d%H%M%S           = 20260225011509
  unix        -> %s                    = 1739958909
```

### Save Custom Presets

Save your own presets for quick access:

```bash
$ timefmt -s myfmt "%H:%M"
Saved preset 'myfmt' = '%H:%M'
01:42

$ timefmt -p myfmt
01:42
```

Custom presets are saved to `~/.timefmt_config.json` and persist between sessions.

### Help

```bash
$ timefmt
```

Shows full help with usage examples and formatting configuration.

## Available Format Codes

| Code | Description | Example |
|------|-------------|---------|
| `%Y` | Year (4 digits) | 2026 |
| `%m` | Month (01-12) | 02 |
| `%d` | Day (01-31) | 25 |
| `%H` | Hour (00-23) | 01 |
| `%M` | Minute (00-59) | 15 |
| `%S` | Second (00-59) | 09 |
| `%I` | Hour (12-hour) | 01 |
| `%p` | AM/PM | AM |
| `%a` | Abbreviated weekday | Wed |
| `%A` | Full weekday | Wednesday |
| `%b` | Abbreviated month | Feb |
| `%B` | Full month | February |
| `%j` | Day of year | 056 |
| `%U` | Week number | 08 |

## Configuration

There are two ways to add custom presets:

### Option 1: Save Custom Presets (Recommended)

Use the `-s` flag to save custom presets to your config file:

```bash
$ timefmt -s myfmt "%H:%M"
Saved preset 'myfmt' = '%H:%M'
01:42
```

Custom presets are saved to **`~/.timefmt_config.json`** and persist between sessions.

```bash
$ timefmt -p myfmt
01:42
```

To view all saved custom presets, use `-l`. Custom presets appear alongside built-in ones.

### Option 2: Edit timefmt.py

Edit the `DEFAULT_FORMATS` dictionary in `timefmt.py` to add custom presets:

```python
DEFAULT_FORMATS = {
    "iso": "%Y-%m-%dT%H:%M:%S",
    "date": "%Y-%m-%d",
    # Add your custom presets here:
    "mytime": "%I:%M %p",
}
```

**Config File Location:** `~/.timefmt_config.json`

## Testing

```bash
pytest test_timefmt.py -v
```

## License

MIT
