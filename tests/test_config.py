"""Tests for configuration management."""
import tempfile
import os
import json
from calendar_banner.config import Config


class TestConfig:
    """Test cases for Config."""

    def setup_method(self):
        """Create a temporary config file for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, 'config.json')

    def teardown_method(self):
        """Clean up temporary files."""
        if os.path.exists(self.config_file):
            os.unlink(self.config_file)
        os.rmdir(self.temp_dir)

    def test_default_config(self):
        """Test that default config is created when file doesn't exist."""
        config = Config(self.config_file)

        assert config.get('window_x') == 100
        assert config.get('window_y') == 50
        assert config.get('opacity') == 0.92
        assert config.get('borderless') == False
        assert config.get('update_interval_seconds') == 60
        assert config.get('calendar_file') == 'calendar.md'
        assert config.get('check_file_interval_hours') == 24

    def test_save_config(self):
        """Test saving configuration to file."""
        config = Config(self.config_file)
        config.save()

        assert os.path.exists(self.config_file)

        # Verify file contents
        with open(self.config_file, 'r') as f:
            data = json.load(f)
            assert data['window_x'] == 100
            assert data['opacity'] == 0.92

    def test_load_existing_config(self):
        """Test loading existing configuration."""
        # Create a config file
        test_config = {
            'window_x': 200,
            'window_y': 100,
            'opacity': 0.5
        }
        with open(self.config_file, 'w') as f:
            json.dump(test_config, f)

        # Load it
        config = Config(self.config_file)

        assert config.get('window_x') == 200
        assert config.get('window_y') == 100
        assert config.get('opacity') == 0.5

    def test_get_with_default(self):
        """Test getting config value with default fallback."""
        config = Config(self.config_file)

        # Existing key
        assert config.get('window_x') == 100

        # Non-existing key with default
        assert config.get('nonexistent', 'default_value') == 'default_value'

    def test_set_config_value(self):
        """Test setting configuration values."""
        config = Config(self.config_file)

        config.set('window_x', 300)
        assert config.get('window_x') == 300

        config.set('custom_key', 'custom_value')
        assert config.get('custom_key') == 'custom_value'

    def test_update_position(self):
        """Test updating window position."""
        config = Config(self.config_file)

        config.update_position(500, 400)

        assert config.get('window_x') == 500
        assert config.get('window_y') == 400

        # Verify it was saved
        assert os.path.exists(self.config_file)

        # Load again to verify persistence
        config2 = Config(self.config_file)
        assert config2.get('window_x') == 500
        assert config2.get('window_y') == 400

    def test_config_creates_directory(self):
        """Test that config creates necessary directories."""
        nested_dir = os.path.join(self.temp_dir, 'nested', 'config')
        config_file = os.path.join(nested_dir, 'config.json')

        config = Config(config_file)
        config.save()

        assert os.path.exists(nested_dir)
        assert os.path.exists(config_file)

        # Cleanup
        os.unlink(config_file)
        os.rmdir(os.path.join(self.temp_dir, 'nested', 'config'))
        os.rmdir(os.path.join(self.temp_dir, 'nested'))

    def test_corrupted_config_falls_back_to_default(self):
        """Test that corrupted config file falls back to defaults."""
        # Write invalid JSON
        with open(self.config_file, 'w') as f:
            f.write("invalid json {{{")

        config = Config(self.config_file)

        # Should fall back to defaults
        assert config.get('window_x') == 100
        assert config.get('opacity') == 0.92
