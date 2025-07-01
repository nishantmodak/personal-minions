"""
Weather Minion - Your personal weather assistant.

This minion fetches current weather data and forecasts for your location.
Perfect first minion to demonstrate the framework capabilities.
"""

import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from core.agent import BaseAgent, AgentConfig
from core.auth import credential_manager
from core.utils import make_request, DataCache


class WeatherMinion(BaseAgent):
    """
    Weather monitoring and forecasting agent.
    
    Features:
    - Current weather conditions
    - Weather forecasts
    - Weather alerts and notifications
    - Location-based weather data
    """
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.cache = DataCache("data/weather_cache")
        
        # Default location (can be overridden in config)
        self.location = config.custom_settings.get("location", "San Francisco,CA")
        self.units = config.custom_settings.get("units", "metric")  # metric, imperial, kelvin
        
        # Weather API setup (using OpenWeatherMap as example)
        self.api_key = credential_manager.get_credential("openweather", "api_key")
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def get_description(self) -> str:
        return f"Weather monitoring agent for {self.location}. Provides current conditions and forecasts."
    
    async def execute(self) -> Dict[str, Any]:
        """
        Fetch current weather data and forecast.
        """
        results = {}
        
        try:
            # Get current weather
            current_weather = await self._get_current_weather()
            results["current"] = current_weather
            
            # Get forecast
            forecast = await self._get_forecast()
            results["forecast"] = forecast
            
            # Check for weather alerts
            alerts = self._check_weather_alerts(current_weather)
            if alerts:
                results["alerts"] = alerts
            
            # Cache the results
            self.cache.set(f"weather_{self.location}", results)
            
            self.logger.info(f"Weather data updated for {self.location}")
            return results
            
        except Exception as e:
            self.logger.error(f"Failed to fetch weather data: {e}")
            
            # Try to return cached data as fallback
            cached_data = self.cache.get(f"weather_{self.location}", max_age_hours=6)
            if cached_data:
                self.logger.info("Returning cached weather data")
                cached_data["_cached"] = True
                return cached_data
            
            raise e
    
    async def _get_current_weather(self) -> Dict[str, Any]:
        """Fetch current weather conditions."""
        if not self.api_key:
            # Return mock data for demo purposes
            return self._get_mock_weather_data()
        
        url = f"{self.base_url}/weather"
        params = {
            "q": self.location,
            "appid": self.api_key,
            "units": self.units
        }
        
        response = make_request(url, params=params)
        data = response.json()
        
        # Process and format the weather data
        return {
            "location": data["name"],
            "country": data["sys"]["country"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "description": data["weather"][0]["description"],
            "main": data["weather"][0]["main"],
            "wind_speed": data.get("wind", {}).get("speed", 0),
            "wind_direction": data.get("wind", {}).get("deg", 0),
            "visibility": data.get("visibility", 0),
            "timestamp": datetime.now().isoformat(),
            "sunrise": datetime.fromtimestamp(data["sys"]["sunrise"]).isoformat(),
            "sunset": datetime.fromtimestamp(data["sys"]["sunset"]).isoformat()
        }
    
    async def _get_forecast(self) -> Dict[str, Any]:
        """Fetch weather forecast."""
        if not self.api_key:
            return {"message": "API key required for forecast data"}
        
        url = f"{self.base_url}/forecast"
        params = {
            "q": self.location,
            "appid": self.api_key,
            "units": self.units,
            "cnt": 8  # 24 hours (3-hour intervals)
        }
        
        response = make_request(url, params=params)
        data = response.json()
        
        forecast_items = []
        for item in data["list"]:
            forecast_items.append({
                "datetime": datetime.fromtimestamp(item["dt"]).isoformat(),
                "temperature": item["main"]["temp"],
                "description": item["weather"][0]["description"],
                "humidity": item["main"]["humidity"],
                "wind_speed": item.get("wind", {}).get("speed", 0)
            })
        
        return {
            "location": data["city"]["name"],
            "forecast": forecast_items
        }
    
    def _check_weather_alerts(self, current_weather: Dict[str, Any]) -> Optional[list]:
        """Check for weather conditions that warrant alerts."""
        alerts = []
        
        # Temperature alerts
        temp = current_weather.get("temperature", 0)
        if self.units == "metric":
            if temp > 35:  # 35°C = 95°F
                alerts.append({
                    "type": "high_temperature",
                    "message": f"High temperature alert: {temp}°C",
                    "severity": "warning"
                })
            elif temp < -10:  # -10°C = 14°F
                alerts.append({
                    "type": "low_temperature", 
                    "message": f"Low temperature alert: {temp}°C",
                    "severity": "warning"
                })
        
        # Wind alerts
        wind_speed = current_weather.get("wind_speed", 0)
        if wind_speed > 15:  # Strong wind
            alerts.append({
                "type": "strong_wind",
                "message": f"Strong wind alert: {wind_speed} m/s",
                "severity": "info"
            })
        
        # Weather condition alerts
        main_weather = current_weather.get("main", "").lower()
        if main_weather in ["thunderstorm", "snow", "fog"]:
            alerts.append({
                "type": "weather_condition",
                "message": f"Weather alert: {current_weather.get('description')}",
                "severity": "info"
            })
        
        return alerts if alerts else None
    
    def _get_mock_weather_data(self) -> Dict[str, Any]:
        """Return mock weather data for demo purposes."""
        return {
            "location": "San Francisco",
            "country": "US",
            "temperature": 22.5,
            "feels_like": 23.1,
            "humidity": 65,
            "pressure": 1013,
            "description": "partly cloudy",
            "main": "Clouds",
            "wind_speed": 3.2,
            "wind_direction": 240,
            "visibility": 10000,
            "timestamp": datetime.now().isoformat(),
            "sunrise": "2025-07-01T06:15:00",
            "sunset": "2025-07-01T20:30:00",
            "_mock_data": True
        }
    
    def get_current_conditions(self) -> Optional[Dict[str, Any]]:
        """Get the most recent weather conditions."""
        cached_data = self.cache.get(f"weather_{self.location}", max_age_hours=1)
        return cached_data.get("current") if cached_data else None
    
    def get_forecast_summary(self) -> Optional[str]:
        """Get a brief forecast summary."""
        cached_data = self.cache.get(f"weather_{self.location}", max_age_hours=6)
        if not cached_data or "forecast" not in cached_data:
            return None
        
        forecast = cached_data["forecast"]
        if not forecast.get("forecast"):
            return None
        
        next_item = forecast["forecast"][0]
        return f"Next: {next_item['description']}, {next_item['temperature']}°"


# Convenience function to create and configure weather minion
def create_weather_minion(location: str = "San Francisco,CA", 
                         units: str = "metric") -> WeatherMinion:
    """Create a configured weather minion."""
    config = AgentConfig(
        name="weather_minion",
        enabled=True,
        schedule="every 30 minutes",
        custom_settings={
            "location": location,
            "units": units
        }
    )
    return WeatherMinion(config)