"""Tkinter-based banner window for displaying schedule."""
import tkinter as tk
from tkinter import ttk, font
from datetime import datetime, timedelta
import os
from calendar_banner.scheduler import Scheduler
from calendar_banner.parser import ScheduleParser
from calendar_banner.config import Config


class ScheduleBanner:
    """Always-on-top transparent banner showing current and next tasks."""

    def __init__(self, config: Config):
        self.config = config
        self.root = tk.Tk()
        self.root.title("Calendar Banner")

        # Initialize parser and scheduler
        calendar_file = self.config.get('calendar_file', 'calendar.md')
        self.calendar_file = calendar_file
        self.last_file_check = datetime.now()
        self.file_mtime = None

        try:
            self.parser = ScheduleParser(calendar_file)
            self.parser.parse()
            if os.path.exists(calendar_file):
                self.file_mtime = os.path.getmtime(calendar_file)
        except Exception as e:
            print(f"Error loading calendar: {e}")
            self.parser = None

        self.scheduler = Scheduler(self.parser) if self.parser else None

        # Configure window
        self._setup_window()

        # Create UI
        self._create_widgets()

        # Start update loop
        self._update_display()

        self._drag_data = {'x': 0, 'y': 0}

    def _setup_window(self):
        """Configure window properties."""
        # Remove window decorations (can be disabled for debugging)
        # Set to False to see window with decorations
        use_borderless = self.config.get('borderless', False)
        if use_borderless:
            self.root.overrideredirect(True)

        # Set always on top
        self.root.attributes('-topmost', True)

        # Set transparency (default to 0.92 for better visibility)
        opacity = self.config.get('opacity', 0.92)
        self.root.attributes('-alpha', opacity)

        # Set position from config
        x = self.config.get('window_x', 100)
        y = self.config.get('window_y', 50)
        self.root.geometry(f'+{x}+{y}')

        # Set background color - darker, richer background
        self.root.configure(bg='#1e1e2e')

    def _create_widgets(self):
        """Create UI widgets with beautiful boxed design."""
        # Main container with dark background
        container = tk.Frame(self.root, bg='#181825', padx=16, pady=16)
        container.pack(fill='both', expand=True)

        # CURRENT TASK BOX - Highlighted with colored border
        current_box = tk.Frame(container, bg='#313244', bd=2, relief='solid',
                               highlightthickness=2, highlightbackground='#89b4fa',
                               highlightcolor='#89b4fa')
        current_box.pack(fill='x', pady=(0, 12))

        current_inner = tk.Frame(current_box, bg='#313244', padx=20, pady=16)
        current_inner.pack(fill='both', expand=True)

        self.current_label = tk.Label(
            current_inner,
            text="CURRENT",
            bg='#313244',
            fg='#89b4fa',
            font=('Liberation Sans', 11, 'bold'),
            anchor='w'
        )
        self.current_label.pack(anchor='w')

        self.current_task = tk.Label(
            current_inner,
            text="Loading...",
            bg='#313244',
            fg='#ffffff',
            font=('Liberation Sans', 18, 'bold'),
            anchor='w',
            wraplength=600,
            justify='left'
        )
        self.current_task.pack(anchor='w', pady=(6, 4))

        self.current_time = tk.Label(
            current_inner,
            text="",
            bg='#313244',
            fg='#f38ba8',
            font=('Liberation Sans', 13),
            anchor='w'
        )
        self.current_time.pack(anchor='w')

        # UP NEXT BOX - More subtle, grayish
        next_box = tk.Frame(container, bg='#1e1e2e', bd=1, relief='solid',
                            highlightthickness=1, highlightbackground='#45475a',
                            highlightcolor='#45475a')
        next_box.pack(fill='x')

        next_inner = tk.Frame(next_box, bg='#1e1e2e', padx=20, pady=14)
        next_inner.pack(fill='both', expand=True)

        self.next_label = tk.Label(
            next_inner,
            text="UP NEXT",
            bg='#1e1e2e',
            fg='#6c7086',
            font=('Liberation Sans', 10, 'bold'),
            anchor='w'
        )
        self.next_label.pack(anchor='w')

        self.next_task = tk.Label(
            next_inner,
            text="",
            bg='#1e1e2e',
            fg='#9399b2',
            font=('Liberation Sans', 14),
            anchor='w',
            wraplength=600,
            justify='left'
        )
        self.next_task.pack(anchor='w', pady=(4, 0))

        # Make all widgets draggable
        for widget in [container, current_box, current_inner, next_box, next_inner,
                       self.current_label, self.current_task, self.current_time,
                       self.next_label, self.next_task]:
            widget.bind('<Button-1>', self._start_drag)
            widget.bind('<B1-Motion>', self._on_drag)
            widget.bind('<ButtonRelease-1>', self._stop_drag)

    def _update_display(self):
        """Update the banner text with current schedule status."""
        # Check if we need to reload the file
        self._check_file_update()

        if self.scheduler:
            try:
                status = self.scheduler.get_current_status()

                # Update current task
                if status['current_task']:
                    self.current_task.config(text=status['current_task'])
                    if status['time_remaining']:
                        self.current_time.config(text=f"{status['time_remaining']} remaining")
                    else:
                        self.current_time.config(text="")
                else:
                    self.current_task.config(text="Free time")
                    self.current_time.config(text="")

                # Update next task
                if status['next_task'] and status['next_start']:
                    self.next_task.config(
                        text=f"{status['next_task']} • {status['next_start'].strftime('%H:%M')}"
                    )
                else:
                    self.next_task.config(text="No more tasks today")

            except Exception as e:
                self.current_task.config(text=f"Error: {e}")
                self.current_time.config(text="")
                self.next_task.config(text="")
        else:
            self.current_task.config(text="Calendar file not found")
            self.current_time.config(text="")
            self.next_task.config(text="")

        # Schedule next update
        update_interval = self.config.get('update_interval_seconds', 60) * 1000
        self.root.after(update_interval, self._update_display)

    def _check_file_update(self):
        """Check if calendar file has been modified and reload if necessary."""
        now = datetime.now()
        check_interval_hours = self.config.get('check_file_interval_hours', 24)

        # Check once per day + at startup (first check)
        if self.last_file_check is None or \
           (now - self.last_file_check) >= timedelta(hours=check_interval_hours):

            if os.path.exists(self.calendar_file):
                current_mtime = os.path.getmtime(self.calendar_file)

                # Reload if file was modified
                if self.file_mtime is None or current_mtime > self.file_mtime:
                    try:
                        self.parser = ScheduleParser(self.calendar_file)
                        self.parser.parse()
                        self.scheduler = Scheduler(self.parser)
                        self.file_mtime = current_mtime
                        print(f"Reloaded calendar at {now}")
                    except Exception as e:
                        print(f"Error reloading calendar: {e}")

            self.last_file_check = now

    def _start_drag(self, event):
        """Start dragging the window."""
        self._drag_data['x'] = event.x
        self._drag_data['y'] = event.y

    def _on_drag(self, event):
        """Handle window dragging."""
        x = self.root.winfo_x() + (event.x - self._drag_data['x'])
        y = self.root.winfo_y() + (event.y - self._drag_data['y'])
        self.root.geometry(f'+{x}+{y}')

    def _stop_drag(self, event):
        """Stop dragging and save position."""
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        self.config.update_position(x, y)

    def run(self):
        """Start the application main loop."""
        self.root.mainloop()
