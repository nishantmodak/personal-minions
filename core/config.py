"""
Configuration management for the personal minions system.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


class ConfigManager:
    """Manages configuration for the minions system."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Load environment variables
        load_dotenv()
        
        # Main config file
        self.config_file = self.config_dir / "minions.json"
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            # Create default config
            default_config = {
                "system": {
                    "log_level": "INFO",
                    "data_dir": "data",
                    "max_concurrent_agents": 5
                },
                "agents": {},
                "schedules": {}
            }
            self.save_config(default_config)
            return default_config
    
    def save_config(self, config: Optional[Dict[str, Any]] = None):
        """Save configuration to file."""
        config_to_save = config or self.config
        with open(self.config_file, 'w') as f:
            json.dump(config_to_save, f, indent=2)
        self.config = config_to_save
    
    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """Get configuration for a specific agent."""
        return self.config.get("agents", {}).get(agent_name, {})
    
    def set_agent_config(self, agent_name: str, config: Dict[str, Any]):
        """Set configuration for a specific agent."""
        if "agents" not in self.config:
            self.config["agents"] = {}
        self.config["agents"][agent_name] = config
        self.save_config()
    
    def get_env_var(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get environment variable."""
        return os.getenv(key, default)
    
    def get_system_config(self) -> Dict[str, Any]:
        """Get system-wide configuration."""
        return self.config.get("system", {})
    
    def get_data_dir(self) -> Path:
        """Get the data directory path."""
        data_dir = Path(self.get_system_config().get("data_dir", "data"))
        data_dir.mkdir(exist_ok=True)
        return data_dir


# Global config manager instance
config_manager = ConfigManager()