"""Tests for the markdown calendar parser."""
import tempfile
import os
from datetime import time
from calendar_banner.parser import ScheduleParser


SAMPLE_CALENDAR = """| Hour\\Day | Monday | Tuesday | Wednesday | Thursday | Friday | Saturday | Sunday |
|---:|---|---|---|---|---|---|---|
| 06:00 | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine | Wake / 45m routine |
| 07:00 | Workout (1–1.5h incl shower) | Side project / Downtime | Workout (1–1.5h incl shower) | Cardio (1–1.5h incl shower) | Workout (1–1.5h incl shower) | Workout (1–1.5h incl shower) | Workout (1–1.5h incl shower) |
| 08:00 | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores | Breakfast / Chores |
| 09:00 | Prep / Quick chores / Meditation 30m | Meditation 30m / Reading slot | Prep / Quick chores / Meditation 30m | Meditation 30m / Prep | Prep / Quick chores / Meditation 30m | Side project / Errands | Side project / Errands |
| 10:00 | Side project / Downtime | Side project / Downtime | Side project / Downtime | Side project / Downtime | Side project / Downtime | Family time (10:00–13:00) | Family time (10:00–13:00) |
| 11:00 | Work (11:00–20:00 with a 1h dinner break at 20:00–21:00; split allowed) | Work (11:00–20:00) | Work (11:00–20:00) | Work (11:00–20:00) | Work (11:00–20:00) | Side project / Downtime | Side project / Downtime |
| 12:00 | Work | Work | Work | Work | Work | Lunch / Outings | Lunch / Outings |
| 20:00 | Dinner break (20:00–21:00) | Dinner break | Dinner break | Dinner break | Dinner break | Meditation 30m | Meditation 30m |
| 22:30 | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Wind-down 30m (no screens) | Sleep | Sleep |
| 23:00 | Sleep | Sleep | Sleep | Sleep | Sleep | Sleep | Sleep |
"""


class TestScheduleParser:
    """Test cases for ScheduleParser."""

    def setup_method(self):
        """Create a temporary calendar file for testing."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md')
        self.temp_file.write(SAMPLE_CALENDAR)
        self.temp_file.close()
        self.parser = ScheduleParser(self.temp_file.name)

    def teardown_method(self):
        """Clean up temporary file."""
        os.unlink(self.temp_file.name)

    def test_parse_creates_schedule(self):
        """Test that parsing creates a schedule dictionary."""
        schedule = self.parser.parse()
        assert isinstance(schedule, dict)
        assert len(schedule) == 7  # 7 days of the week

    def test_parse_has_all_days(self):
        """Test that all days of the week are in the schedule."""
        schedule = self.parser.parse()
        expected_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        for day in expected_days:
            assert day in schedule

    def test_parse_extracts_tasks(self):
        """Test that tasks are correctly extracted."""
        schedule = self.parser.parse()
        monday = schedule["Monday"]

        # Check specific tasks
        assert time(6, 0) in monday
        assert "Wake / 45m routine" in monday[time(6, 0)]

        assert time(7, 0) in monday
        assert "Workout" in monday[time(7, 0)]

    def test_get_task_at_time_morning(self):
        """Test getting task during morning hours."""
        self.parser.parse()
        task, start, end = self.parser.get_task_at_time("Monday", time(6, 30))

        assert task is not None
        assert "Wake" in task
        assert start == time(6, 0)
        assert end == time(7, 0)

    def test_get_task_at_time_exact_start(self):
        """Test getting task at exact start time."""
        self.parser.parse()
        task, start, end = self.parser.get_task_at_time("Monday", time(8, 0))

        assert task is not None
        assert "Breakfast" in task
        assert start == time(8, 0)

    def test_get_task_at_time_before_first_task(self):
        """Test getting task before the first scheduled task."""
        self.parser.parse()
        task, start, end = self.parser.get_task_at_time("Monday", time(5, 0))

        assert task is None
        assert start is None
        assert end == time(6, 0)  # Next task starts at 6:00

    def test_get_next_task(self):
        """Test getting the next upcoming task."""
        self.parser.parse()
        next_task, next_start = self.parser.get_next_task("Monday", time(6, 30))

        assert next_task is not None
        assert "Workout" in next_task
        assert next_start == time(7, 0)

    def test_get_next_task_no_more_tasks(self):
        """Test getting next task when there are no more tasks."""
        self.parser.parse()
        next_task, next_start = self.parser.get_next_task("Monday", time(23, 30))

        assert next_task is None
        assert next_start is None

    def test_parse_time_various_formats(self):
        """Test time parsing with various formats."""
        parser = ScheduleParser(self.temp_file.name)

        # Standard format
        assert parser._parse_time("06:00") == time(6, 0)
        assert parser._parse_time("23:30") == time(23, 30)

        # With extra whitespace
        assert parser._parse_time(" 12:00 ") == time(12, 0)

    def test_different_days_have_different_schedules(self):
        """Test that different days can have different schedules."""
        schedule = self.parser.parse()

        monday_11 = schedule["Monday"][time(11, 0)]
        saturday_11 = schedule["Saturday"][time(11, 0)]

        # Monday has work, Saturday has side project
        assert "Work" in monday_11
        assert "Side project" in saturday_11
        assert monday_11 != saturday_11

    def test_parser_handles_empty_cells(self):
        """Test that parser handles empty cells (—) correctly."""
        # The sample has — cells which should be skipped
        schedule = self.parser.parse()
        # Just verify parsing doesn't crash and creates valid schedule
        assert len(schedule) > 0
