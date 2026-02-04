"""
Smart Farming Advisory System - Pydantic Models
Uses Soil Health Card, Leaf Colour Chart, and Weather API data
to provide recommendations for reducing fertilizer and pesticide usage.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


# ============ Soil Health Card Models ============

class SoilType(str, Enum):
    CLAY = "clay"
    SANDY = "sandy"
    LOAMY = "loamy"
    SILTY = "silty"
    PEATY = "peaty"
    CHALKY = "chalky"


class SoilPHLevel(str, Enum):
    STRONGLY_ACIDIC = "strongly_acidic"  # pH < 5.5
    MODERATELY_ACIDIC = "moderately_acidic"  # pH 5.5-6.5
    NEUTRAL = "neutral"  # pH 6.5-7.5
    MODERATELY_ALKALINE = "moderately_alkaline"  # pH 7.5-8.5
    STRONGLY_ALKALINE = "strongly_alkaline"  # pH > 8.5


class NutrientLevel(str, Enum):
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class SoilHealthCard(BaseModel):
    """Soil Health Card data model"""
    soil_type: SoilType
    ph_level: float = Field(..., ge=0, le=14)
    organic_carbon: float = Field(..., ge=0, le=10, description="Organic Carbon content in %")
    nitrogen: float = Field(..., ge=0, description="Nitrogen in kg/ha")
    phosphorus: float = Field(..., ge=0, description="Phosphorus in kg/ha")
    potassium: float = Field(..., ge=0, description="Potassium in kg/ha")
    zinc: Optional[float] = Field(None, ge=0, description="Zinc in ppm")
    iron: Optional[float] = Field(None, ge=0, description="Iron in ppm")
    manganese: Optional[float] = Field(None, ge=0, description="Manganese in ppm")
    copper: Optional[float] = Field(None, ge=0, description="Copper in ppm")
    boron: Optional[float] = Field(None, ge=0, description="Boron in ppm")
    sulphur: Optional[float] = Field(None, ge=0, description="Sulphur in ppm")
    electrical_conductivity: Optional[float] = Field(None, ge=0, description="EC in dS/m")


class SoilAnalysisResult(BaseModel):
    """Result of soil analysis with nutrient status"""
    ph_category: SoilPHLevel
    organic_carbon_status: NutrientLevel
    nitrogen_status: NutrientLevel
    phosphorus_status: NutrientLevel
    potassium_status: NutrientLevel
    micronutrient_status: Dict[str, NutrientLevel]
    soil_health_score: float = Field(..., ge=0, le=100)
    recommendations: List[str]


# ============ Leaf Colour Chart Models ============

class CropType(str, Enum):
    PADDY = "paddy"
    WHEAT = "wheat"
    COTTON = "cotton"
    MAIZE = "maize"
    SOYBEAN = "soybean"
    SUGARCANE = "sugarcane"
    GROUNDNUT = "groundnut"


class LeafColourReading(BaseModel):
    """Leaf Colour Chart reading data"""
    crop_type: CropType
    leaf_colour_value: int = Field(..., ge=1, le=5, description="Colour chart value (1-5)")
    growth_stage: str = Field(..., description="e.g., vegetative, flowering, fruiting")
    days_after_sowing: int = Field(..., ge=0)
    nitrogen_deficiency_level: str = Field(..., description="Estimated N deficiency")


class LeafAnalysisResult(BaseModel):
    """Result of leaf colour analysis"""
    crop_type: CropType
    colour_value: int
    nitrogen_status: NutrientLevel
    chlorophyll_estimate: float
    recommended_nitrogen_kg_ha: float
    nitrogen_savings_potential: float
    recommendations: List[str]


# ============ Weather API Models ============

class WeatherCondition(str, Enum):
    SUNNY = "sunny"
    PARTLY_CLOUDY = "partly_cloudy"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    STORMY = "stormy"
    FOGGY = "foggy"
    WINDY = "windy"


class WeatherData(BaseModel):
    """Weather data from API"""
    location: str
    temperature_celsius: float
    humidity_percent: float
    rainfall_mm: float
    wind_speed_kmh: float
    condition: WeatherCondition
    forecast_date: datetime
    uv_index: Optional[float] = None
    pressure_hpa: Optional[float] = None


class WeatherAnalysisResult(BaseModel):
    """Weather analysis for farming decisions"""
    current_weather: WeatherData
    spraying_suitable: bool
    irrigation_needed: bool
    disease_risk: str
    pest_activity_risk: str
    optimal_fertilizer_window: bool
    recommendations: List[str]


# ============ Integrated Advisory Models ============

class FarmerLocation(BaseModel):
    """Farmer's location coordinates"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: Optional[str] = None


class FarmingRequest(BaseModel):
    """Complete farming advisory request"""
    farmer_location: FarmerLocation
    soil_health_card: SoilHealthCard
    leaf_colour_reading: LeafColourReading
    crop_type: CropType
    farm_size_hectares: float = Field(..., gt=0)
    current_fertilizer_usage: Optional[Dict[str, float]] = None
    current_pesticide_usage: Optional[Dict[str, float]] = None


class FertilizerRecommendation(BaseModel):
    """Fertilizer recommendation"""
    fertilizer_type: str
    current_usage_kg_ha: float
    recommended_usage_kg_ha: float
    savings_kg_ha: float
    savings_percent: float
    reason: str


class PesticideRecommendation(BaseModel):
    """Pesticide recommendation"""
    pesticide_type: str
    current_usage_kg_ha: float
    recommended_usage_kg_ha: float
    savings_kg_ha: float
    savings_percent: float
    reason: str
    alternative_methods: List[str]


class IntegratedAdvisoryResult(BaseModel):
    """Complete advisory result combining all inputs"""
    timestamp: datetime
    farmer_location: FarmerLocation
    crop_type: CropType
    farm_size_hectares: float
    
    # Analysis results
    soil_analysis: SoilAnalysisResult
    leaf_analysis: LeafAnalysisResult
    weather_analysis: WeatherAnalysisResult
    
    # Recommendations
    fertilizer_recommendations: List[FertilizerRecommendation]
    pesticide_recommendations: List[PesticideRecommendation]
    
    # Summary
    total_fertilizer_savings_percent: float
    total_pesticide_savings_percent: float
    environmental_impact_score: float
    overall_recommendations: List[str]
    
    # Action items
    immediate_actions: List[str]
    seasonal_actions: List[str]
