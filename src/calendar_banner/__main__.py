#!/usr/bin/env python3
"""Calendar Banner - Display current and next tasks from markdown calendar."""
import sys
from calendar_banner.config import Config
from calendar_banner.banner import ScheduleBanner


def main():
    """Main entry point."""
    # Load configuration
    config = Config()

    # Create and run banner
    banner = ScheduleBanner(config)
    banner.run()


if __name__ == '__main__':
    main()
