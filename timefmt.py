#!/usr/bin/env python3
"""
Time formatter CLI - Print current time and date in custom formats.

Usage:
    timefmt [FORMAT_STRING]

Examples:
    timefmt "%Y-%m-%d %H:%M:%S"    # 2026-02-25 01:15:09
    timefmt "%B %d, %Y"            # February 25, 2026
    timefmt "%I:%M %p"             # 01:15 AM
    timefmt "%a %b %d"             # Wed Feb 25
"""

import argparse
import sys
from datetime import datetime
from typing import Optional

# Configuration section for time formats
# Add your custom formats here for quick access
FORMATS = {
    "iso": "%Y-%m-%dT%H:%M:%S",
    "date": "%Y-%m-%d",
    "time": "%H:%M:%S",
    "12h": "%I:%M %p",
    "us": "%m/%d/%Y",
    "eu": "%d/%m/%Y",
    "verbose": "%A, %B %d, %Y at %I:%M %p",
    "compact": "%Y%m%d%H%M%S",
    "unix": "%s",  # Will be replaced with unix timestamp
}


def format_time(fmt: str) -> str:
    """Format current time according to the given format string."""
    if fmt == "unix":
        return str(int(datetime.now().timestamp()))
    return datetime.now().strftime(fmt)


def get_help_text() -> str:
    """Return detailed help text with usage examples and format config."""
    return """Time Formatter CLI
==================

USAGE:
    timefmt [OPTIONS] [FORMAT]

ARGUMENTS:
    FORMAT     strftime format string (optional if using preset)

OPTIONS:
    -h, --help           Show this help message
    -l, --list           List available preset formats
    -p, --preset NAME    Use a preset format by name

PRESET FORMATS:
"""

    # Add preset formats to help
    preset_lines = []
    for name, fmt in FORMATS.items():
        if name != "unix":
            example = datetime.now().strftime(fmt)
            preset_lines.append(f"    {name:12} -> {fmt:20} (e.g., {example})")

    return (
        get_help_text.__doc__
        + "\n".join(preset_lines)
        + """

CUSTOM FORMATTING:
==================
You can use any strftime format codes:

    %Y - Year (4 digits)    %m - Month (01-12)      %d - Day (01-31)
    %H - Hour (00-23)       %M - Minute (00-59)     %S - Second (00-59)
    %I - Hour (12-hour)     %p - AM/PM              %a - Abbrev weekday
    %A - Full weekday       %b - Abbrev month      %B - Full month
    %j - Day of year        %U - Week number       %w - Weekday number

EXAMPLES:
    timefmt "%Y-%m-%d %H:%M:%S"    # 2026-02-25 01:15:09
    timefmt "%B %d, %Y"            # February 25, 2026
    timefmt "%I:%M %p"             # 01:15 AM
    timefmt "%a %b %d"             # Wed Feb 25
    timefmt -p iso                 # Uses ISO preset
    timefmt -l                      # List all presets
"""
    )


def list_presets() -> str:
    """List all available preset formats."""
    lines = ["Available Preset Formats:", "=" * 30, ""]
    for name, fmt in FORMATS.items():
        if name == "unix":
            example = str(int(datetime.now().timestamp()))
        else:
            example = datetime.now().strftime(fmt)
        lines.append(f"  {name:12} -> {fmt:20} = {example}")
    return "\n".join(lines)


def main(argv: Optional[list] = None) -> int:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Print current time and date in custom format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  timefmt "%Y-%m-%d %H:%M:%S"
  timefmt "%B %d, %Y"
  timefmt -p iso
  timefmt -l
        """,
    )

    parser.add_argument(
        "format",
        nargs="?",
        help="strftime format string",
    )

    parser.add_argument(
        "-l",
        "--list",
        action="store_true",
        help="list available preset formats",
    )

    parser.add_argument(
        "-p",
        "--preset",
        help="use a preset format by name",
    )

    args = parser.parse_args(argv)

    # Handle list command
    if args.list:
        print(list_presets())
        return 0

    # Handle preset selection
    if args.preset:
        if args.preset not in FORMATS:
            print(f"Error: Unknown preset '{args.preset}'", file=sys.stderr)
            print("Use -l to see available presets.", file=sys.stderr)
            return 1
        fmt = FORMATS[args.preset]
        print(format_time(fmt))
        return 0

    # Handle direct format string
    if args.format:
        try:
            # Test if format is valid
            datetime.now().strftime(args.format)
            print(format_time(args.format))
            return 0
        except ValueError as e:
            print(f"Error: Invalid format string - {e}", file=sys.stderr)
            return 1

    # No format provided, show help
    print(get_help_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
