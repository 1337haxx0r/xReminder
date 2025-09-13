"""
Configuration settings for xReminder application
"""
import os
import json
from pathlib import Path

class Config:
    """Application configuration management"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".xreminder"
        self.config_file = self.config_dir / "config.json"
        self.db_file = self.config_dir / "reminders.db"
        
        # Ensure config directory exists
        self.config_dir.mkdir(exist_ok=True)
        
        # Default configuration
        self.defaults = {
            "database_type": "sqlite",  # "sqlite" or "mariadb"
            "mariadb_host": "localhost",
            "mariadb_port": 3306,
            "mariadb_user": "root",
            "mariadb_password": "",
            "mariadb_database": "xreminder",
            "tts_enabled": True,
            "tts_rate": 150,
            "tts_volume": 0.9,
            "popup_duration": 30,  # seconds
            "check_interval": 5,   # seconds
        }
        
        self.settings = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create with defaults"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults to ensure all keys exist
                merged = self.defaults.copy()
                merged.update(config)
                return merged
            except (json.JSONDecodeError, IOError):
                pass
        
        # Return defaults and save them
        self.save_config(self.defaults)
        return self.defaults.copy()
    
    def save_config(self, config=None):
        """Save configuration to file"""
        if config is None:
            config = self.settings
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except IOError:
            pass
    
    def get(self, key, default=None):
        """Get configuration value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set configuration value and save"""
        self.settings[key] = value
        self.save_config()

# Global configuration instance
config = Config()
