"""
Base Agent class for all personal minions.
Provides common functionality and interface for all agents.
"""

import logging
import time
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class AgentConfig:
    """Configuration for an agent."""
    name: str
    enabled: bool = True
    schedule: Optional[str] = None  # Cron-like schedule
    log_level: str = "INFO"
    max_retries: int = 3
    retry_delay: int = 60  # seconds
    custom_settings: Dict[str, Any] = field(default_factory=dict)


class AgentStatus:
    """Agent status tracking."""
    IDLE = "idle"
    RUNNING = "running"
    ERROR = "error"
    DISABLED = "disabled"


class BaseAgent(ABC):
    """
    Base class for all personal minion agents.
    
    Each agent should inherit from this class and implement the required methods.
    """
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.status = AgentStatus.IDLE
        self.last_run = None
        self.last_error = None
        self.run_count = 0
        
        # Setup logging
        self.logger = logging.getLogger(f"minion.{config.name}")
        self.logger.setLevel(getattr(logging, config.log_level.upper()))
        
        # Create handler if it doesn't exist
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f'%(asctime)s - {config.name} - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    @abstractmethod
    async def execute(self) -> Dict[str, Any]:
        """
        Main execution method for the agent.
        Must be implemented by each specific agent.
        
        Returns:
            Dict containing execution results and any relevant data
        """
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """
        Return a human-readable description of what this agent does.
        """
        pass
    
    async def run(self) -> Dict[str, Any]:
        """
        Execute the agent with error handling and status tracking.
        """
        if not self.config.enabled:
            self.status = AgentStatus.DISABLED
            return {"status": "disabled", "message": "Agent is disabled"}
        
        self.status = AgentStatus.RUNNING
        self.logger.info(f"Starting execution for {self.config.name}")
        
        try:
            result = await self.execute()
            self.status = AgentStatus.IDLE
            self.last_run = datetime.now()
            self.last_error = None
            self.run_count += 1
            
            self.logger.info(f"Successfully completed execution for {self.config.name}")
            return {
                "status": "success",
                "timestamp": self.last_run.isoformat(),
                "run_count": self.run_count,
                "result": result
            }
            
        except Exception as e:
            self.status = AgentStatus.ERROR
            self.last_error = str(e)
            self.logger.error(f"Error in {self.config.name}: {e}")
            
            return {
                "status": "error",
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "run_count": self.run_count
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status and statistics."""
        return {
            "name": self.config.name,
            "status": self.status,
            "enabled": self.config.enabled,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "last_error": self.last_error,
            "run_count": self.run_count,
            "description": self.get_description()
        }
    
    def enable(self):
        """Enable the agent."""
        self.config.enabled = True
        self.status = AgentStatus.IDLE
        self.logger.info(f"Agent {self.config.name} enabled")
    
    def disable(self):
        """Disable the agent."""
        self.config.enabled = False
        self.status = AgentStatus.DISABLED
        self.logger.info(f"Agent {self.config.name} disabled")