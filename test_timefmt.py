"""Tests for timefmt CLI."""

import pytest
from datetime import datetime
from unittest.mock import patch
from timefmt import format_time, list_presets, main, FORMATS


class TestFormatTime:
    """Tests for the format_time function."""

    def test_iso_format(self):
        """Test ISO format produces expected output."""
        result = format_time("%Y-%m-%d")
        expected = datetime.now().strftime("%Y-%m-%d")
        assert result == expected

    def test_time_only(self):
        """Test time-only format."""
        result = format_time("%H:%M:%S")
        expected = datetime.now().strftime("%H:%M:%S")
        assert result == expected

    def test_12_hour_format(self):
        """Test 12-hour format with AM/PM."""
        result = format_time("%I:%M %p")
        expected = datetime.now().strftime("%I:%M %p")
        assert result == expected

    def test_unix_timestamp(self):
        """Test unix timestamp output."""
        result = format_time("unix")
        # Should be a valid unix timestamp (within reasonable range)
        timestamp = int(result)
        assert 1000000000 < timestamp < 10000000000

    def test_verbose_format(self):
        """Test verbose format with full weekday and month names."""
        result = format_time("%A, %B %d, %Y")
        expected = datetime.now().strftime("%A, %B %d, %Y")
        assert result == expected

    def test_invalid_format_raises_error(self):
        """Test that invalid format raises ValueError."""
        with pytest.raises(ValueError):
            format_time("%invalid")


class TestListPresets:
    """Tests for the list_presets function."""

    def test_list_presets_contains_keys(self):
        """Test that preset list contains all preset names."""
        result = list_presets()
        for name in FORMATS.keys():
            assert name in result

    def test_list_presets_contains_examples(self):
        """Test that preset list contains example outputs."""
        result = list_presets()
        assert "Available Preset Formats:" in result


class TestMain:
    """Tests for the main CLI function."""

    def test_main_no_args_shows_help(self, capsys):
        """Test that running without args shows help."""
        with patch("sys.argv", ["timefmt"]):
            result = main([])
        assert result == 0

    def test_main_with_valid_format(self, capsys):
        """Test main with a valid format string."""
        with patch("sys.argv", ["timefmt", "%Y-%m-%d"]):
            result = main([])
        assert result == 0
        captured = capsys.readouterr()
        # Should print a date in YYYY-MM-DD format
        assert len(captured.out.strip()) == 10
        assert "-" in captured.out.strip()

    def test_main_with_list_flag(self, capsys):
        """Test main with -l flag."""
        with patch("sys.argv", ["timefmt", "-l"]):
            result = main([])
        assert result == 0
        captured = capsys.readouterr()
        assert "Available Preset Formats:" in captured.out

    def test_main_with_preset(self, capsys):
        """Test main with preset flag."""
        with patch("sys.argv", ["timefmt", "-p", "iso"]):
            result = main([])
        assert result == 0
        captured = capsys.readouterr()
        # ISO preset should produce YYYY-MM-DDTHH:MM:SS
        assert "T" in captured.out

    def test_main_with_invalid_preset(self, capsys):
        """Test main with invalid preset name."""
        with patch("sys.argv", ["timefmt", "-p", "nonexistent"]):
            result = main(["-p", "nonexistent"])
        assert result == 1

    def test_main_with_invalid_format(self, capsys):
        """Test main with invalid format string."""
        with patch("sys.argv", ["timefmt", "%invalid"]:
            result = main(["%invalid"])
        assert result == 1

    def test_main_with_preset_alias(self, capsys):
        """Test various preset aliases."""
        test_presets = ["date", "time", "12h", "us", "eu", "compact"]
        for preset in test_presets:
            with patch("sys.argv", ["timefmt", "-p", preset]):
                result = main(["-p", preset])
                assert result == 0, f"Preset '{preset}' failed"


class TestPresets:
    """Tests for preset formats."""

    def test_all_presets_are_valid(self):
        """Test that all preset formats are valid strftime codes."""
        for name, fmt in FORMATS.items():
            if name != "unix":
                # This should not raise an exception
                datetime.now().strftime(fmt)

    def test_preset_iso(self):
        """Test ISO preset format."""
        fmt = FORMATS["iso"]
        result = format_time(fmt)
        # ISO format should have T separator
        assert "T" in result

    def test_preset_12h(self):
        """Test 12-hour preset format."""
        fmt = FORMATS["12h"]
        result = format_time(fmt)
        # Should contain AM or PM
        assert "AM" in result or "PM" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
