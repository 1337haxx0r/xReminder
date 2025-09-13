#!/usr/bin/env python3
"""
Basic tests for xReminder application
"""
import unittest
import tempfile
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SQLiteDatabase, Reminder
from reminder_engine import ReminderEngine
from config import Config

class TestDatabase(unittest.TestCase):
    """Test database functionality"""
    
    def setUp(self):
        """Set up test database"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"
        
        # Create test database
        self.db = SQLiteDatabase()
        self.db.db_path = self.db_path
        self.db.connect()
    
    def tearDown(self):
        """Clean up test database"""
        self.db.disconnect()
        if self.db_path.exists():
            self.db_path.unlink()
        os.rmdir(self.temp_dir)
    
    def test_add_reminder(self):
        """Test adding a reminder"""
        reminder = Reminder(
            text="Test reminder",
            reminder_datetime=datetime.now() + timedelta(hours=1),
            frequency="once"
        )
        
        reminder_id = self.db.add_reminder(reminder)
        self.assertIsNotNone(reminder_id)
        self.assertIsInstance(reminder_id, int)
    
    def test_get_reminders(self):
        """Test retrieving reminders"""
        # Add test reminder
        reminder = Reminder(
            text="Test reminder",
            reminder_datetime=datetime.now() + timedelta(hours=1),
            frequency="once"
        )
        self.db.add_reminder(reminder)
        
        # Retrieve reminders
        reminders = self.db.get_reminders()
        self.assertEqual(len(reminders), 1)
        self.assertEqual(reminders[0].text, "Test reminder")
    
    def test_upcoming_reminders(self):
        """Test getting upcoming reminders"""
        # Add reminder for tomorrow
        future_reminder = Reminder(
            text="Future reminder",
            reminder_datetime=datetime.now() + timedelta(hours=12),
            frequency="once"
        )
        self.db.add_reminder(future_reminder)
        
        # Add reminder for next week
        far_future_reminder = Reminder(
            text="Far future reminder",
            reminder_datetime=datetime.now() + timedelta(days=7),
            frequency="once"
        )
        self.db.add_reminder(far_future_reminder)
        
        # Get upcoming reminders for next 24 hours
        upcoming = self.db.get_upcoming_reminders(24)
        self.assertEqual(len(upcoming), 1)
        self.assertEqual(upcoming[0].text, "Future reminder")
    
    def test_due_reminders(self):
        """Test getting due reminders"""
        # Add past reminder
        past_reminder = Reminder(
            text="Past reminder",
            reminder_datetime=datetime.now() - timedelta(minutes=5),
            frequency="once"
        )
        self.db.add_reminder(past_reminder)
        
        # Add future reminder
        future_reminder = Reminder(
            text="Future reminder",
            reminder_datetime=datetime.now() + timedelta(hours=1),
            frequency="once"
        )
        self.db.add_reminder(future_reminder)
        
        # Get due reminders
        due = self.db.get_due_reminders()
        self.assertEqual(len(due), 1)
        self.assertEqual(due[0].text, "Past reminder")
    
    def test_update_reminder(self):
        """Test updating a reminder"""
        # Add reminder
        reminder = Reminder(
            text="Original text",
            reminder_datetime=datetime.now() + timedelta(hours=1),
            frequency="once"
        )
        reminder_id = self.db.add_reminder(reminder)
        
        # Update reminder
        reminder.id = reminder_id
        reminder.text = "Updated text"
        self.db.update_reminder(reminder)
        
        # Verify update
        reminders = self.db.get_reminders()
        self.assertEqual(len(reminders), 1)
        self.assertEqual(reminders[0].text, "Updated text")
    
    def test_delete_reminder(self):
        """Test deleting a reminder"""
        # Add reminder
        reminder = Reminder(
            text="To be deleted",
            reminder_datetime=datetime.now() + timedelta(hours=1),
            frequency="once"
        )
        reminder_id = self.db.add_reminder(reminder)
        
        # Delete reminder
        self.db.delete_reminder(reminder_id)
        
        # Verify deletion
        reminders = self.db.get_reminders()
        self.assertEqual(len(reminders), 0)

class TestReminderEngine(unittest.TestCase):
    """Test reminder engine functionality"""
    
    def setUp(self):
        """Set up test reminder engine"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test.db"

        # Mock config for testing
        self.original_db_file = Config().db_file
        Config().db_file = self.db_path

        self.engine = ReminderEngine()
        self.triggered_reminders = []

        # Add callback to track triggered reminders
        self.engine.add_callback('reminder_triggered', self.on_reminder_triggered)

        # Start engine to initialize database
        self.engine.start()

        # Clear any existing reminders
        reminders = self.engine.get_reminders()
        for reminder in reminders:
            self.engine.delete_reminder(reminder.id)
    
    def tearDown(self):
        """Clean up test reminder engine"""
        self.engine.stop()
        if self.db_path.exists():
            self.db_path.unlink()
        os.rmdir(self.temp_dir)
        
        # Restore original config
        Config().db_file = self.original_db_file
    
    def on_reminder_triggered(self, reminder):
        """Callback for triggered reminders"""
        self.triggered_reminders.append(reminder)
    
    def test_add_reminder(self):
        """Test adding reminder through engine"""
        reminder_id = self.engine.add_reminder(
            "Test reminder",
            datetime.now() + timedelta(hours=1),
            "once"
        )

        self.assertIsNotNone(reminder_id)

        reminders = self.engine.get_reminders()
        self.assertEqual(len(reminders), 1)
        self.assertEqual(reminders[0].text, "Test reminder")
    
    def test_should_trigger_reminder(self):
        """Test reminder triggering logic"""
        
        # Test one-time reminder that should trigger
        past_reminder = Reminder(
            id=1,
            text="Past reminder",
            reminder_datetime=datetime.now() - timedelta(minutes=5),
            frequency="once",
            last_triggered=None
        )
        
        should_trigger = self.engine._should_trigger_reminder(past_reminder, datetime.now())
        self.assertTrue(should_trigger)
        
        # Test one-time reminder that already triggered
        past_reminder.last_triggered = datetime.now() - timedelta(minutes=1)
        should_trigger = self.engine._should_trigger_reminder(past_reminder, datetime.now())
        self.assertFalse(should_trigger)
        
        # Test future reminder
        future_reminder = Reminder(
            id=2,
            text="Future reminder",
            reminder_datetime=datetime.now() + timedelta(hours=1),
            frequency="once",
            last_triggered=None
        )
        
        should_trigger = self.engine._should_trigger_reminder(future_reminder, datetime.now())
        self.assertFalse(should_trigger)

