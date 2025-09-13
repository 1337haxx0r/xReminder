"""
Reminder popup window and TTS integration for xReminder application
"""
import tkinter as tk
from tkinter import ttk
import threading
import time
from datetime import datetime
from database import Reminder
from config import config

# TTS import with fallback
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("Warning: pyttsx3 not available. TTS functionality disabled.")

class TTSManager:
    """Text-to-Speech manager"""
    
    def __init__(self):
        self.engine = None
        self.enabled = config.get('tts_enabled', True) and TTS_AVAILABLE
        
        if self.enabled:
            try:
                self.engine = pyttsx3.init()
                self.configure_tts()
            except Exception as e:
                print(f"Failed to initialize TTS: {e}")
                self.enabled = False
    
    def configure_tts(self):
        """Configure TTS settings"""
        if not self.engine:
            return
        
        try:
            # Set rate (words per minute)
            rate = config.get('tts_rate', 150)
            self.engine.setProperty('rate', rate)
            
            # Set volume (0.0 to 1.0)
            volume = config.get('tts_volume', 0.9)
            self.engine.setProperty('volume', volume)
            
        except Exception as e:
            print(f"Failed to configure TTS: {e}")
    
    def speak(self, text: str):
        """Speak the given text"""
        if not self.enabled or not self.engine:
            return
        
        def speak_thread():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"TTS error: {e}")
        
        # Run TTS in separate thread to avoid blocking
        thread = threading.Thread(target=speak_thread, daemon=True)
        thread.start()

