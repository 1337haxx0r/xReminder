"""
Database abstraction layer for xReminder application
Supports both SQLite (local) and MariaDB (remote) databases
"""
import sqlite3
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from config import config

# Optional import for MariaDB support
try:
    import mysql.connector
    MARIADB_AVAILABLE = True
except ImportError:
    MARIADB_AVAILABLE = False
    print("Warning: mysql-connector-python not available. MariaDB support disabled.")

@dataclass
class Reminder:
    """Reminder data model"""
    id: Optional[int] = None
    text: str = ""
    reminder_datetime: datetime = None
    frequency: str = "once"  # "once", "daily", "weekly"
    created_at: datetime = None
    is_active: bool = True
    last_triggered: Optional[datetime] = None

class DatabaseInterface:
    """Abstract database interface"""
    
    def connect(self):
        """Establish database connection"""
        raise NotImplementedError
    
    def disconnect(self):
        """Close database connection"""
        raise NotImplementedError
    
    def create_tables(self):
        """Create necessary tables"""
        raise NotImplementedError
    
    def add_reminder(self, reminder: Reminder) -> int:
        """Add a new reminder and return its ID"""
        raise NotImplementedError
    
    def get_reminders(self, active_only: bool = True) -> List[Reminder]:
        """Get all reminders"""
        raise NotImplementedError
    
    def get_upcoming_reminders(self, hours: int = 24) -> List[Reminder]:
        """Get reminders scheduled for the next N hours"""
        raise NotImplementedError
    
    def get_due_reminders(self) -> List[Reminder]:
        """Get reminders that are due now"""
        raise NotImplementedError
    
    def update_reminder(self, reminder: Reminder):
        """Update an existing reminder"""
        raise NotImplementedError
    
    def delete_reminder(self, reminder_id: int):
        """Delete a reminder"""
        raise NotImplementedError
    
    def mark_triggered(self, reminder_id: int):
        """Mark a reminder as triggered"""
        raise NotImplementedError

class SQLiteDatabase(DatabaseInterface):
    """SQLite database implementation"""
    
    def __init__(self):
        self.db_path = config.db_file
        self.connection = None
    
    def connect(self):
        """Establish SQLite connection"""
        self.connection = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()
    
    def disconnect(self):
        """Close SQLite connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def create_tables(self):
        """Create SQLite tables"""
        cursor = self.connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                reminder_datetime TEXT NOT NULL,
                frequency TEXT DEFAULT 'once',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1,
                last_triggered TEXT
            )
        """)
        self.connection.commit()
    
    def add_reminder(self, reminder: Reminder) -> int:
        """Add a new reminder to SQLite"""
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO reminders (text, reminder_datetime, frequency, created_at, is_active)
            VALUES (?, ?, ?, ?, ?)
        """, (
            reminder.text,
            reminder.reminder_datetime.isoformat(),
            reminder.frequency,
            datetime.now().isoformat(),
            1 if reminder.is_active else 0
        ))
        self.connection.commit()
        return cursor.lastrowid

    def get_reminders(self, active_only: bool = True) -> List[Reminder]:
        """Get all reminders from SQLite"""
        cursor = self.connection.cursor()
        query = "SELECT * FROM reminders"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY reminder_datetime"

        cursor.execute(query)
        rows = cursor.fetchall()

        reminders = []
        for row in rows:
            reminder = Reminder(
                id=row['id'],
                text=row['text'],
                reminder_datetime=datetime.fromisoformat(row['reminder_datetime']),
                frequency=row['frequency'],
                created_at=datetime.fromisoformat(row['created_at']),
                is_active=bool(row['is_active']),
                last_triggered=datetime.fromisoformat(row['last_triggered']) if row['last_triggered'] else None
            )
            reminders.append(reminder)

        return reminders

    def get_upcoming_reminders(self, hours: int = 24) -> List[Reminder]:
        """Get reminders scheduled for the next N hours"""
        now = datetime.now()
        future = now + timedelta(hours=hours)

        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM reminders
            WHERE is_active = 1
            AND reminder_datetime BETWEEN ? AND ?
            ORDER BY reminder_datetime
        """, (now.isoformat(), future.isoformat()))

        rows = cursor.fetchall()
        reminders = []
        for row in rows:
            reminder = Reminder(
                id=row['id'],
                text=row['text'],
                reminder_datetime=datetime.fromisoformat(row['reminder_datetime']),
                frequency=row['frequency'],
                created_at=datetime.fromisoformat(row['created_at']),
                is_active=bool(row['is_active']),
                last_triggered=datetime.fromisoformat(row['last_triggered']) if row['last_triggered'] else None
            )
            reminders.append(reminder)

        return reminders

    def get_due_reminders(self) -> List[Reminder]:
        """Get reminders that are due now"""
        now = datetime.now()

        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM reminders
            WHERE is_active = 1
            AND reminder_datetime <= ?
            ORDER BY reminder_datetime
        """, (now.isoformat(),))

        rows = cursor.fetchall()
        reminders = []
        for row in rows:
            reminder = Reminder(
                id=row['id'],
                text=row['text'],
                reminder_datetime=datetime.fromisoformat(row['reminder_datetime']),
                frequency=row['frequency'],
                created_at=datetime.fromisoformat(row['created_at']),
                is_active=bool(row['is_active']),
                last_triggered=datetime.fromisoformat(row['last_triggered']) if row['last_triggered'] else None
            )
            reminders.append(reminder)

        return reminders

    def update_reminder(self, reminder: Reminder):
        """Update an existing reminder in SQLite"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE reminders
            SET text = ?, reminder_datetime = ?, frequency = ?, is_active = ?, last_triggered = ?
            WHERE id = ?
        """, (
            reminder.text,
            reminder.reminder_datetime.isoformat(),
            reminder.frequency,
            1 if reminder.is_active else 0,
            reminder.last_triggered.isoformat() if reminder.last_triggered else None,
            reminder.id
        ))
        self.connection.commit()

    def delete_reminder(self, reminder_id: int):
        """Delete a reminder from SQLite"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
        self.connection.commit()

    def mark_triggered(self, reminder_id: int):
        """Mark a reminder as triggered in SQLite"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE reminders
            SET last_triggered = ?
            WHERE id = ?
        """, (datetime.now().isoformat(), reminder_id))
        self.connection.commit()


