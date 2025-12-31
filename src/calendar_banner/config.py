"""Configuration management for banner position and settings."""
import json
import os
from pathlib import Path


class Config:
    """Manage application configuration."""

    def __init__(self, config_file: str = None):
        if config_file is None:
            # Use current working directory for config
            self.config_file = os.path.join(os.getcwd(), 'config.json')
        else:
            self.config_file = config_file

        self.config = self._load()

    def _load(self) -> dict:
        """Load configuration from file."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return self._default_config()
        return self._default_config()

    def _default_config(self) -> dict:
        """Return default configuration."""
        return {
            'window_x': 100,
            'window_y': 50,
            'opacity': 0.92,
            'borderless': False,
            'update_interval_seconds': 60,
            'calendar_file': 'calendar.md',
            'check_file_interval_hours': 24
        }

    def save(self):
        """Save configuration to file."""
        # Ensure directory exists
        config_dir = os.path.dirname(self.config_file)
        if config_dir:
            os.makedirs(config_dir, exist_ok=True)

        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)

    def get(self, key: str, default=None):
        """Get configuration value."""
        return self.config.get(key, default)

    def set(self, key: str, value):
        """Set configuration value."""
        self.config[key] = value

    def update_position(self, x: int, y: int):
        """Update window position."""
        self.config['window_x'] = x
        self.config['window_y'] = y
        self.save()
