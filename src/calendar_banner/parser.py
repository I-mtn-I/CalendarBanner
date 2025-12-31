"""Parse markdown calendar table into structured schedule data."""
import re
from typing import Dict, List, Tuple
from datetime import time


class ScheduleParser:
    """Parser for markdown table calendar format."""

    DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    def __init__(self, markdown_file: str):
        self.markdown_file = markdown_file
        self.schedule = {}

    def parse(self) -> Dict[str, Dict[time, str]]:
        """
        Parse markdown table into schedule dictionary.

        Returns:
            Dict mapping day name to {time: task_description}
        """
        with open(self.markdown_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Initialize schedule for each day
        schedule = {day: {} for day in self.DAYS}

        # Find header and separator lines
        header_idx = None
        for i, line in enumerate(lines):
            if r"Hour\Day" in line or "Hour/Day" in line:
                header_idx = i
                break

        if header_idx is None:
            raise ValueError("Could not find table header with 'Hour\\Day'")

        # Process data rows (skip header and separator)
        for line in lines[header_idx + 2:]:
            line = line.strip()
            if not line or not line.startswith('|'):
                continue

            # Split by pipe and clean
            cells = [cell.strip() for cell in line.split('|')]
            cells = [c for c in cells if c]  # Remove empty strings

            if len(cells) < 2:
                continue

            # First cell is the time
            time_str = cells[0]
            time_obj = self._parse_time(time_str)

            if time_obj is None:
                continue

            # Remaining cells are tasks for each day
            for day_idx, task in enumerate(cells[1:]):
                if day_idx < len(self.DAYS):
                    day_name = self.DAYS[day_idx]
                    if task and task != '—':
                        schedule[day_name][time_obj] = task

        self.schedule = schedule
        return schedule

    def _parse_time(self, time_str: str) -> time:
        """Parse time string like '06:00' or '22:30' into time object."""
        # Extract HH:MM pattern
        match = re.search(r'(\d{1,2}):(\d{2})', time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2))
            return time(hour, minute)
        return None

    def get_task_at_time(self, day: str, current_time: time) -> Tuple[str, time, time]:
        """
        Get the task active at a given time.

        Returns:
            Tuple of (task_description, start_time, end_time)
            End time is the start of the next task or None if it's the last task.
        """
        if day not in self.schedule:
            return None, None, None

        day_schedule = self.schedule[day]
        sorted_times = sorted(day_schedule.keys())

        # Find the active task
        active_task = None
        start_time = None
        end_time = None

        for i, t in enumerate(sorted_times):
            if current_time >= t:
                active_task = day_schedule[t]
                start_time = t
                # End time is the start of next task
                if i + 1 < len(sorted_times):
                    end_time = sorted_times[i + 1]
                else:
                    end_time = None  # Last task of the day
            else:
                # We've passed the current time
                if active_task is None:
                    # Before first task
                    return None, None, sorted_times[0]
                else:
                    # Found the end time
                    end_time = t
                    break

        return active_task, start_time, end_time

    def get_next_task(self, day: str, current_time: time) -> Tuple[str, time]:
        """
        Get the next upcoming task.

        Returns:
            Tuple of (task_description, start_time)
        """
        if day not in self.schedule:
            return None, None

        day_schedule = self.schedule[day]
        sorted_times = sorted(day_schedule.keys())

        for t in sorted_times:
            if current_time < t:
                return day_schedule[t], t

        return None, None  # No more tasks today
