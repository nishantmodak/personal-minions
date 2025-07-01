#!/usr/bin/env python3
"""
Personal Minions - Your AI automation army.

Main entry point for running and managing your personal minions.
"""

import asyncio
import argparse
import sys
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from core.config import config_manager
from core.scheduler import scheduler
from core.auth import credential_manager
from agents.weather_minion import create_weather_minion


async def run_agent_once(agent_name: str):
    """Run a specific agent once."""
    print(f"🤖 Running {agent_name}...")
    
    if agent_name == "weather":
        # Create and run weather minion
        weather_minion = create_weather_minion()
        scheduler.register_agent(weather_minion)
        
        result = await scheduler.run_agent_once("weather_minion")
        print(f"✅ Weather Minion Result:")
        print(f"   Status: {result.get('status')}")
        
        if result.get('status') == 'success':
            weather_data = result.get('result', {}).get('current', {})
            if weather_data:
                print(f"   Location: {weather_data.get('location')}")
                print(f"   Temperature: {weather_data.get('temperature')}°")
                print(f"   Conditions: {weather_data.get('description')}")
                print(f"   Humidity: {weather_data.get('humidity')}%")
                
                if weather_data.get('_mock_data'):
                    print("   ⚠️  Using mock data (no API key configured)")
        else:
            print(f"   Error: {result.get('error')}")
    
    else:
        print(f"❌ Unknown agent: {agent_name}")
        print("Available agents: weather")


def setup_credentials():
    """Interactive setup for API credentials."""
    print("🔐 Setting up credentials...")
    print("\nFor Weather Minion, you can get a free API key from:")
    print("https://openweathermap.org/api")
    
    api_key = input("\nEnter OpenWeatherMap API key (or press Enter to skip): ").strip()
    if api_key:
        credential_manager.store_credential("openweather", "api_key", api_key)
        print("✅ API key stored securely!")
    else:
        print("⚠️  Skipping API key setup. Weather Minion will use mock data.")


def list_agents():
    """List all available agents."""
    print("🤖 Available Minions:")
    print("   weather - Weather monitoring and forecasting")
    print("\n📋 Planned Minions:")
    print("   calendar - Calendar management and scheduling")
    print("   email - Email processing and management")
    print("   todo - Task and todo management")
    print("   finance - Financial tracking and budgeting")


def show_status():
    """Show status of all agents."""
    print("📊 Minion Status:")
    status = scheduler.get_agent_status()
    
    if not status:
        print("   No agents currently registered")
        return
    
    for agent_name, agent_status in status.items():
        print(f"   {agent_name}:")
        print(f"     Status: {agent_status.get('status')}")
        print(f"     Enabled: {agent_status.get('enabled')}")
        print(f"     Last Run: {agent_status.get('last_run', 'Never')}")
        print(f"     Run Count: {agent_status.get('run_count', 0)}")


async def start_scheduler():
    """Start the scheduler to run agents automatically."""
    print("🚀 Starting Personal Minions Scheduler...")
    
    # Register available agents
    weather_minion = create_weather_minion()
    scheduler.register_agent(weather_minion)
    
    # Schedule the weather minion
    scheduler.schedule_agent("weather_minion", "every 30 minutes")
    
    print("✅ Scheduler started! Agents will run automatically.")
    print("📅 Schedules:")
    schedules = scheduler.list_schedules()
    for agent, schedule_spec in schedules.items():
        print(f"   {agent}: {schedule_spec}")
    
    print("\nPress Ctrl+C to stop...")
    
    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\n🛑 Stopping scheduler...")
        scheduler.stop()
        print("✅ Scheduler stopped.")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Personal Minions - Your AI automation army")
    parser.add_argument("command", nargs="?", choices=["run", "setup", "list", "status", "start"], 
                       help="Command to execute")
    parser.add_argument("--agent", help="Agent name for 'run' command")
    
    args = parser.parse_args()
    
    if not args.command:
        print("🤖 Personal Minions - Your AI Automation Army")
        print("\nUsage:")
        print("  python main.py setup          # Setup credentials")
        print("  python main.py list           # List available agents")
        print("  python main.py run --agent weather  # Run weather agent once")
        print("  python main.py status         # Show agent status")
        print("  python main.py start          # Start scheduler")
        return
    
    if args.command == "setup":
        setup_credentials()
    
    elif args.command == "list":
        list_agents()
    
    elif args.command == "run":
        if not args.agent:
            print("❌ Please specify an agent with --agent")
            return
        asyncio.run(run_agent_once(args.agent))
    
    elif args.command == "status":
        show_status()
    
    elif args.command == "start":
        asyncio.run(start_scheduler())


if __name__ == "__main__":
    main()