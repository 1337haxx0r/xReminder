"""
Edit reminder dialog for xReminder application
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date, time
from database import Reminder
from calendar_widget import DatePickerEntry

class EditReminderDialog:
    """Dialog for editing existing reminders"""
    
    def __init__(self, parent, reminder: Reminder, callback=None):
        self.parent = parent
        self.reminder = reminder
        self.callback = callback
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Edit Reminder")
        self.dialog.geometry("500x300")
        self.dialog.resizable(False, False)
        
        # Make window modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the window
        self.center_window()
        
        # Create UI
        self.create_widgets()
        
        # Load reminder data
        self.load_reminder_data()
        
        # Focus the dialog
        self.dialog.focus_force()
    
    def center_window(self):
        """Center the dialog window on parent"""
        self.dialog.update_idletasks()
        
        # Get parent position and size
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        # Calculate center position
        window_width = 500
        window_height = 300
        x = parent_x + (parent_width - window_width) // 2
        y = parent_y + (parent_height - window_height) // 2
        
        self.dialog.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def create_widgets(self):
        """Create the dialog widgets"""
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Edit Reminder", font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Reminder text
        ttk.Label(main_frame, text="Reminder Text:").grid(row=1, column=0, sticky='w', pady=5)
        self.text_var = tk.StringVar()
        self.text_entry = ttk.Entry(main_frame, textvariable=self.text_var, width=40)
        self.text_entry.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Date
        ttk.Label(main_frame, text="Date:").grid(row=2, column=0, sticky='w', pady=5)
        date_frame = ttk.Frame(main_frame)
        date_frame.grid(row=2, column=1, sticky='w', pady=5, padx=(10, 0))
        self.date_picker = DatePickerEntry(date_frame)
        self.date_picker.pack(side='left')
        
        # Time
        ttk.Label(main_frame, text="Time:").grid(row=3, column=0, sticky='w', pady=5)
        time_frame = ttk.Frame(main_frame)
        time_frame.grid(row=3, column=1, sticky='w', pady=5, padx=(10, 0))
        self.time_var = tk.StringVar()
        self.time_entry = ttk.Entry(time_frame, textvariable=self.time_var, width=10)
        self.time_entry.pack(side='left')
        ttk.Label(time_frame, text="(HH:MM)").pack(side='left', padx=(5, 0))
        
        # Frequency
        ttk.Label(main_frame, text="Frequency:").grid(row=4, column=0, sticky='w', pady=5)
        freq_frame = ttk.Frame(main_frame)
        freq_frame.grid(row=4, column=1, sticky='w', pady=5, padx=(10, 0))
        self.frequency_var = tk.StringVar()
        frequency_combo = ttk.Combobox(
            freq_frame,
            textvariable=self.frequency_var,
            values=["once", "daily", "weekly"],
            state="readonly",
            width=10
        )
        frequency_combo.pack(side='left')
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=(30, 0))
        
        # Save Changes button
        ttk.Button(button_frame, text="Save Changes", 
                  command=self.save_changes).pack(side='left', padx=(0, 10))
        
        # Delete Reminder button
        ttk.Button(button_frame, text="Delete Reminder", 
                  command=self.delete_reminder).pack(side='left', padx=(0, 10))
        
        # Cancel button
        ttk.Button(button_frame, text="Cancel", 
                  command=self.cancel).pack(side='left')
        
        # Configure grid weights
        main_frame.grid_columnconfigure(1, weight=1)
    
    def load_reminder_data(self):
        """Load the reminder data into the form"""
        # Set text
        self.text_var.set(self.reminder.text)
        
        # Set date
        reminder_date = self.reminder.reminder_datetime.date()
        self.date_picker.set_date(reminder_date)
        
        # Set time
        reminder_time = self.reminder.reminder_datetime.time()
        self.time_var.set(reminder_time.strftime("%H:%M"))
        
        # Set frequency
        self.frequency_var.set(self.reminder.frequency)
    
    def save_changes(self):
        """Save the changes to the reminder"""
        try:
            # Validate inputs
            text = self.text_var.get().strip()
            if not text:
                messagebox.showerror("Error", "Please enter reminder text")
                return
            
            # Get date and time
            selected_date = self.date_picker.get_date()
            time_str = self.time_var.get().strip()
            
            # Parse time
            time_obj = datetime.strptime(time_str, "%H:%M").time()
            reminder_datetime = datetime.combine(selected_date, time_obj)
            
            # Check if the time is in the past for one-time reminders
            if (self.frequency_var.get() == "once" and 
                reminder_datetime <= datetime.now()):
                if not messagebox.askyesno("Past Time", 
                    "The selected time is in the past. Do you want to save it anyway?"):
                    return
            
            # Update reminder object
            self.reminder.text = text
            self.reminder.reminder_datetime = reminder_datetime
            self.reminder.frequency = self.frequency_var.get()
            
            # Set result and close
            self.result = "save"
            self.close_dialog()
            
        except ValueError:
            messagebox.showerror("Error", "Invalid time format. Use HH:MM format (e.g., 14:30)")
    
    def delete_reminder(self):
        """Delete the reminder with confirmation"""
        if messagebox.askyesno("Confirm Delete", 
                              f"Are you sure you want to delete this reminder?\n\n'{self.reminder.text}'"):
            self.result = "delete"
            self.close_dialog()
    
    def cancel(self):
        """Cancel the edit operation"""
        self.result = "cancel"
        self.close_dialog()
    
    def close_dialog(self):
        """Close the dialog and call callback"""
        if self.callback:
            self.callback(self.result, self.reminder)
        self.dialog.destroy()

def show_edit_reminder_dialog(parent, reminder: Reminder, callback=None):
    """Show the edit reminder dialog"""
    return EditReminderDialog(parent, reminder, callback)
