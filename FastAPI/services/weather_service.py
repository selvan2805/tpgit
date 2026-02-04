"""
Weather API Service
Integrates weather data for farming decisions and optimizes spray/irrigation timing.
"""

import os
import httpx
from typing import Optional, List
from datetime import datetime, timedelta
from models import WeatherData, WeatherAnalysisResult, WeatherCondition


class WeatherService:
    """Service for fetching and analyzing weather data"""
    
    # OpenWeatherMap API (free tier)
    # Users can get API key from https://openweathermap.org/api
    API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    BASE_URL = "https://api.openweathermap.org/data/2.5"
    
    # Weather condition mapping
    WEATHER_CONDITIONS = {
        "Clear": WeatherCondition.SUNNY,
        "Clouds": WeatherCondition.PARTLY_CLOUDY,
        "Rain": WeatherCondition.RAINY,
        "Drizzle": WeatherCondition.RAINY,
        "Thunderstorm": WeatherCondition.STORMY,
        "Mist": WeatherCondition.FOGGY,
        "Fog": WeatherCondition.FOGGY,
        "Haze": WeatherCondition.FOGGY,
        "Squall": WeatherCondition.WINDY,
        "Tornado": WeatherCondition.STORMY
    }
    
    # Optimal farming conditions
    OPTIMAL_TEMP_RANGE = (18, 32)  # Celsius
    OPTIMAL_HUMIDITY_RANGE = (40, 80)  # Percent
    MAX_WIND_FOR_SPRAYING = 15  # km/h
    MIN_TEMP_FOR_SPRAYING = 10  # Celsius
    RAIN_THRESHOLD = 2.0  # mm
    
    def __init__(self, api_key: str = None):
        if api_key:
            self.API_KEY = api_key
    
    def get_weather_condition(self, condition_code: str) -> WeatherCondition:
        """Map weather condition string to enum"""
        return self.WEATHER_CONDITIONS.get(condition_code, WeatherCondition.SUNNY)
    
    async def fetch_current_weather(self, lat: float, lon: float) -> Optional[WeatherData]:
        """Fetch current weather from OpenWeatherMap API"""
        if not self.API_KEY:
            # Return mock data if no API key
            return self._get_mock_weather_data(lat, lon)
        
        url = f"{self.BASE_URL}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.API_KEY,
            "units": "metric"
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, params=params, timeout=10.0)
                response.raise_for_status()
                data = response.json()
                
                return WeatherData(
                    location=f"{lat},{lon}",
                    temperature_celsius=data["main"]["temp"],
                    humidity_percent=data["main"]["humidity"],
                    rainfall_mm=data.get("rain", {}).get("1h", 0),
                    wind_speed_kmh=data["wind"]["speed"] * 3.6,  # Convert m/s to km/h
                    condition=self.get_weather_condition(data["weather"][0]["main"]),
                    forecast_date=datetime.now()
                )
            except Exception as e:
                print(f"Weather API error: {e}")
                return self._get_mock_weather_data(lat, lon)
    
    def _get_mock_weather_data(self, lat: float, lon: float) -> WeatherData:
        """Return mock weather data for testing"""
        return WeatherData(
            location=f"{lat},{lon}",
            temperature_celsius=28.5,
            humidity_percent=65,
            rainfall_mm=0,
            wind_speed_kmh=12,
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
    
    def analyze_spraying_conditions(self, weather: WeatherData) -> bool:
        """Check if conditions are suitable for pesticide/fertilizer spraying"""
        suitable = True
        reasons = []
        
        if weather.temperature_celsius < self.MIN_TEMP_FOR_SPRAYING:
            suitable = False
            reasons.append(f"Temperature too low ({weather.temperature_celsius}°C < {self.MIN_TEMP_FOR_SPRAYING}°C)")
        
        if weather.temperature_celsius > 35:
            suitable = False
            reasons.append(f"Temperature too high ({weather.temperature_celsius}°C > 35°C)")
        
        if weather.wind_speed_kmh > self.MAX_WIND_FOR_SPRAYING:
            suitable = False
            reasons.append(f"Wind speed too high ({weather.wind_speed_kmh} km/h > {self.MAX_WIND_FOR_SPRAYING} km/h)")
        
        if weather.rainfall_mm > self.RAIN_THRESHOLD:
            suitable = False
            reasons.append(f"Recent rainfall ({weather.rainfall_mm}mm)")
        
        return suitable, reasons
    
    def analyze_irrigation_needs(self, weather: WeatherData, soil_moisture: str = "medium") -> bool:
        """Determine if irrigation is needed based on weather"""
        # High humidity and recent rain reduce irrigation needs
        if weather.rainfall_mm > 10:
            return False
        
        if weather.humidity_percent > 80 and weather.temperature_celsius < 25:
            return False
        
        if soil_moisture == "wet":
            return False
        
        return True
    
    def assess_disease_risk(self, weather: WeatherData) -> str:
        """Assess disease risk based on weather conditions"""
        risk_factors = 0
        
        # High humidity increases disease risk
        if weather.humidity_percent > 85:
            risk_factors += 2
        elif weather.humidity_percent > 70:
            risk_factors += 1
        
        # Moderate temperatures favor disease development
        if 20 <= weather.temperature_celsius <= 28:
            risk_factors += 1
        
        # Rain increases disease risk
        if weather.rainfall_mm > 5:
            risk_factors += 2
        elif weather.rainfall_mm > 0:
            risk_factors += 1
        
        # Low wind can increase disease (poor air circulation)
        if weather.wind_speed_kmh < 5:
            risk_factors += 1
        
        if risk_factors >= 4:
            return "HIGH"
        elif risk_factors >= 2:
            return "MODERATE"
        else:
            return "LOW"
    
    def assess_pest_risk(self, weather: WeatherData) -> str:
        """Assess pest activity risk based on weather"""
        risk_factors = 0
        
        # Warm temperatures favor pest activity
        if weather.temperature_celsius > 25:
            risk_factors += 2
        elif weather.temperature_celsius > 20:
            risk_factors += 1
        
        # Dry conditions favor some pests
        if weather.humidity_percent < 50:
            risk_factors += 1
        
        # Wind affects pest movement
        if weather.wind_speed_kmh > 20:
            risk_factors -= 1  # High wind disperses pests
        
        if risk_factors >= 3:
            return "HIGH"
        elif risk_factors >= 1:
            return "MODERATE"
        else:
            return "LOW"
    
    def check_optimal_fertilizer_window(self, weather: WeatherData) -> bool:
        """Check if current conditions are optimal for fertilizer application"""
        # Avoid application before rain (nutrient leaching)
        if weather.rainfall_mm > 0:
            return False
        
        # Temperature should be moderate
        if not (self.OPTIMAL_TEMP_RANGE[0] <= weather.temperature_celsius <= self.OPTIMAL_TEMP_RANGE[1]):
            return False
        
        return True
    
    def generate_weather_recommendations(self, 
                                          weather: WeatherData,
                                          spraying_suitable: bool,
                                          reasons: List[str],
                                          irrigation_needed: bool,
                                          disease_risk: str,
                                          pest_risk: str,
                                          fertilizer_window: bool) -> List[str]:
        """Generate recommendations based on weather analysis"""
        recommendations = []
        
        # Spraying recommendations
        if spraying_suitable:
            recommendations.append("✓ Current conditions are suitable for spraying")
        else:
            recommendations.append("✗ Spraying NOT recommended:")
            for reason in reasons:
                recommendations.append(f"  - {reason}")
            recommendations.append("  Best time: Early morning (6-9 AM) or late afternoon (4-6 PM)")
        
        # Irrigation recommendations
        if irrigation_needed:
            recommendations.append("✓ Irrigation recommended")
        else:
            recommendations.append("✓ Irrigation not needed currently")
        
        # Disease recommendations
        if disease_risk == "HIGH":
            recommendations.append("⚠ HIGH disease risk: Consider preventive fungicide")
            recommendations.append("  Improve air circulation between plants")
            recommendations.append("  Avoid overhead irrigation")
        elif disease_risk == "MODERATE":
            recommendations.append("⚠ MODERATE disease risk: Monitor crops closely")
        else:
            recommendations.append("✓ Low disease risk conditions")
        
        # Pest recommendations
        if pest_risk == "HIGH":
            recommendations.append("⚠ HIGH pest activity risk: Monitor for pest outbreaks")
            recommendations.append("  Use pheromone traps for early detection")
        elif pest_risk == "MODERATE":
            recommendations.append("⚠ MODERATE pest risk: Regular monitoring recommended")
        else:
            recommendations.append("✓ Low pest activity risk")
        
        # Fertilizer recommendations
        if fertilizer_window:
            recommendations.append("✓ Good conditions for fertilizer application")
        else:
            recommendations.append("✗ Avoid fertilizer application today")
            if weather.rainfall_mm > 0:
                recommendations.append("  Recent rain may cause nutrient leaching")
            else:
                recommendations.append("  Temperature not optimal for nutrient uptake")
        
        return recommendations
    
    async def analyze(self, lat: float, lon: float) -> WeatherAnalysisResult:
        """Perform complete weather analysis"""
        weather = await self.fetch_current_weather(lat, lon)
        
        if not weather:
            raise ValueError("Unable to fetch weather data")
        
        # Analyze conditions
        spraying_suitable, spraying_reasons = self.analyze_spraying_conditions(weather)
        irrigation_needed = self.analyze_irrigation_needs(weather)
        disease_risk = self.assess_disease_risk(weather)
        pest_risk = self.assess_pest_risk(weather)
        fertilizer_window = self.check_optimal_fertilizer_window(weather)
        
        # Generate recommendations
        recommendations = self.generate_weather_recommendations(
            weather, spraying_suitable, spraying_reasons,
            irrigation_needed, disease_risk, pest_risk, fertilizer_window
        )
        
        return WeatherAnalysisResult(
            current_weather=weather,
            spraying_suitable=spraying_suitable,
            irrigation_needed=irrigation_needed,
            disease_risk=disease_risk,
            pest_activity_risk=pest_risk,
            optimal_fertilizer_window=fertilizer_window,
            recommendations=recommendations
        )


# Singleton instance
weather_service = WeatherService()