class TestConfig(unittest.TestCase):
    """Test configuration functionality"""
    
    def setUp(self):
        """Set up test config"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = Path(self.temp_dir) / "test_config.json"
        
        self.config = Config()
        self.config.config_file = self.config_file
    
    def tearDown(self):
        """Clean up test config"""
        if self.config_file.exists():
            self.config_file.unlink()
        os.rmdir(self.temp_dir)
    
    def test_default_config(self):
        """Test default configuration values"""
        config = self.config.load_config()
        
        self.assertEqual(config['database_type'], 'sqlite')
        self.assertEqual(config['tts_enabled'], True)
        self.assertEqual(config['check_interval'], 5)
    
    def test_save_and_load_config(self):
        """Test saving and loading configuration"""
        test_config = {
            'database_type': 'mariadb',
            'tts_enabled': False,
            'check_interval': 10
        }
        
        self.config.save_config(test_config)
        loaded_config = self.config.load_config()
        
        self.assertEqual(loaded_config['database_type'], 'mariadb')
        self.assertEqual(loaded_config['tts_enabled'], False)
        self.assertEqual(loaded_config['check_interval'], 10)

def run_tests():
    """Run all tests"""
    print("Running xReminder tests...")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestDatabase))
    suite.addTests(loader.loadTestsFromTestCase(TestReminderEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
