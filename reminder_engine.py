"""
Core reminder engine for xReminder application
Handles scheduling, monitoring, and triggering of reminders
"""
import threading
import time
from datetime import datetime, timedelta
from typing import List, Callable, Optional
from database import get_database, Reminder
from config import config

class ReminderEngine:
    """Core engine for managing and triggering reminders"""
    
    def __init__(self):
        self.db = None
        self.running = False
        self.thread = None
        self.callbacks = {
            'reminder_triggered': [],
            'reminder_added': [],
            'reminder_updated': [],
            'reminder_deleted': []
        }
        self.last_check = datetime.now()
    
    def start(self):
        """Start the reminder engine"""
        if self.running:
            return
        
        try:
            self.db = get_database()
            self.running = True
            self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.thread.start()
            print("Reminder engine started")
        except Exception as e:
            print(f"Failed to start reminder engine: {e}")
            self.running = False
    
    def stop(self):
        """Stop the reminder engine"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        if self.db:
            self.db.disconnect()
        print("Reminder engine stopped")
    
    def add_callback(self, event: str, callback: Callable):
        """Add callback for specific events"""
        if event in self.callbacks:
            self.callbacks[event].append(callback)
    
    def remove_callback(self, event: str, callback: Callable):
        """Remove callback for specific events"""
        if event in self.callbacks and callback in self.callbacks[event]:
            self.callbacks[event].remove(callback)
    
    def _trigger_callbacks(self, event: str, *args, **kwargs):
        """Trigger all callbacks for an event"""
        for callback in self.callbacks.get(event, []):
            try:
                callback(*args, **kwargs)
            except Exception as e:
                print(f"Error in callback for {event}: {e}")
    
    def _monitor_loop(self):
        """Main monitoring loop that runs in background thread"""
        check_interval = config.get('check_interval', 5)
        
        while self.running:
            try:
                current_time = datetime.now()
                
                # Check for due reminders
                due_reminders = self.db.get_due_reminders()
                
                for reminder in due_reminders:
                    # Check if this reminder should trigger
                    if self._should_trigger_reminder(reminder, current_time):
                        self._trigger_reminder(reminder)
                
                self.last_check = current_time
                time.sleep(check_interval)
                
            except Exception as e:
                print(f"Error in reminder monitoring loop: {e}")
                time.sleep(check_interval)
    
    def _should_trigger_reminder(self, reminder: Reminder, current_time: datetime) -> bool:
        """Determine if a reminder should trigger now"""
        # Check if reminder time has passed
        if reminder.reminder_datetime > current_time:
            return False
        
        # For one-time reminders, check if already triggered
        if reminder.frequency == "once":
            return reminder.last_triggered is None
        
        # For recurring reminders, check if enough time has passed since last trigger
        if reminder.last_triggered is None:
            return True
        
        time_since_last = current_time - reminder.last_triggered
        
        if reminder.frequency == "daily":
            return time_since_last >= timedelta(days=1)
        elif reminder.frequency == "weekly":
            return time_since_last >= timedelta(weeks=1)
        
        return False
    
    def _trigger_reminder(self, reminder: Reminder):
        """Trigger a reminder and handle recurring logic"""
        print(f"Triggering reminder: {reminder.text}")
        
        # Mark as triggered
        self.db.mark_triggered(reminder.id)
        
        # Handle recurring reminders
        if reminder.frequency != "once":
            self._schedule_next_occurrence(reminder)
        else:
            # Deactivate one-time reminders after triggering
            reminder.is_active = False
            self.db.update_reminder(reminder)
        
        # Trigger callbacks
        self._trigger_callbacks('reminder_triggered', reminder)
    
    def _schedule_next_occurrence(self, reminder: Reminder):
        """Schedule the next occurrence of a recurring reminder"""
        if reminder.frequency == "daily":
            next_time = reminder.reminder_datetime + timedelta(days=1)
        elif reminder.frequency == "weekly":
            next_time = reminder.reminder_datetime + timedelta(weeks=1)
        else:
            return
        
        # Update the reminder with the next occurrence time
        reminder.reminder_datetime = next_time
        self.db.update_reminder(reminder)
    
    def add_reminder(self, text: str, reminder_datetime: datetime, frequency: str = "once") -> int:
        """Add a new reminder"""
        if not self.db:
            raise RuntimeError("Database not initialized")

        reminder = Reminder(
            text=text,
            reminder_datetime=reminder_datetime,
            frequency=frequency,
            created_at=datetime.now(),
            is_active=True
        )

        reminder_id = self.db.add_reminder(reminder)
        reminder.id = reminder_id

        self._trigger_callbacks('reminder_added', reminder)
        return reminder_id
    
    def get_reminders(self, active_only: bool = True) -> List[Reminder]:
        """Get all reminders"""
        if not self.db:
            return []
        return self.db.get_reminders(active_only)
    
    def get_upcoming_reminders(self, hours: int = 24) -> List[Reminder]:
        """Get upcoming reminders for the next N hours"""
        if not self.db:
            return []
        return self.db.get_upcoming_reminders(hours)
    
    def update_reminder(self, reminder: Reminder):
        """Update an existing reminder"""
        self.db.update_reminder(reminder)
        self._trigger_callbacks('reminder_updated', reminder)
    
    def delete_reminder(self, reminder_id: int):
        """Delete a reminder"""
        self.db.delete_reminder(reminder_id)
        self._trigger_callbacks('reminder_deleted', reminder_id)
    
    def is_running(self) -> bool:
        """Check if the engine is running"""
        return self.running

# Global reminder engine instance
reminder_engine = ReminderEngine()
