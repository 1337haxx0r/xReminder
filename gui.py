"""
Main GUI for xReminder application
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import threading
from reminder_engine import reminder_engine
from database import Reminder
from reminder_popup import popup_manager
from settings_window import SettingsWindow
from calendar_widget import DatePickerEntry
from edit_reminder_dialog import show_edit_reminder_dialog

class ReminderGUI:
    """Main GUI application class"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("xReminder - Cross-Platform Reminder Application")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Configure grid weights for responsive design
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # View mode tracking
        self.current_view = "upcoming"  # "upcoming" or "all_by_frequency"
        
        self.create_menu()
        self.setup_gui()
        self.setup_callbacks()
        self.start_time_update()

        # Start reminder engine first
        try:
            reminder_engine.start()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to initialize database:\n{e}")
            self.root.destroy()
            return

        # Load reminders immediately after engine starts
        self.refresh_upcoming_reminders()
        self.start_reminder_refresh_timer()

    def create_menu(self):
        """Create the application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Settings...", command=self.open_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)

        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Upcoming Reminders (24h)", command=self.show_upcoming_view)
        view_menu.add_command(label="All Reminders by Frequency", command=self.show_all_by_frequency_view)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def setup_gui(self):
        """Setup the main GUI components"""
        # Row 1: Current date and time display
        self.create_datetime_row()
        
        # Row 2: Reminder input form
        self.create_input_form_row()
        
        # Row 3: Upcoming reminders list
        self.create_reminders_list_row()
    
    def create_datetime_row(self):
        """Create the date/time display row"""
        datetime_frame = ttk.Frame(self.root, padding="10")
        datetime_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        datetime_frame.grid_columnconfigure(0, weight=1)
        
        self.datetime_label = ttk.Label(
            datetime_frame, 
            text="", 
            font=("Arial", 16, "bold"),
            anchor="center"
        )
        self.datetime_label.grid(row=0, column=0, sticky="ew")
    
    def create_input_form_row(self):
        """Create the reminder input form row"""
        form_frame = ttk.LabelFrame(self.root, text="Add New Reminder", padding="10")
        form_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        form_frame.grid_columnconfigure(0, weight=1)
        
        # Text input
        text_frame = ttk.Frame(form_frame)
        text_frame.grid(row=0, column=0, sticky="ew", pady=2)
        text_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(text_frame, text="Reminder Text:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.text_entry = ttk.Entry(text_frame, font=("Arial", 10))
        self.text_entry.grid(row=0, column=1, sticky="ew")
        self.text_entry.bind('<Return>', self.add_reminder_event)
        
        # Date and time inputs
        datetime_frame = ttk.Frame(form_frame)
        datetime_frame.grid(row=1, column=0, sticky="ew", pady=2)
        
        # Date input with calendar picker
        ttk.Label(datetime_frame, text="Date:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.date_picker = DatePickerEntry(datetime_frame, initial_date=datetime.now().date())
        self.date_picker.grid(row=0, column=1, sticky="w", padx=(0, 10))
        
        # Time input
        ttk.Label(datetime_frame, text="Time:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.time_entry = ttk.Entry(datetime_frame, width=8)
        self.time_entry.grid(row=0, column=3, sticky="w", padx=(0, 10))
        self.time_entry.insert(0, (datetime.now() + timedelta(minutes=5)).strftime("%H:%M"))
        
        # Frequency dropdown
        ttk.Label(datetime_frame, text="Frequency:").grid(row=0, column=4, sticky="w", padx=(0, 5))
        self.frequency_var = tk.StringVar(value="once")
        frequency_combo = ttk.Combobox(
            datetime_frame, 
            textvariable=self.frequency_var,
            values=["once", "daily", "weekly"],
            state="readonly",
            width=8
        )
        frequency_combo.grid(row=0, column=5, sticky="w", padx=(0, 10))
        
        # Submit button
        self.submit_button = ttk.Button(
            datetime_frame, 
            text="Add Reminder", 
            command=self.add_reminder
        )
        self.submit_button.grid(row=0, column=6, sticky="w")
    
    def create_reminders_list_row(self):
        """Create the reminders list row"""
        self.list_frame = ttk.LabelFrame(self.root, text="Upcoming Reminders (Next 24 Hours)", padding="10")
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        self.list_frame.grid_rowconfigure(1, weight=1)  # Changed to row 1 for treeview
        self.list_frame.grid_columnconfigure(0, weight=1)

        # Add view toggle buttons
        view_button_frame = ttk.Frame(self.list_frame)
        view_button_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))

        ttk.Button(view_button_frame, text="Upcoming (24h)",
                  command=self.show_upcoming_view).pack(side='left', padx=(0, 5))
        ttk.Button(view_button_frame, text="All by Frequency",
                  command=self.show_all_by_frequency_view).pack(side='left')
        
        # Create treeview for reminders list
        columns = ("Time", "Text", "Frequency")
        self.reminders_tree = ttk.Treeview(self.list_frame, columns=columns, show="headings", height=10)
        
        # Configure columns
        self.reminders_tree.heading("Time", text="Scheduled Time")
        self.reminders_tree.heading("Text", text="Reminder Text")
        self.reminders_tree.heading("Frequency", text="Frequency")
        
        self.reminders_tree.column("Time", width=150, minwidth=100)
        self.reminders_tree.column("Text", width=400, minwidth=200)
        self.reminders_tree.column("Frequency", width=100, minwidth=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.list_frame, orient="vertical", command=self.reminders_tree.yview)
        self.reminders_tree.configure(yscrollcommand=scrollbar.set)

        # Grid the treeview and scrollbar (now in row 1)
        self.reminders_tree.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")
        
        # Add context menu for reminders
        self.create_context_menu()
        self.reminders_tree.bind("<Button-3>", self.show_context_menu)  # Right-click
        self.reminders_tree.bind("<Double-1>", self.edit_selected_reminder)  # Double-click
    
    def create_context_menu(self):
        """Create context menu for reminder list"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Edit Reminder", command=self.edit_selected_reminder)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Delete Reminder", command=self.delete_selected_reminder)
    
    def show_context_menu(self, event):
        """Show context menu on right-click"""
        item = self.reminders_tree.identify_row(event.y)
        if item:
            self.reminders_tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def setup_callbacks(self):
        """Setup callbacks for reminder engine events"""
        reminder_engine.add_callback('reminder_triggered', self.on_reminder_triggered)
        reminder_engine.add_callback('reminder_added', self.on_reminder_added)
        reminder_engine.add_callback('reminder_updated', self.on_reminder_updated)
        reminder_engine.add_callback('reminder_deleted', self.on_reminder_deleted)

    def start_time_update(self):
        """Start the real-time clock update"""
        self.update_datetime()

    def update_datetime(self):
        """Update the date/time display"""
        now = datetime.now()
        datetime_str = now.strftime("%A, %B %d, %Y - %I:%M:%S %p")
        self.datetime_label.config(text=datetime_str)

        # Schedule next update
        self.root.after(1000, self.update_datetime)

    def add_reminder_event(self, event):
        """Handle Enter key press in text entry"""
        self.add_reminder()

    def add_reminder(self):
        """Add a new reminder"""
        text = self.text_entry.get().strip()
        selected_date = self.date_picker.get_date()
        time_str = self.time_entry.get().strip()
        frequency = self.frequency_var.get()

        if not text:
            messagebox.showerror("Error", "Please enter reminder text")
            return

        try:
            # Parse time and combine with selected date
            time_obj = datetime.strptime(time_str, "%H:%M").time()
            reminder_datetime = datetime.combine(selected_date, time_obj)

            # Check if the time is in the past
            if reminder_datetime <= datetime.now():
                if not messagebox.askyesno("Past Time",
                    "The selected time is in the past. Do you want to schedule it anyway?"):
                    return

            # Add reminder through engine
            reminder_engine.add_reminder(text, reminder_datetime, frequency)

            # Clear form
            self.text_entry.delete(0, tk.END)
            self.time_entry.delete(0, tk.END)
            self.time_entry.insert(0, (datetime.now() + timedelta(minutes=5)).strftime("%H:%M"))

        except ValueError as e:
            messagebox.showerror("Error", f"Invalid time format. Use HH:MM format (e.g., 14:30)")

    def get_selected_reminder_id(self):
        """Get the ID of the currently selected reminder"""
        selection = self.reminders_tree.selection()
        if not selection:
            return None

        item = selection[0]
        tags = self.reminders_tree.item(item)['tags']

        if not tags:
            return None

        # Skip header rows
        if tags[0] == "header":
            return None

        # Handle both string and integer tags
        try:
            if isinstance(tags[0], str):
                return int(tags[0]) if tags[0].isdigit() else None
            elif isinstance(tags[0], int):
                return tags[0]
            else:
                return None
        except (ValueError, TypeError):
            return None

    def get_reminder_by_id(self, reminder_id):
        """Get a reminder object by its ID"""
        reminders = reminder_engine.get_reminders()
        for reminder in reminders:
            if reminder.id == reminder_id:
                return reminder
        return None

    def edit_selected_reminder(self, event=None):
        """Edit the selected reminder"""
        reminder_id = self.get_selected_reminder_id()
        if not reminder_id:
            return

        reminder = self.get_reminder_by_id(reminder_id)
        if not reminder:
            messagebox.showerror("Error", "Reminder not found")
            return

        # Show edit dialog
        show_edit_reminder_dialog(self.root, reminder, self.on_edit_reminder_result)

    def on_edit_reminder_result(self, result, reminder):
        """Handle the result of the edit reminder dialog"""
        if result == "save":
            try:
                reminder_engine.update_reminder(reminder)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update reminder:\n{e}")

        elif result == "delete":
            try:
                reminder_engine.delete_reminder(reminder.id)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete reminder:\n{e}")

        # Cancel doesn't need any action

    def delete_selected_reminder(self):
        """Delete the selected reminder"""
        reminder_id = self.get_selected_reminder_id()
        if not reminder_id:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this reminder?"):
            try:
                reminder_engine.delete_reminder(reminder_id)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete reminder:\n{e}")

    def refresh_reminders_list(self):
        """Refresh the reminders list based on current view mode"""
        # Clear existing items
        for item in self.reminders_tree.get_children():
            self.reminders_tree.delete(item)

        if self.current_view == "upcoming":
            self.refresh_upcoming_reminders()
        elif self.current_view == "all_by_frequency":
            self.refresh_all_by_frequency()

    def refresh_upcoming_reminders(self):
        """Refresh the upcoming reminders list"""
        # Get upcoming reminders
        upcoming = reminder_engine.get_upcoming_reminders(24)

        for reminder in upcoming:
            time_str = reminder.reminder_datetime.strftime("%m/%d %H:%M")
            self.reminders_tree.insert(
                "",
                "end",
                values=(time_str, reminder.text, reminder.frequency.title()),
                tags=(str(reminder.id),)
            )

    def refresh_all_by_frequency(self):
        """Refresh the all reminders list grouped by frequency"""
        # Get all active reminders
        all_reminders = reminder_engine.get_reminders(active_only=True)

        # Group by frequency
        frequency_groups = {"once": [], "daily": [], "weekly": []}
        for reminder in all_reminders:
            if reminder.frequency in frequency_groups:
                frequency_groups[reminder.frequency].append(reminder)

        # Insert reminders grouped by frequency
        for frequency in ["once", "daily", "weekly"]:
            if frequency_groups[frequency]:
                # Add frequency header
                self.reminders_tree.insert(
                    "",
                    "end",
                    values=(f"--- {frequency.upper()} REMINDERS ---", "", ""),
                    tags=("header",)
                )

                # Sort reminders by datetime within each frequency group
                sorted_reminders = sorted(frequency_groups[frequency],
                                        key=lambda r: r.reminder_datetime)

                for reminder in sorted_reminders:
                    time_str = reminder.reminder_datetime.strftime("%m/%d %H:%M")
                    self.reminders_tree.insert(
                        "",
                        "end",
                        values=(time_str, reminder.text, reminder.frequency.title()),
                        tags=(str(reminder.id),)
                    )

        # Configure header styling
        self.reminders_tree.tag_configure("header", background="lightgray", font=("Arial", 9, "bold"))

    def start_reminder_refresh_timer(self):
        """Start the reminder refresh timer with increased frequency"""
        self.refresh_reminders_list()
        # Schedule next refresh every 5 seconds for real-time accuracy
        self.root.after(5000, self.start_reminder_refresh_timer)

    def show_upcoming_view(self):
        """Switch to upcoming reminders view"""
        self.current_view = "upcoming"
        self.list_frame.config(text="Upcoming Reminders (Next 24 Hours)")
        self.refresh_reminders_list()

    def show_all_by_frequency_view(self):
        """Switch to all reminders by frequency view"""
        self.current_view = "all_by_frequency"
        self.list_frame.config(text="All Reminders (Grouped by Frequency)")
        self.refresh_reminders_list()

    def on_reminder_triggered(self, reminder: Reminder):
        """Handle reminder triggered event"""
        # Show popup window for the triggered reminder
        popup_manager.show_reminder(reminder)

    def on_reminder_added(self, reminder: Reminder):
        """Handle reminder added event"""
        # Immediate refresh for new reminder
        self.refresh_reminders_list()

    def on_reminder_updated(self, reminder: Reminder):
        """Handle reminder updated event"""
        # Immediate refresh for updated reminder
        self.refresh_reminders_list()

    def on_reminder_deleted(self, reminder_id: int):
        """Handle reminder deleted event"""
        # Immediate refresh to remove deleted reminder
        self.refresh_reminders_list()

    def run(self):
        """Start the GUI application"""
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.root.mainloop()
        except KeyboardInterrupt:
            self.on_closing()

    def open_settings(self):
        """Open the settings window"""
        SettingsWindow(self.root)

    def show_about(self):
        """Show about dialog"""
        about_text = """xReminder - Cross-Platform Reminder Application

Version: 1.0.0

A simple yet powerful reminder application that supports:
• Local SQLite database storage
• Optional MariaDB database connectivity
• Text-to-speech announcements
• Cross-platform compatibility (Windows, macOS, Linux)
• Recurring reminders (daily, weekly)
• Prominent popup notifications

Developed with Python and tkinter for maximum compatibility.
"""
        messagebox.showinfo("About xReminder", about_text)

    def on_closing(self):
        """Handle application closing"""
        popup_manager.close_all_popups()
        reminder_engine.stop()
        self.root.destroy()
