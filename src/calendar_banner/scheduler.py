"""Scheduler logic to determine current and next tasks."""
from datetime import datetime, time, timedelta
from typing import Tuple, Optional
from calendar_banner.parser import ScheduleParser


class Scheduler:
    """Manages schedule state and determines current/next tasks."""

    def __init__(self, parser: ScheduleParser):
        self.parser = parser

    def get_current_status(self) -> dict:
        """
        Get current task status.

        Returns:
            Dict with keys:
                - current_task: str or None
                - current_start: time or None
                - current_end: time or None
                - time_remaining: str (human readable)
                - next_task: str or None
                - next_start: time or None
        """
        now = datetime.now()
        current_day = now.strftime("%A")
        current_time = now.time()

        # Get current task
        current_task, start_time, end_time = self.parser.get_task_at_time(
            current_day, current_time
        )

        # Get next task
        next_task, next_start = self.parser.get_next_task(current_day, current_time)

        # Calculate time remaining
        time_remaining = None
        if end_time:
            time_remaining = self._calculate_time_remaining(now, end_time)

        return {
            'current_task': current_task,
            'current_start': start_time,
            'current_end': end_time,
            'time_remaining': time_remaining,
            'next_task': next_task,
            'next_start': next_start,
            'day': current_day
        }

    def _calculate_time_remaining(self, now: datetime, end_time: time) -> str:
        """Calculate human-readable time remaining until end_time."""
        # Create datetime object for end time today
        end_datetime = datetime.combine(now.date(), end_time)

        # If end time is before now, it must be referring to tomorrow
        if end_datetime <= now:
            end_datetime += timedelta(days=1)

        delta = end_datetime - now
        total_minutes = int(delta.total_seconds() / 60)

        if total_minutes < 60:
            return f"{total_minutes} min"
        else:
            hours = total_minutes // 60
            minutes = total_minutes % 60
            if minutes == 0:
                return f"{hours}h"
            return f"{hours}h {minutes}min"

    def format_status_message(self) -> str:
        """Format the status as a display string for the banner."""
        status = self.get_current_status()

        parts = []

        # Current task
        if status['current_task']:
            current_msg = f"Current: {status['current_task']}"
            if status['time_remaining']:
                current_msg += f" ({status['time_remaining']} left)"
            parts.append(current_msg)
        else:
            parts.append("Current: Free time")

        # Next task
        if status['next_task'] and status['next_start']:
            next_msg = f"Next: {status['next_task']} at {status['next_start'].strftime('%H:%M')}"
            parts.append(next_msg)
        else:
            parts.append("Next: No more tasks today")

        return " | ".join(parts)
