#!/usr/bin/env python3
"""
Simple test script to verify the Weather Minion works without external dependencies.
"""

import asyncio
import sys
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from core.agent import AgentConfig
from agents.weather_minion import WeatherMinion


async def test_weather_minion():
    """Test the weather minion with mock data."""
    print("🧪 Testing Weather Minion...")
    
    # Create weather minion config
    config = AgentConfig(
        name="weather_test",
        enabled=True,
        custom_settings={
            "location": "San Francisco,CA",
            "units": "metric"
        }
    )
    
    # Create and run weather minion
    weather_minion = WeatherMinion(config)
    
    print(f"📍 Description: {weather_minion.get_description()}")
    
    # Run the minion
    result = await weather_minion.run()
    
    print(f"\n✅ Execution Result:")
    print(f"   Status: {result.get('status')}")
    print(f"   Timestamp: {result.get('timestamp')}")
    
    if result.get('status') == 'success':
        weather_data = result.get('result', {}).get('current', {})
        if weather_data:
            print(f"\n🌤️  Weather Data:")
            print(f"   Location: {weather_data.get('location')}")
            print(f"   Temperature: {weather_data.get('temperature')}°")
            print(f"   Conditions: {weather_data.get('description')}")
            print(f"   Humidity: {weather_data.get('humidity')}%")
            print(f"   Wind Speed: {weather_data.get('wind_speed')} m/s")
            
            if weather_data.get('_mock_data'):
                print(f"   📝 Note: Using mock data (no API key configured)")
    else:
        print(f"   ❌ Error: {result.get('error')}")
    
    print(f"\n📊 Agent Status:")
    status = weather_minion.get_status()
    for key, value in status.items():
        print(f"   {key}: {value}")


if __name__ == "__main__":
    asyncio.run(test_weather_minion())