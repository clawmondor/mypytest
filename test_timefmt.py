"""Tests for timefmt CLI."""

import json
import os
import pytest
import tempfile
from datetime import datetime
from unittest.mock import patch, mock_open
from timefmt import format_time, list_presets, main, get_formats, save_custom_format, DEFAULT_FORMATS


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

    def test_invalid_format_output(self):
        """Test that invalid format codes are output without the %."""
        result = format_time("%invalid")
        assert result == "invalid"


class TestGetFormats:
    """Tests for the get_formats function."""

    def test_get_formats_includes_defaults(self):
        """Test that get_formats includes all default formats."""
        formats = get_formats()
        for name, fmt in DEFAULT_FORMATS.items():
            assert name in formats
            assert formats[name] == fmt

    def test_get_formats_with_custom(self):
        """Test that get_formats includes custom formats."""
        with patch("timefmt.load_custom_formats", return_value={"custom1": "%H:%M"}):
            formats = get_formats()
            assert "custom1" in formats
            assert formats["custom1"] == "%H:%M"


class TestSaveCustomFormat:
    """Tests for saving custom formats."""

    def test_save_custom_format(self, tmp_path):
        """Test saving a custom format."""
        config_file = tmp_path / "config.json"
        with patch("timefmt.CONFIG_FILE", str(config_file)):
            result = save_custom_format("myfmt", "%H:%M")
            assert result is True
            assert config_file.exists()
            with open(config_file) as f:
                data = json.load(f)
            assert data["myfmt"] == "%H:%M"

    def test_save_custom_format_appends(self, tmp_path):
        """Test that saving adds to existing formats."""
        config_file = tmp_path / "config.json"
        config_file.write_text('{"existing": "%Y"}')
        with patch("timefmt.CONFIG_FILE", str(config_file)):
            result = save_custom_format("myfmt", "%H:%M")
            assert result is True
            with open(config_file) as f:
                data = json.load(f)
            assert "existing" in data
            assert "myfmt" in data


class TestListPresets:
    """Tests for the list_presets function."""

    def test_list_presets_contains_keys(self):
        """Test that preset list contains all preset names."""
        with patch("timefmt.load_custom_formats", return_value={}):
            result = list_presets()
            for name in DEFAULT_FORMATS.keys():
                assert name in result

    def test_list_presets_contains_examples(self):
        """Test that preset list contains example outputs."""
        with patch("timefmt.load_custom_formats", return_value={}):
            result = list_presets()
            assert "Available Preset Formats:" in result


class TestMain:
    """Tests for the main CLI function."""

    def test_main_no_args_shows_help(self, capsys):
        """Test that running without args shows help."""
        with patch("timefmt.load_custom_formats", return_value={}):
            result = main([])
            assert result == 0
            captured = capsys.readouterr()
            assert "Time Formatter CLI" in captured.out

    def test_main_with_valid_format(self, capsys):
        """Test main with a valid format string."""
        result = main(["%Y-%m-%d"])
        assert result == 0
        captured = capsys.readouterr()
        # Should print a date in YYYY-MM-DD format
        assert len(captured.out.strip()) == 10
        assert "-" in captured.out.strip()

    def test_main_with_list_flag(self, capsys):
        """Test main with -l flag."""
        with patch("timefmt.load_custom_formats", return_value={}):
            result = main(["-l"])
            assert result == 0
            captured = capsys.readouterr()
            assert "Available Preset Formats:" in captured.out

    def test_main_with_preset(self, capsys):
        """Test main with preset flag."""
        with patch("timefmt.load_custom_formats", return_value={}):
            result = main(["-p", "iso"])
            assert result == 0
            captured = capsys.readouterr()
            # ISO preset should produce YYYY-MM-DDTHH:MM:SS
            assert "T" in captured.out

    def test_main_with_invalid_preset(self, capsys):
        """Test main with invalid preset name."""
        with patch("timefmt.load_custom_formats", return_value={}):
            result = main(["-p", "nonexistent"])
            assert result == 1

    def test_main_with_invalid_format(self, capsys):
        """Test main with invalid format string - gracefully handles it."""
        result = main(["%invalid"])
        # strftime doesn't error on invalid codes, just outputs them
        assert result == 0
        captured = capsys.readouterr()
        assert "invalid" in captured.out

    def test_main_with_preset_alias(self, capsys):
        """Test various preset aliases."""
        with patch("timefmt.load_custom_formats", return_value={}):
            test_presets = ["date", "time", "12h", "us", "eu", "compact"]
            for preset in test_presets:
                result = main(["-p", preset])
                assert result == 0, f"Preset '{preset}' failed"

    def test_main_save_preset(self, capsys, tmp_path):
        """Test saving a custom preset."""
        config_file = tmp_path / "config.json"
        with patch("timefmt.CONFIG_FILE", str(config_file)):
            result = main(["-s", "myfmt", "%H:%M"])
            assert result == 0
            captured = capsys.readouterr()
            assert "Saved preset 'myfmt'" in captured.out
            # Should also print the formatted time
            assert ":" in captured.out

    def test_main_save_builtin_name_fails(self, capsys):
        """Test that saving with a built-in name fails."""
        result = main(["-s", "iso", "%H:%M"])
        assert result == 1
        captured = capsys.readouterr()
        assert "built-in" in captured.err

    def test_main_save_without_format_fails(self, capsys):
        """Test that save requires a format string."""
        result = main(["-s", "myfmt"])
        assert result == 1

    def test_main_preset_with_custom_format(self, capsys, tmp_path):
        """Test using a saved custom preset."""
        config_file = tmp_path / "config.json"
        with patch("timefmt.CONFIG_FILE", str(config_file)):
            # First save
            main(["-s", "myfmt", "%H:%M"])
            # Then use
            result = main(["-p", "myfmt"])
            assert result == 0
            captured = capsys.readouterr()
            assert ":" in captured.out


class TestPresets:
    """Tests for preset formats."""

    def test_all_presets_are_valid(self):
        """Test that all preset formats are valid strftime codes."""
        with patch("timefmt.load_custom_formats", return_value={}):
            formats = get_formats()
            for name, fmt in formats.items():
                if name != "unix":
                    # This should not raise an exception
                    datetime.now().strftime(fmt)

    def test_preset_iso(self):
        """Test ISO preset format."""
        with patch("timefmt.load_custom_formats", return_value={}):
            formats = get_formats()
            fmt = formats["iso"]
            result = format_time(fmt)
            # ISO format should have T separator
            assert "T" in result

    def test_preset_12h(self):
        """Test 12-hour preset format."""
        with patch("timefmt.load_custom_formats", return_value={}):
            formats = get_formats()
            fmt = formats["12h"]
            result = format_time(fmt)
            # Should contain AM or PM
            assert "AM" in result or "PM" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
