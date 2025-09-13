"""
Settings/Configuration window for xReminder application
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from config import config

class SettingsWindow:
    """Settings configuration window"""
    
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("xReminder Settings")
        self.window.geometry("500x400")
        self.window.resizable(False, False)
        
        # Make window modal
        self.window.transient(parent)
        self.window.grab_set()
        
        # Center the window
        self.center_window()
        
        # Create UI
        self.create_widgets()
        
        # Load current settings
        self.load_settings()
    
    def center_window(self):
        """Center the settings window on parent"""
        self.window.update_idletasks()
        
        # Get parent position and size
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        # Calculate center position
        window_width = 500
        window_height = 400
        x = parent_x + (parent_width - window_width) // 2
        y = parent_y + (parent_height - window_height) // 2
        
        self.window.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def create_widgets(self):
        """Create the settings UI widgets"""
        # Create notebook for tabs
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Database settings tab
        self.create_database_tab(notebook)
        
        # TTS settings tab
        self.create_tts_tab(notebook)
        
        # General settings tab
        self.create_general_tab(notebook)
        
        # Buttons frame
        button_frame = ttk.Frame(self.window)
        button_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        # Save and Cancel buttons
        ttk.Button(button_frame, text="Save", command=self.save_settings).pack(side='right', padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=self.cancel).pack(side='right')
        ttk.Button(button_frame, text="Reset to Defaults", command=self.reset_defaults).pack(side='left')
    
    def create_database_tab(self, notebook):
        """Create database settings tab"""
        db_frame = ttk.Frame(notebook)
        notebook.add(db_frame, text="Database")
        
        # Database type selection
        ttk.Label(db_frame, text="Database Type:").grid(row=0, column=0, sticky='w', padx=10, pady=10)
        self.db_type_var = tk.StringVar()
        db_type_frame = ttk.Frame(db_frame)
        db_type_frame.grid(row=0, column=1, sticky='w', padx=10, pady=10)
        
        ttk.Radiobutton(db_type_frame, text="SQLite (Local)", variable=self.db_type_var, 
                       value="sqlite", command=self.on_db_type_change).pack(anchor='w')
        ttk.Radiobutton(db_type_frame, text="MariaDB (Remote)", variable=self.db_type_var, 
                       value="mariadb", command=self.on_db_type_change).pack(anchor='w')
        
        # MariaDB settings (initially disabled)
        self.mariadb_frame = ttk.LabelFrame(db_frame, text="MariaDB Settings")
        self.mariadb_frame.grid(row=1, column=0, columnspan=2, sticky='ew', padx=10, pady=10)
        self.mariadb_frame.grid_columnconfigure(1, weight=1)
        
        # MariaDB host
        ttk.Label(self.mariadb_frame, text="Host:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.mariadb_host_var = tk.StringVar()
        ttk.Entry(self.mariadb_frame, textvariable=self.mariadb_host_var).grid(row=0, column=1, sticky='ew', padx=5, pady=5)
        
        # MariaDB port
        ttk.Label(self.mariadb_frame, text="Port:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.mariadb_port_var = tk.StringVar()
        ttk.Entry(self.mariadb_frame, textvariable=self.mariadb_port_var).grid(row=1, column=1, sticky='ew', padx=5, pady=5)
        
        # MariaDB user
        ttk.Label(self.mariadb_frame, text="Username:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.mariadb_user_var = tk.StringVar()
        ttk.Entry(self.mariadb_frame, textvariable=self.mariadb_user_var).grid(row=2, column=1, sticky='ew', padx=5, pady=5)
        
        # MariaDB password
        ttk.Label(self.mariadb_frame, text="Password:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.mariadb_password_var = tk.StringVar()
        ttk.Entry(self.mariadb_frame, textvariable=self.mariadb_password_var, show='*').grid(row=3, column=1, sticky='ew', padx=5, pady=5)
        
        # MariaDB database
        ttk.Label(self.mariadb_frame, text="Database:").grid(row=4, column=0, sticky='w', padx=5, pady=5)
        self.mariadb_database_var = tk.StringVar()
        ttk.Entry(self.mariadb_frame, textvariable=self.mariadb_database_var).grid(row=4, column=1, sticky='ew', padx=5, pady=5)
        
        # Test connection button
        ttk.Button(self.mariadb_frame, text="Test Connection", command=self.test_mariadb_connection).grid(row=5, column=1, sticky='e', padx=5, pady=5)
    
    def create_tts_tab(self, notebook):
        """Create TTS settings tab"""
        tts_frame = ttk.Frame(notebook)
        notebook.add(tts_frame, text="Text-to-Speech")
        
        # TTS enabled checkbox
        self.tts_enabled_var = tk.BooleanVar()
        ttk.Checkbutton(tts_frame, text="Enable Text-to-Speech", variable=self.tts_enabled_var).grid(row=0, column=0, columnspan=2, sticky='w', padx=10, pady=10)
        
        # TTS rate
        ttk.Label(tts_frame, text="Speech Rate (words/min):").grid(row=1, column=0, sticky='w', padx=10, pady=5)
        self.tts_rate_var = tk.StringVar()
        rate_frame = ttk.Frame(tts_frame)
        rate_frame.grid(row=1, column=1, sticky='w', padx=10, pady=5)
        ttk.Entry(rate_frame, textvariable=self.tts_rate_var, width=10).pack(side='left')
        ttk.Label(rate_frame, text="(50-300)").pack(side='left', padx=(5, 0))
        
        # TTS volume
        ttk.Label(tts_frame, text="Volume:").grid(row=2, column=0, sticky='w', padx=10, pady=5)
        self.tts_volume_var = tk.DoubleVar()
        volume_frame = ttk.Frame(tts_frame)
        volume_frame.grid(row=2, column=1, sticky='w', padx=10, pady=5)
        ttk.Scale(volume_frame, from_=0.0, to=1.0, variable=self.tts_volume_var, orient='horizontal', length=200).pack(side='left')
        self.volume_label = ttk.Label(volume_frame, text="0.9")
        self.volume_label.pack(side='left', padx=(10, 0))
        
        # Update volume label when scale changes
        self.tts_volume_var.trace('w', self.update_volume_label)
        
        # Test TTS button
        ttk.Button(tts_frame, text="Test TTS", command=self.test_tts).grid(row=3, column=1, sticky='w', padx=10, pady=10)
    
    def create_general_tab(self, notebook):
        """Create general settings tab"""
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        
        # Popup duration
        ttk.Label(general_frame, text="Popup Duration (seconds):").grid(row=0, column=0, sticky='w', padx=10, pady=10)
        self.popup_duration_var = tk.StringVar()
        duration_frame = ttk.Frame(general_frame)
        duration_frame.grid(row=0, column=1, sticky='w', padx=10, pady=10)
        ttk.Entry(duration_frame, textvariable=self.popup_duration_var, width=10).pack(side='left')
        ttk.Label(duration_frame, text="(10-300)").pack(side='left', padx=(5, 0))
        
        # Check interval
        ttk.Label(general_frame, text="Check Interval (seconds):").grid(row=1, column=0, sticky='w', padx=10, pady=10)
        self.check_interval_var = tk.StringVar()
        interval_frame = ttk.Frame(general_frame)
        interval_frame.grid(row=1, column=1, sticky='w', padx=10, pady=10)
        ttk.Entry(interval_frame, textvariable=self.check_interval_var, width=10).pack(side='left')
        ttk.Label(interval_frame, text="(1-60)").pack(side='left', padx=(5, 0))

    def on_db_type_change(self):
        """Handle database type change"""
        db_type = self.db_type_var.get()

        # Enable/disable MariaDB settings based on selection
        if db_type == "mariadb":
            for child in self.mariadb_frame.winfo_children():
                child.configure(state='normal')
        else:
            for child in self.mariadb_frame.winfo_children():
                if isinstance(child, (ttk.Entry, ttk.Button)):
                    child.configure(state='disabled')

    def update_volume_label(self, *args):
        """Update volume label when scale changes"""
        volume = self.tts_volume_var.get()
        self.volume_label.config(text=f"{volume:.1f}")

    def test_mariadb_connection(self):
        """Test MariaDB connection"""
        try:
            import mysql.connector

            connection = mysql.connector.connect(
                host=self.mariadb_host_var.get(),
                port=int(self.mariadb_port_var.get()),
                user=self.mariadb_user_var.get(),
                password=self.mariadb_password_var.get(),
                database=self.mariadb_database_var.get()
            )
            connection.close()
            messagebox.showinfo("Success", "Connection successful!")

        except ImportError:
            messagebox.showerror("Module Missing", "mysql-connector-python is not installed.\nInstall with: pip install mysql-connector-python")
        except Exception as e:
            messagebox.showerror("Connection Failed", f"Failed to connect to MariaDB:\n{e}")

    def test_tts(self):
        """Test TTS functionality"""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty('rate', int(self.tts_rate_var.get()))
            engine.setProperty('volume', self.tts_volume_var.get())
            engine.say("This is a test of the text to speech system.")
            engine.runAndWait()
        except Exception as e:
            messagebox.showerror("TTS Test Failed", f"Failed to test TTS:\n{e}")

    def load_settings(self):
        """Load current settings into the form"""
        # Database settings
        self.db_type_var.set(config.get('database_type', 'sqlite'))
        self.mariadb_host_var.set(config.get('mariadb_host', 'localhost'))
        self.mariadb_port_var.set(str(config.get('mariadb_port', 3306)))
        self.mariadb_user_var.set(config.get('mariadb_user', 'root'))
        self.mariadb_password_var.set(config.get('mariadb_password', ''))
        self.mariadb_database_var.set(config.get('mariadb_database', 'xreminder'))

        # TTS settings
        self.tts_enabled_var.set(config.get('tts_enabled', True))
        self.tts_rate_var.set(str(config.get('tts_rate', 150)))
        self.tts_volume_var.set(config.get('tts_volume', 0.9))

        # General settings
        self.popup_duration_var.set(str(config.get('popup_duration', 30)))
        self.check_interval_var.set(str(config.get('check_interval', 5)))

        # Update UI state
        self.on_db_type_change()
        self.update_volume_label()

    def save_settings(self):
        """Save settings to configuration"""
        try:
            # Validate inputs
            if not self.validate_inputs():
                return

            # Save database settings
            config.set('database_type', self.db_type_var.get())
            config.set('mariadb_host', self.mariadb_host_var.get())
            config.set('mariadb_port', int(self.mariadb_port_var.get()))
            config.set('mariadb_user', self.mariadb_user_var.get())
            config.set('mariadb_password', self.mariadb_password_var.get())
            config.set('mariadb_database', self.mariadb_database_var.get())

            # Save TTS settings
            config.set('tts_enabled', self.tts_enabled_var.get())
            config.set('tts_rate', int(self.tts_rate_var.get()))
            config.set('tts_volume', self.tts_volume_var.get())

            # Save general settings
            config.set('popup_duration', int(self.popup_duration_var.get()))
            config.set('check_interval', int(self.check_interval_var.get()))

            messagebox.showinfo("Success", "Settings saved successfully!\nRestart the application for some changes to take effect.")
            self.window.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings:\n{e}")

    def validate_inputs(self):
        """Validate user inputs"""
        try:
            # Validate port
            port = int(self.mariadb_port_var.get())
            if not (1 <= port <= 65535):
                raise ValueError("Port must be between 1 and 65535")

            # Validate TTS rate
            rate = int(self.tts_rate_var.get())
            if not (50 <= rate <= 300):
                raise ValueError("TTS rate must be between 50 and 300")

            # Validate popup duration
            duration = int(self.popup_duration_var.get())
            if not (10 <= duration <= 300):
                raise ValueError("Popup duration must be between 10 and 300 seconds")

            # Validate check interval
            interval = int(self.check_interval_var.get())
            if not (1 <= interval <= 60):
                raise ValueError("Check interval must be between 1 and 60 seconds")

            return True

        except ValueError as e:
            messagebox.showerror("Validation Error", str(e))
            return False

    def reset_defaults(self):
        """Reset all settings to defaults"""
        if messagebox.askyesno("Confirm Reset", "Are you sure you want to reset all settings to defaults?"):
            # Reset to default values
            self.db_type_var.set('sqlite')
            self.mariadb_host_var.set('localhost')
            self.mariadb_port_var.set('3306')
            self.mariadb_user_var.set('root')
            self.mariadb_password_var.set('')
            self.mariadb_database_var.set('xreminder')

            self.tts_enabled_var.set(True)
            self.tts_rate_var.set('150')
            self.tts_volume_var.set(0.9)

            self.popup_duration_var.set('30')
            self.check_interval_var.set('5')

            self.on_db_type_change()
            self.update_volume_label()

    def cancel(self):
        """Cancel and close the settings window"""
        self.window.destroy()