class ReminderPopup:
    """Popup window for triggered reminders"""
    
    def __init__(self, reminder: Reminder, tts_manager: TTSManager):
        self.reminder = reminder
        self.tts_manager = tts_manager
        self.popup = None
        self.tts_timer = None
        self.is_dismissed = False
        self.create_popup()
    
    def create_popup(self):
        """Create the popup window"""
        self.popup = tk.Toplevel()
        self.popup.title("Reminder Alert!")
        
        # Make popup prominent and persistent
        self.popup.configure(bg='red')
        self.popup.attributes('-topmost', True)

        # Platform-specific attributes
        try:
            # Windows-specific attribute
            self.popup.attributes('-toolwindow', True)
        except tk.TclError:
            # Not supported on this platform (macOS/Linux)
            pass

        self.popup.grab_set()  # Make modal

        # Prevent window from being closed by window manager
        self.popup.protocol("WM_DELETE_WINDOW", self.on_window_close_attempt)
        
        # Center the popup on screen
        self.center_popup()
        
        # Create content
        self.create_content()
        
        # Start initial TTS and repeating announcements
        self.speak_reminder()
        self.start_repeating_tts()

        # Focus the popup
        self.popup.focus_force()

        # Keep popup on top periodically
        self.maintain_on_top()
    
    def center_popup(self):
        """Center the popup window on screen"""
        self.popup.update_idletasks()
        
        # Get screen dimensions
        screen_width = self.popup.winfo_screenwidth()
        screen_height = self.popup.winfo_screenheight()
        
        # Set popup size
        popup_width = 500
        popup_height = 300
        
        # Calculate position
        x = (screen_width - popup_width) // 2
        y = (screen_height - popup_height) // 2
        
        self.popup.geometry(f"{popup_width}x{popup_height}+{x}+{y}")
        self.popup.minsize(400, 200)
    
    def create_content(self):
        """Create popup content"""
        # Main frame with red background
        main_frame = tk.Frame(self.popup, bg='red', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="⏰ REMINDER ALERT! ⏰",
            font=("Arial", 18, "bold"),
            fg='white',
            bg='red'
        )
        title_label.pack(pady=(0, 20))
        
        # Time display
        time_str = datetime.now().strftime("%I:%M:%S %p")
        time_label = tk.Label(
            main_frame,
            text=f"Time: {time_str}",
            font=("Arial", 12),
            fg='white',
            bg='red'
        )
        time_label.pack(pady=(0, 10))
        
        # Reminder text frame with white background for readability
        text_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=2)
        text_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        # Reminder text
        text_label = tk.Label(
            text_frame,
            text=self.reminder.text,
            font=("Arial", 14, "bold"),
            fg='black',
            bg='white',
            wraplength=400,
            justify='center'
        )
        text_label.pack(expand=True, padx=10, pady=10)
        
        # Frequency info
        if self.reminder.frequency != "once":
            freq_label = tk.Label(
                main_frame,
                text=f"Frequency: {self.reminder.frequency.title()}",
                font=("Arial", 10),
                fg='white',
                bg='red'
            )
            freq_label.pack(pady=(0, 10))
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='red')
        button_frame.pack(pady=(0, 10))
        
        # Acknowledge button
        ack_button = tk.Button(
            button_frame,
            text="Acknowledge",
            font=("Arial", 12, "bold"),
            bg='white',
            fg='red',
            command=self.acknowledge,
            padx=20,
            pady=5
        )
        ack_button.pack(side='left', padx=(0, 10))
        
        # Snooze button (for recurring reminders)
        if self.reminder.frequency != "once":
            snooze_button = tk.Button(
                button_frame,
                text="Snooze 5 min",
                font=("Arial", 12),
                bg='lightgray',
                fg='black',
                command=self.snooze,
                padx=20,
                pady=5
            )
            snooze_button.pack(side='left')
        
        # Persistent notification info
        persistent_label = tk.Label(
            main_frame,
            text="This reminder will stay open until you click Acknowledge",
            font=("Arial", 9),
            fg='white',
            bg='red'
        )
        persistent_label.pack()
        
        # Bind escape key to acknowledge
        self.popup.bind('<Escape>', lambda e: self.acknowledge())
        self.popup.bind('<Return>', lambda e: self.acknowledge())
    
    def speak_reminder(self):
        """Speak the reminder text using TTS"""
        if self.tts_manager:
            announcement = f"Reminder: {self.reminder.text}"
            self.tts_manager.speak(announcement)
    
    def start_repeating_tts(self):
        """Start repeating TTS announcements every 3 seconds"""
        if not self.is_dismissed:
            self.tts_timer = self.popup.after(3000, self.repeat_tts_announcement)

    def repeat_tts_announcement(self):
        """Repeat TTS announcement and schedule next one"""
        if not self.is_dismissed:
            self.speak_reminder()
            self.tts_timer = self.popup.after(3000, self.repeat_tts_announcement)

    def maintain_on_top(self):
        """Periodically ensure popup stays on top"""
        if not self.is_dismissed and self.popup and self.popup.winfo_exists():
            self.popup.attributes('-topmost', True)
            self.popup.lift()
            self.popup.focus_force()
            self.popup.after(1000, self.maintain_on_top)

    def on_window_close_attempt(self):
        """Handle attempts to close window via window manager"""
        # Flash the window to indicate it cannot be closed
        original_bg = self.popup.cget('bg')
        self.popup.configure(bg='darkred')
        self.popup.after(200, lambda: self.popup.configure(bg=original_bg))
    
    def acknowledge(self):
        """Acknowledge the reminder and close popup"""
        self.is_dismissed = True

        # Cancel repeating TTS timer
        if self.tts_timer:
            self.popup.after_cancel(self.tts_timer)

        if self.popup:
            self.popup.destroy()
    
    def snooze(self):
        """Snooze the reminder for 5 minutes"""
        # This would require updating the reminder time in the database
        # For now, just acknowledge
        self.acknowledge()

class PopupManager:
    """Manager for reminder popups and TTS"""
    
    def __init__(self):
        self.tts_manager = TTSManager()
        self.active_popups = []
    
    def show_reminder(self, reminder: Reminder):
        """Show popup for a triggered reminder"""
        popup = ReminderPopup(reminder, self.tts_manager)
        self.active_popups.append(popup)
        
        # Clean up closed popups
        self.cleanup_popups()
    
    def cleanup_popups(self):
        """Remove closed popups from active list"""
        self.active_popups = [popup for popup in self.active_popups if popup.popup and popup.popup.winfo_exists()]
    
    def close_all_popups(self):
        """Close all active popups"""
        for popup in self.active_popups:
            if popup.popup and popup.popup.winfo_exists():
                popup.acknowledge()
        self.active_popups.clear()

# Global popup manager instance
popup_manager = PopupManager()
