# xReminder - Cross-Platform Reminder Application

A simple yet powerful reminder application built with Python and tkinter that supports both local file-based database storage and MariaDB database connectivity.

## Features

### Core Functionality
- ✅ Create and manage reminders with text, date/time, and frequency settings
- ✅ **Visual calendar date picker** for easy date selection
- ✅ **Persistent popup notifications** with red background that stay open until acknowledged
- ✅ **Repeating text-to-speech (TTS)** announcements every 3 seconds until dismissed
- ✅ Click-to-acknowledge reminder dismissal
- ✅ **Double-click editing** of existing reminders with full edit dialog
- ✅ **Multiple view modes**: Upcoming reminders (24h) and All reminders by frequency
- ✅ **Streamlined user experience** with minimal confirmation dialogs
- ✅ Real-time date and time display
- ✅ **Real-time reminder list** with 5-second refresh intervals

### User Interface
- **Row 1:** Real-time current date and time display
- **Row 2:** Reminder input form with:
  - Text field for reminder message
  - **Visual calendar date picker** with popup calendar widget
  - Time picker (HH:MM format)
  - Frequency dropdown (Once, Daily, Weekly)
  - Submit button and Enter key support
- **Row 3:** Scrollable list showing reminders with:
  - **Two view modes**: Upcoming (24h) and All by Frequency
  - **Toggle buttons** for easy view switching
  - Scheduled date/time
  - Reminder text
  - Frequency type
  - **Double-click to edit reminders**
  - Right-click context menu for edit/delete options

### Technical Features
- ✅ Cross-platform compatibility (Windows, macOS, Linux)
- ✅ Local SQLite database as primary storage
- ✅ Optional MariaDB integration for advanced use cases
- ✅ Real-time reminder monitoring and triggering system
- ✅ TTS integration with configurable settings
- ✅ Persistent storage of reminder data
- ✅ Background monitoring (works when minimized)
- ✅ Recurring reminder support (daily, weekly)

## Installation

### Prerequisites
- Python 3.7 or higher
- tkinter (usually included with Python)

### Required Dependencies
```bash
pip install -r requirements.txt
```

### Optional Dependencies
- `pyttsx3` - For text-to-speech functionality
- `mysql-connector-python` - For MariaDB database support

## Usage

### Running the Application
```bash
python main.py
```

### Basic Usage
1. **Adding Reminders:**
   - Enter reminder text in the text field
   - **Click the calendar button (📅) to select date visually** or use the readonly date field
   - Set the time (HH:MM format)
   - Choose frequency (Once, Daily, Weekly)
   - Click "Add Reminder" or press Enter

2. **Managing Reminders:**
   - **Two view modes available**:
     - **Upcoming (24h)**: Shows reminders scheduled for next 24 hours
     - **All by Frequency**: Shows all reminders grouped by Once/Daily/Weekly
   - **Switch views** using toggle buttons or View menu
   - List updates every 5 seconds for real-time accuracy
   - **Double-click any reminder to edit** text, date, time, or frequency
   - Right-click on reminders for edit/delete context menu

3. **Editing Reminders:**
   - Double-click any reminder in the list to open edit dialog
   - Modify text, date (with calendar picker), time, or frequency
   - Save changes, delete reminder, or cancel
   - Confirmation dialogs prevent accidental deletions

4. **Reminder Notifications:**
   - **Persistent red popup window** appears when reminder triggers
   - **Repeating text-to-speech announcements every 3 seconds** (if enabled)
   - Popup stays on top and cannot be closed except by clicking "Acknowledge"
   - Window flashes if user tries to close it via window controls
   - **No success confirmation dialogs** - visual feedback through list updates

### Configuration
Access settings through **File → Settings** menu:

#### Database Settings
- **SQLite (Local):** Default option, stores data locally
- **MariaDB (Remote):** Optional database server connectivity
  - Configure host, port, username, password, and database name
  - Test connection before saving

#### Text-to-Speech Settings
- Enable/disable TTS announcements
- Adjust speech rate (50-300 words per minute)
- Control volume (0.0-1.0)
- Test TTS functionality

