#!/usr/bin/env python3
"""Debug version with verbose output."""
import tkinter as tk
import sys

print("Starting Calendar Banner Debug...")
print(f"Python: {sys.version}")
print(f"Tkinter version: {tk.TkVersion}")
print(f"Display: {sys.platform}")

try:
    from calendar_banner.parser import ScheduleParser
    from calendar_banner.scheduler import Scheduler
    from calendar_banner.config import Config

    print("Imports successful")

    # Load config
    config = Config()
    print(f"Config loaded: opacity={config.get('opacity')}, pos=({config.get('window_x')}, {config.get('window_y')})")

    # Parse calendar
    calendar_file = config.get('calendar_file', 'calendar.md')
    print(f"Loading calendar from: {calendar_file}")

    parser = ScheduleParser(calendar_file)
    parser.parse()
    print("Calendar parsed successfully")

    scheduler = Scheduler(parser)
    message = scheduler.format_status_message()
    print(f"Status message: {message}")

    # Create simple test window
    print("\nCreating Tkinter window...")
    root = tk.Tk()
    root.title("Calendar Banner - DEBUG")

    # Don't hide decorations for debugging
    # root.overrideredirect(True)

    root.attributes('-topmost', True)
    root.attributes('-alpha', 0.9)  # More opaque for debugging

    # Set position
    x = config.get('window_x', 100)
    y = config.get('window_y', 50)
    root.geometry(f'+{x}+{y}')

    print(f"Window geometry set to +{x}+{y}")

    # Create label
    label = tk.Label(
        root,
        text=message,
        bg='#2b2b2b',
        fg='#e0e0e0',
        padx=20,
        pady=10,
        font=('Arial', 12, 'bold')
    )
    label.pack()

    print("Label created and packed")
    print("\nWindow should be visible now!")
    print("Close the window to exit.")

    # Update and show
    root.update()
    print(f"Window size: {root.winfo_width()}x{root.winfo_height()}")
    print(f"Window position: {root.winfo_x()}, {root.winfo_y()}")

    root.mainloop()
    print("Mainloop exited")

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
