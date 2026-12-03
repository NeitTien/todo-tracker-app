import tkinter as tk
from tkinter import messagebox
from app_storage import AppStorage
import calendar
import datetime
from pathlib import Path
#import holidays #Potentially can be used to insert holidays to the calendar
import settings
import dashboard_view
import calendar_view
import sidebar_view
import blocker #** BLOCKER FEATURE

import time

class App(tk.Tk):
    def __init__(self):
        #This INIT a WINDOW object for Tkinter Function
        super().__init__()
        self.title("Limiter")
        self.geometry("1600x900")

        #Icon for the application
        self.BASE_DIR = Path(__file__).resolve().parent #relative Path to the main.py file
        self.icon_path = self.BASE_DIR / "assets" / "icon.png" #location of icon
        self.icon = tk.PhotoImage(file=self.icon_path) #icon object
        self.iconphoto(True, self.icon) #True mean use the icon as default for this

        #Storage is separate from the original views.
        self.storage = AppStorage(self.BASE_DIR)
        self.storage_ready = False
        self.autosave_job = None
        self.reminder_job = None

        #Execute these function
        self.create_frames()
        #Keep the existing close handler, including any blocker cleanup.
        self.original_close_command = self.protocol("WM_DELETE_WINDOW")
        try:
            self.storage.load_data(self)
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror(
                "Could not load progress",
                f"{error}\n\nSave file: {self.storage.data_file}\n"
                "The existing save has not been overwritten.",
                parent=self,
            )
            self.finish_close()
            raise SystemExit(1)
        self.storage_ready = True
        self.protocol("WM_DELETE_WINDOW", self.close_app)
        self.some_logic()
        self.app_scaling()
        self.autosave_job = self.after(1000, self.autosave_progress)
        self.reminder_job = self.after(1000, self.reminder_tick) #** REMINDERS: first check right after start
        if self.settings.get_daily_summary():
            #** DUE TODAY: list everything due today once the window is up
            self.after(500, self.calendar.assignment_manager.show_daily_summary)
    
    def create_frames(self):
        #Main Frame with the App as Parent
        self.main_frame = tk.Frame(self)
        self.main_frame.grid(
            row=0,
            column=1,
            pady=30,
            sticky="nsew"
        )

        #Calendar View object
        self.calendar = calendar_view.CalendarView(self.main_frame)

        #Dashboard View object
        self.dashboard = dashboard_view.DashboardView(self.main_frame, self.calendar.assignment_manager)

        #Settings Option object
        self.settings = settings.Settings(self)

        #** BLOCKER FEATURE: Blocker object (blocks sites/apps)
        self.blocker = blocker.Blocker(self)

        #Sidebar View object
        self.sidebar = sidebar_view.SidebarView(self, self.calendar, self.dashboard, self.settings, self.blocker) 
        #** blocker passed in

        #Refresh on_change
        self.calendar.assignment_manager.on_change = self.refresh_views
        self.calendar.assignment_manager.on_select = self.calendar.update_selected_date

    def some_logic(self):
        #** TODAY: always open on today's date (and its month), not wherever it was left last time
        today = datetime.date.today()
        self.calendar.current_year = today.year
        self.calendar.current_month = today.month
        self.calendar.update_year_label()
        self.calendar.update_month_label()
        self.calendar.assignment_manager.select_date(today)
        #Order the loaded tasks the way the Settings say (difficulty or time)
        self.calendar.assignment_manager.set_default_reminder(self.settings.get_default_reminder())
        self.calendar.assignment_manager.set_sort_mode(self.settings.get_task_sort(), notify=False)
        self.calendar.update_calendar_day()
        self.dashboard.refresh_dashboard()
        if self.settings.get_default_view() == "calendar":
            self.sidebar.switch_calendar_view()
        else:
            self.sidebar.switch_dashboard_view()
    def app_scaling(self):
        #Window Grid behavior
        self.grid_columnconfigure(0, weight=0) #Sidebar Frame
        self.grid_columnconfigure(1, weight=1) #Main Frame
        self.grid_rowconfigure(0, weight=1)

        #Main Frame Grid behavior
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

    def refresh_views(self):
        #t = time.perf_counter()
        self.calendar.update_calendar_day()
        #t0 = time.perf_counter()
        self.dashboard.refresh_dashboard()
        #t1 = time.perf_counter()
        self.save_progress()
        #t2 = time.perf_counter()
        #print(f"calendar {1000*(t0-t):.1f} | dashboard {1000*(t1-t0):.1f} | save {1000*(t2-t1):.1f} ms")

    def save_progress(self, show_error=True):
        if not self.storage_ready:
            return False
        try:
            self.storage.save_data(self)
        except (OSError, ValueError, TypeError) as error:
            if show_error:
                messagebox.showerror(
                    "Could not save progress",
                    f"{error}\n\nSave file: {self.storage.data_file}\n"
                    "Keep Limiter open and try again after fixing the problem.",
                    parent=self,
                )
            else:
                self.calendar.assignment_manager.status.set(
                    "Progress could not be saved. Keep Limiter open and check the save folder."
                )
            return False
        return True

    def autosave_progress(self):
        #Also captures month navigation and compatible blocker-list changes.
        #AppStorage skips disk writes when the data has not changed.
        self.autosave_job = None
        self.save_progress(show_error=False)
        self.autosave_job = self.after(1000, self.autosave_progress)

    #** REMINDERS: every 30 seconds, show a popup for tasks whose reminder time has come
    def reminder_tick(self):
        self.reminder_job = None
        try:
            self.calendar.assignment_manager.check_reminders()
        except Exception as error: #A reminder problem must never stop the app
            print("Reminder check failed:", error)
        self.reminder_job = self.after(30000, self.reminder_tick)

    def close_app(self):
        if self.save_progress():
            self.finish_close()

    def finish_close(self):
        if self.reminder_job is not None:
            self.after_cancel(self.reminder_job)
            self.reminder_job = None
        if self.autosave_job is not None:
            self.after_cancel(self.autosave_job)
            self.autosave_job = None
        if self.original_close_command:
            #Run the original Tk close callback, preserving blocker cleanup.
            self.tk.call("eval", self.original_close_command)
        else:
            self.destroy()

#This make the app stay opened and not instantly close after opening
if __name__ == "__main__":
    app = App()
    app.mainloop()