#### General Settings
- Popup duration (10-300 seconds)
- Check interval (1-60 seconds)

## File Structure
```
xReminder/
├── main.py                 # Application entry point
├── gui.py                  # Main GUI implementation
├── database.py             # Database abstraction layer
├── reminder_engine.py      # Core reminder scheduling engine
├── reminder_popup.py       # Popup window and TTS integration
├── settings_window.py      # Configuration interface
├── config.py              # Configuration management
├── calendar_widget.py      # Visual calendar date picker widget
├── edit_reminder_dialog.py # Reminder editing dialog
├── test_reminder.py       # Unit tests
├── install.py             # Dependency installation script
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Database Schema

### SQLite Schema
```sql
CREATE TABLE reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    reminder_datetime TEXT NOT NULL,
    frequency TEXT DEFAULT 'once',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    is_active INTEGER DEFAULT 1,
    last_triggered TEXT
);
```

### MariaDB Schema
```sql
CREATE TABLE reminders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    text TEXT NOT NULL,
    reminder_datetime DATETIME NOT NULL,
    frequency VARCHAR(20) DEFAULT 'once',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    last_triggered DATETIME NULL
);
```

## Testing

Run the test suite:
```bash
python test_reminder.py
```

The tests cover:
- Database operations (CRUD)
- Reminder engine functionality
- Configuration management
- Reminder triggering logic

## Cross-Platform Notes

### Windows
- TTS uses SAPI (Speech API)
- Popup windows appear above all other windows
- Tested on Windows 10/11

### macOS
- TTS uses built-in speech synthesis
- Popup windows respect system focus policies
- Tested on macOS 10.15+

### Linux
- TTS requires espeak or festival
- Install with: `sudo apt-get install espeak` (Ubuntu/Debian)
- Popup behavior varies by window manager

## Troubleshooting

### Common Issues

1. **TTS Not Working:**
   - Install pyttsx3: `pip install pyttsx3`
   - On Linux, install espeak: `sudo apt-get install espeak`
   - Check TTS settings in File → Settings

2. **MariaDB Connection Failed:**
   - Verify database server is running
   - Check connection settings in File → Settings
   - Ensure database exists and user has permissions

3. **Reminders Not Triggering:**
   - Check system time is correct
   - Verify reminder engine is running (should start automatically)
   - Check check interval in settings

4. **Application Won't Start:**
   - Ensure Python 3.7+ is installed
   - Install required dependencies: `pip install -r requirements.txt`
   - Check for error messages in terminal

### Configuration Files
- Configuration stored in: `~/.xreminder/config.json`
- SQLite database stored in: `~/.xreminder/reminders.db`
- Delete these files to reset to defaults

## Development

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Run test suite: `python test_reminder.py`
5. Submit a pull request

### Architecture
- **MVC Pattern:** Separation of GUI, business logic, and data
- **Database Abstraction:** Support for multiple database backends
- **Event-Driven:** Callback system for reminder events
- **Threading:** Background monitoring without blocking GUI

## License

This project is open source and available under the MIT License.

## Version History

- **v1.2.0** - Streamlined interface and enhanced viewing options
  - **Removed success confirmation dialogs** for cleaner user experience
  - **Multiple view modes**: Upcoming (24h) and All by Frequency
  - **Toggle buttons** for easy view switching
  - **Frequency-grouped display** with visual headers
  - **Enhanced context handling** for header rows
  - Improved menu organization with View menu

- **v1.1.0** - Enhanced user experience update
  - **Visual calendar date picker** replacing text input
  - **Persistent popup notifications** that stay open until acknowledged
  - **Repeating TTS announcements** every 3 seconds
  - **Double-click reminder editing** with full edit dialog
  - **Real-time reminder list updates** (5-second refresh)
  - Improved cross-platform compatibility
  - Enhanced context menus and user interactions

- **v1.0.0** - Initial release with core functionality
  - SQLite and MariaDB support
  - TTS integration
  - Cross-platform GUI
  - Recurring reminders
  - Configuration management
