"""
Scheduling system for running minions at specified intervals.
"""

import asyncio
import schedule
import time
from datetime import datetime
from typing import Dict, List, Callable, Any
from concurrent.futures import ThreadPoolExecutor
import logging

from .agent import BaseAgent


class MinionScheduler:
    """Scheduler for managing and running minions."""
    
    def __init__(self, max_workers: int = 5):
        self.agents: Dict[str, BaseAgent] = {}
        self.schedules: Dict[str, Any] = {}
        self.running = False
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.logger = logging.getLogger("minion.scheduler")
    
    def register_agent(self, agent: BaseAgent):
        """Register an agent with the scheduler."""
        self.agents[agent.config.name] = agent
        self.logger.info(f"Registered agent: {agent.config.name}")
    
    def unregister_agent(self, agent_name: str):
        """Unregister an agent from the scheduler."""
        if agent_name in self.agents:
            del self.agents[agent_name]
            # Clear any schedules for this agent
            if agent_name in self.schedules:
                schedule.clear(agent_name)
                del self.schedules[agent_name]
            self.logger.info(f"Unregistered agent: {agent_name}")
    
    def schedule_agent(self, agent_name: str, schedule_spec: str):
        """
        Schedule an agent to run at specified intervals.
        
        Schedule spec examples:
        - "every 5 minutes"
        - "every hour"
        - "every day at 09:00"
        - "every monday at 10:30"
        """
        if agent_name not in self.agents:
            raise ValueError(f"Agent {agent_name} not registered")
        
        agent = self.agents[agent_name]
        
        # Parse schedule specification
        job = self._parse_schedule(schedule_spec, agent)
        if job:
            job.tag = agent_name
            self.schedules[agent_name] = schedule_spec
            self.logger.info(f"Scheduled {agent_name}: {schedule_spec}")
    
    def _parse_schedule(self, schedule_spec: str, agent: BaseAgent):
        """Parse schedule specification and create schedule job."""
        spec = schedule_spec.lower().strip()
        
        # Handle "every X minutes/hours/days"
        if spec.startswith("every "):
            parts = spec.split()
            
            if "minute" in spec:
                if len(parts) >= 3 and parts[1].isdigit():
                    minutes = int(parts[1])
                    return schedule.every(minutes).minutes.do(self._run_agent_sync, agent)
                else:
                    return schedule.every().minute.do(self._run_agent_sync, agent)
            
            elif "hour" in spec:
                if len(parts) >= 3 and parts[1].isdigit():
                    hours = int(parts[1])
                    return schedule.every(hours).hours.do(self._run_agent_sync, agent)
                else:
                    return schedule.every().hour.do(self._run_agent_sync, agent)
            
            elif "day" in spec:
                if "at" in spec:
                    # Extract time
                    time_part = spec.split("at")[1].strip()
                    return schedule.every().day.at(time_part).do(self._run_agent_sync, agent)
                else:
                    return schedule.every().day.do(self._run_agent_sync, agent)
            
            elif any(day in spec for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]):
                # Handle specific days
                for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]:
                    if day in spec:
                        day_schedule = getattr(schedule.every(), day)
                        if "at" in spec:
                            time_part = spec.split("at")[1].strip()
                            return day_schedule.at(time_part).do(self._run_agent_sync, agent)
                        else:
                            return day_schedule.do(self._run_agent_sync, agent)
        
        self.logger.warning(f"Could not parse schedule: {schedule_spec}")
        return None
    
    def _run_agent_sync(self, agent: BaseAgent):
        """Synchronous wrapper for running async agent."""
        try:
            # Run the async agent in the thread pool
            future = self.executor.submit(asyncio.run, agent.run())
            result = future.result(timeout=300)  # 5 minute timeout
            self.logger.info(f"Agent {agent.config.name} completed: {result.get('status')}")
        except Exception as e:
            self.logger.error(f"Error running agent {agent.config.name}: {e}")
    
    async def run_agent_once(self, agent_name: str) -> Dict[str, Any]:
        """Run a specific agent once."""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        agent = self.agents[agent_name]
        return await agent.run()
    
    def start(self):
        """Start the scheduler."""
        self.running = True
        self.logger.info("Scheduler started")
        
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def stop(self):
        """Stop the scheduler."""
        self.running = False
        self.executor.shutdown(wait=True)
        self.logger.info("Scheduler stopped")
    
    def get_agent_status(self, agent_name: str = None) -> Dict[str, Any]:
        """Get status of agents."""
        if agent_name:
            if agent_name in self.agents:
                return self.agents[agent_name].get_status()
            else:
                return {"error": f"Agent {agent_name} not found"}
        else:
            return {
                name: agent.get_status() 
                for name, agent in self.agents.items()
            }
    
    def list_schedules(self) -> Dict[str, str]:
        """List all scheduled agents."""
        return self.schedules.copy()


# Global scheduler instance
scheduler = MinionScheduler()