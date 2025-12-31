"""Tests for the scheduler logic."""
import tempfile
import os
from datetime import datetime, time
from calendar_banner.parser import ScheduleParser
from calendar_banner.scheduler import Scheduler


SAMPLE_CALENDAR = """| Hour\\Day | Monday | Tuesday | Wednesday | Thursday | Friday | Saturday | Sunday |
|---:|---|---|---|---|---|---|---|
| 06:00 | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine |
| 07:00 | Workout (1–1.5h incl shower) | Side project / Downtime | Workout (1–1.5h incl shower) | Cardio (1–1.5h incl shower) | Workout (1–1.5h incl shower) | Workout (1–1.5h incl shower) | Workout (1–1.5h incl shower) |
| 08:00 | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores |
| 09:00 | Prep / Quick chores / Meditation 30m | Meditation 30m / Reading slot | Prep / Quick chores / Meditation 30m | Meditation 30m / Prep | Prep / Quick chores / Meditation 30m | Side project / Errands | Side project / Errands |
| 22:30 | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Sleep | Sleep |
| 23:00 | Sleep | Sleep | Sleep | Sleep | Sleep | Sleep | Sleep |
"""


class TestScheduler:
    """Test cases for Scheduler."""

    def setup_method(self):
        """Create a temporary calendar file and scheduler for testing."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md')
        self.temp_file.write(SAMPLE_CALENDAR)
        self.temp_file.close()

        self.parser = ScheduleParser(self.temp_file.name)
        self.parser.parse()
        self.scheduler = Scheduler(self.parser)

    def teardown_method(self):
        """Clean up temporary file."""
        os.unlink(self.temp_file.name)

    def test_get_current_status_returns_dict(self):
        """Test that get_current_status returns a dictionary with expected keys."""
        status = self.scheduler.get_current_status()

        assert isinstance(status, dict)
        assert 'current_task' in status
        assert 'current_start' in status
        assert 'current_end' in status
        assert 'time_remaining' in status
        assert 'next_task' in status
        assert 'next_start' in status
        assert 'day' in status

    def test_calculate_time_remaining_minutes(self):
        """Test time remaining calculation for short durations."""
        now = datetime(2025, 1, 6, 8, 30)  # Monday 8:30 AM
        end_time = time(9, 0)

        remaining = self.scheduler._calculate_time_remaining(now, end_time)
        assert remaining == "30 min"

    def test_calculate_time_remaining_hours(self):
        """Test time remaining calculation for hour+ durations."""
        now = datetime(2025, 1, 6, 8, 0)  # Monday 8:00 AM
        end_time = time(9, 0)

        remaining = self.scheduler._calculate_time_remaining(now, end_time)
        assert remaining == "1h"

    def test_calculate_time_remaining_hours_and_minutes(self):
        """Test time remaining with both hours and minutes."""
        now = datetime(2025, 1, 6, 7, 15)  # Monday 7:15 AM
        end_time = time(9, 0)

        remaining = self.scheduler._calculate_time_remaining(now, end_time)
        assert remaining == "1h 45min"

    def test_format_status_message_with_tasks(self):
        """Test formatting of status message."""
        message = self.scheduler.format_status_message()

        assert isinstance(message, str)
        assert "Current:" in message
        assert "Next:" in message
        assert "|" in message  # Separator

    def test_format_status_message_structure(self):
        """Test that status message has proper structure."""
        message = self.scheduler.format_status_message()
        parts = message.split("|")

        # Should have 2 parts: current and next
        assert len(parts) == 2
        assert "Current:" in parts[0]
        assert "Next:" in parts[1]

    def test_current_task_includes_time_remaining(self):
        """Test that current task includes time remaining when available."""
        # This will vary based on actual time, so we just check structure
        status = self.scheduler.get_current_status()

        if status['current_task'] and status['time_remaining']:
            message = self.scheduler.format_status_message()
            # Check format: "Current: Task (Xh Ymin left)"
            assert "left)" in message or "Current: Free time" in message

    def test_next_task_includes_start_time(self):
        """Test that next task includes start time."""
        status = self.scheduler.get_current_status()

        if status['next_task'] and status['next_start']:
            message = self.scheduler.format_status_message()
            # Check format: "Next: Task at HH:MM"
            assert " at " in message

    def test_no_more_tasks_today(self):
        """Test message when there are no more tasks."""
        # This is based on current time, but we can check the formatting
        message = self.scheduler.format_status_message()
        # Should either have a next task or say "No more tasks today"
        assert "Next:" in message


class TestSchedulerEdgeCases:
    """Test edge cases for the scheduler."""

    def test_empty_schedule(self):
        """Test scheduler with empty schedule."""
        empty_calendar = """| Hour\\Day | Monday | Tuesday |
|---:|---|---|
"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md')
        temp_file.write(empty_calendar)
        temp_file.close()

        parser = ScheduleParser(temp_file.name)
        parser.parse()
        scheduler = Scheduler(parser)

        status = scheduler.get_current_status()
        assert status['current_task'] is None

        os.unlink(temp_file.name)

    def test_scheduler_with_30_minute_slots(self):
        """Test scheduler works with 30-minute time slots."""
        thirty_min_calendar = """| Hour\\Day | Monday |
|---:|---|
| 08:00 | Task A |
| 08:30 | Task B |
| 09:00 | Task C |
"""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md')
        temp_file.write(thirty_min_calendar)
        temp_file.close()

        parser = ScheduleParser(temp_file.name)
        schedule = parser.parse()

        # Verify 30-minute slots are parsed
        monday = schedule["Monday"]
        assert time(8, 0) in monday
        assert time(8, 30) in monday
        assert time(9, 0) in monday

        os.unlink(temp_file.name)