class MariaDBDatabase(DatabaseInterface):
    """MariaDB database implementation"""

    def __init__(self):
        self.connection = None

    def connect(self):
        """Establish MariaDB connection"""
        if not MARIADB_AVAILABLE:
            raise ConnectionError("MariaDB support not available. Install mysql-connector-python.")

        try:
            self.connection = mysql.connector.connect(
                host=config.get('mariadb_host'),
                port=config.get('mariadb_port'),
                user=config.get('mariadb_user'),
                password=config.get('mariadb_password'),
                database=config.get('mariadb_database'),
                autocommit=True
            )
            self.create_tables()
        except mysql.connector.Error as e:
            raise ConnectionError(f"Failed to connect to MariaDB: {e}")

    def disconnect(self):
        """Close MariaDB connection"""
        if self.connection:
            self.connection.close()
            self.connection = None

    def create_tables(self):
        """Create MariaDB tables"""
        cursor = self.connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                text TEXT NOT NULL,
                reminder_datetime DATETIME NOT NULL,
                frequency VARCHAR(20) DEFAULT 'once',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                last_triggered DATETIME NULL
            )
        """)

    def add_reminder(self, reminder: Reminder) -> int:
        """Add a new reminder to MariaDB"""
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO reminders (text, reminder_datetime, frequency, created_at, is_active)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            reminder.text,
            reminder.reminder_datetime,
            reminder.frequency,
            datetime.now(),
            reminder.is_active
        ))
        return cursor.lastrowid

    def get_reminders(self, active_only: bool = True) -> List[Reminder]:
        """Get all reminders from MariaDB"""
        cursor = self.connection.cursor(dictionary=True)
        query = "SELECT * FROM reminders"
        if active_only:
            query += " WHERE is_active = TRUE"
        query += " ORDER BY reminder_datetime"

        cursor.execute(query)
        rows = cursor.fetchall()

        reminders = []
        for row in rows:
            reminder = Reminder(
                id=row['id'],
                text=row['text'],
                reminder_datetime=row['reminder_datetime'],
                frequency=row['frequency'],
                created_at=row['created_at'],
                is_active=row['is_active'],
                last_triggered=row['last_triggered']
            )
            reminders.append(reminder)

        return reminders

    def get_upcoming_reminders(self, hours: int = 24) -> List[Reminder]:
        """Get reminders scheduled for the next N hours"""
        now = datetime.now()
        future = now + timedelta(hours=hours)

        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM reminders
            WHERE is_active = TRUE
            AND reminder_datetime BETWEEN %s AND %s
            ORDER BY reminder_datetime
        """, (now, future))

        rows = cursor.fetchall()
        reminders = []
        for row in rows:
            reminder = Reminder(
                id=row['id'],
                text=row['text'],
                reminder_datetime=row['reminder_datetime'],
                frequency=row['frequency'],
                created_at=row['created_at'],
                is_active=row['is_active'],
                last_triggered=row['last_triggered']
            )
            reminders.append(reminder)

        return reminders

    def get_due_reminders(self) -> List[Reminder]:
        """Get reminders that are due now"""
        now = datetime.now()

        cursor = self.connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM reminders
            WHERE is_active = TRUE
            AND reminder_datetime <= %s
            ORDER BY reminder_datetime
        """, (now,))

        rows = cursor.fetchall()
        reminders = []
        for row in rows:
            reminder = Reminder(
                id=row['id'],
                text=row['text'],
                reminder_datetime=row['reminder_datetime'],
                frequency=row['frequency'],
                created_at=row['created_at'],
                is_active=row['is_active'],
                last_triggered=row['last_triggered']
            )
            reminders.append(reminder)

        return reminders

    def update_reminder(self, reminder: Reminder):
        """Update an existing reminder in MariaDB"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE reminders
            SET text = %s, reminder_datetime = %s, frequency = %s, is_active = %s, last_triggered = %s
            WHERE id = %s
        """, (
            reminder.text,
            reminder.reminder_datetime,
            reminder.frequency,
            reminder.is_active,
            reminder.last_triggered,
            reminder.id
        ))

    def delete_reminder(self, reminder_id: int):
        """Delete a reminder from MariaDB"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM reminders WHERE id = %s", (reminder_id,))

    def mark_triggered(self, reminder_id: int):
        """Mark a reminder as triggered in MariaDB"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE reminders
            SET last_triggered = %s
            WHERE id = %s
        """, (datetime.now(), reminder_id))


class DatabaseFactory:
    """Factory for creating database instances"""

    @staticmethod
    def create_database() -> DatabaseInterface:
        """Create database instance based on configuration"""
        db_type = config.get('database_type', 'sqlite')

        if db_type == 'mariadb':
            if not MARIADB_AVAILABLE:
                print("Warning: MariaDB requested but not available. Falling back to SQLite.")
                return SQLiteDatabase()
            return MariaDBDatabase()
        else:
            return SQLiteDatabase()


# Global database instance
def get_database() -> DatabaseInterface:
    """Get configured database instance"""
    db = DatabaseFactory.create_database()
    db.connect()
    return db
