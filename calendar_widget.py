"""
Calendar widget for date selection in xReminder application
"""
import tkinter as tk
from tkinter import ttk
import calendar
from datetime import datetime, date

class CalendarWidget(tk.Toplevel):
    """Calendar popup widget for date selection"""
    
    def __init__(self, parent, initial_date=None, callback=None):
        super().__init__(parent)
        self.parent = parent
        self.callback = callback
        self.selected_date = initial_date or date.today()
        
        self.title("Select Date")
        self.geometry("300x250")
        self.resizable(False, False)
        
        # Make window modal
        self.transient(parent)
        self.grab_set()
        
        # Center the window
        self.center_window()
        
        # Create calendar interface
        self.create_calendar()
        
        # Focus the window
        self.focus_force()
    
    def center_window(self):
        """Center the calendar window on parent"""
        self.update_idletasks()
        
        # Get parent position and size
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        # Calculate center position
        window_width = 300
        window_height = 250
        x = parent_x + (parent_width - window_width) // 2
        y = parent_y + (parent_height - window_height) // 2
        
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def create_calendar(self):
        """Create the calendar interface"""
        # Header frame for month/year navigation
        header_frame = ttk.Frame(self)
        header_frame.pack(fill='x', padx=10, pady=5)
        
        # Previous month button
        ttk.Button(header_frame, text="<", width=3, 
                  command=self.prev_month).pack(side='left')
        
        # Month/Year label
        self.month_year_label = ttk.Label(header_frame, font=("Arial", 12, "bold"))
        self.month_year_label.pack(side='left', expand=True)
        
        # Next month button
        ttk.Button(header_frame, text=">", width=3, 
                  command=self.next_month).pack(side='right')
        
        # Calendar frame
        self.calendar_frame = ttk.Frame(self)
        self.calendar_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Create calendar grid
        self.create_calendar_grid()
        
        # Buttons frame
        button_frame = ttk.Frame(self)
        button_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(button_frame, text="Today", 
                  command=self.select_today).pack(side='left')
        ttk.Button(button_frame, text="Cancel", 
                  command=self.cancel).pack(side='right')
        ttk.Button(button_frame, text="OK", 
                  command=self.confirm_selection).pack(side='right', padx=(0, 5))
    
    def create_calendar_grid(self):
        """Create the calendar grid for the current month"""
        # Clear existing widgets
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()
        
        # Update month/year label
        month_name = calendar.month_name[self.selected_date.month]
        self.month_year_label.config(text=f"{month_name} {self.selected_date.year}")
        
        # Day headers
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, day in enumerate(days):
            label = ttk.Label(self.calendar_frame, text=day, font=("Arial", 9, "bold"))
            label.grid(row=0, column=i, padx=1, pady=1, sticky='nsew')
        
        # Get calendar data
        cal = calendar.monthcalendar(self.selected_date.year, self.selected_date.month)
        
        # Create day buttons
        self.day_buttons = {}
        for week_num, week in enumerate(cal, 1):
            for day_num, day in enumerate(week):
                if day == 0:
                    # Empty cell for days from other months
                    label = ttk.Label(self.calendar_frame, text="")
                    label.grid(row=week_num, column=day_num, padx=1, pady=1, sticky='nsew')
                else:
                    # Day button
                    btn = tk.Button(self.calendar_frame, text=str(day), width=3, height=1,
                                   command=lambda d=day: self.select_day(d))
                    btn.grid(row=week_num, column=day_num, padx=1, pady=1, sticky='nsew')
                    self.day_buttons[day] = btn
                    
                    # Highlight selected day
                    if (day == self.selected_date.day and 
                        self.selected_date.month == self.selected_date.month and
                        self.selected_date.year == self.selected_date.year):
                        btn.config(bg='lightblue', relief='solid')
                    
                    # Highlight today
                    today = date.today()
                    if (day == today.day and 
                        self.selected_date.month == today.month and
                        self.selected_date.year == today.year):
                        btn.config(bg='lightgreen')
        
        # Configure grid weights
        for i in range(7):
            self.calendar_frame.grid_columnconfigure(i, weight=1)
    
    def select_day(self, day):
        """Select a specific day"""
        self.selected_date = date(self.selected_date.year, self.selected_date.month, day)
        self.create_calendar_grid()  # Refresh to show selection
    
    def prev_month(self):
        """Navigate to previous month"""
        if self.selected_date.month == 1:
            self.selected_date = date(self.selected_date.year - 1, 12, 1)
        else:
            self.selected_date = date(self.selected_date.year, self.selected_date.month - 1, 1)
        self.create_calendar_grid()
    
    def next_month(self):
        """Navigate to next month"""
        if self.selected_date.month == 12:
            self.selected_date = date(self.selected_date.year + 1, 1, 1)
        else:
            self.selected_date = date(self.selected_date.year, self.selected_date.month + 1, 1)
        self.create_calendar_grid()
    
    def select_today(self):
        """Select today's date"""
        self.selected_date = date.today()
        self.create_calendar_grid()
    
    def confirm_selection(self):
        """Confirm the selected date"""
        if self.callback:
            self.callback(self.selected_date)
        self.destroy()
    
    def cancel(self):
        """Cancel date selection"""
        self.destroy()

class DatePickerEntry(ttk.Frame):
    """Date picker entry widget that combines entry field with calendar popup"""
    
    def __init__(self, parent, initial_date=None, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.selected_date = initial_date or date.today()
        
        # Create entry field
        self.date_var = tk.StringVar()
        self.date_var.set(self.selected_date.strftime("%Y-%m-%d"))
        
        self.entry = ttk.Entry(self, textvariable=self.date_var, width=12, state='readonly')
        self.entry.pack(side='left', padx=(0, 2))
        
        # Create calendar button
        self.calendar_button = ttk.Button(self, text="📅", width=3, command=self.open_calendar)
        self.calendar_button.pack(side='left')
    
    def open_calendar(self):
        """Open calendar popup for date selection"""
        CalendarWidget(self, self.selected_date, self.on_date_selected)
    
    def on_date_selected(self, selected_date):
        """Handle date selection from calendar"""
        self.selected_date = selected_date
        self.date_var.set(selected_date.strftime("%Y-%m-%d"))
    
    def get_date(self):
        """Get the selected date"""
        return self.selected_date
    
    def set_date(self, new_date):
        """Set the date"""
        self.selected_date = new_date
        self.date_var.set(new_date.strftime("%Y-%m-%d"))
