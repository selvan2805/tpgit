"""
Smart Farming Advisory System - THANGAVEL
A comprehensive system for reducing fertilizer and pesticide usage
using Soil Health Card, Leaf Colour Chart, and Weather API integration.

Author: THANGAVEL
Version: 1.0.0
"""

import os
import sys
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from models import (
    SoilHealthCard, LeafColourReading, WeatherData, CropType,
    FarmerLocation, FarmingRequest, IntegratedAdvisoryResult,
    SoilType, SoilPHLevel, NutrientLevel
)
from services.soil_service import soil_service
from services.leaf_service import leaf_service
from services.weather_service import weather_service
from services.recommendation_service import recommendation_engine


# ============ Startup/Shutdown ============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("🚀 Smart Farming Advisory System - THANGAVEL")
    print("=" * 50)
    print("System initialized successfully!")
    print("=" * 50)
    yield
    # Shutdown
    print("\n👋 Shutting down Smart Farming Advisory System...")


# ============ FastAPI App ============

app = FastAPI(
    title="Smart Farming Advisory System - THANGAVEL",
    description="""
    ## 🌱 Smart Farming Advisory System for Reducing Fertilizer and Pesticide Usage
    
    This system integrates three key components to provide optimal farming recommendations:
    
    ### 1. Soil Health Card Analysis
    - Analyzes soil nutrients (N, P, K, micronutrients)
    - Assesses pH and organic carbon levels
    - Provides soil-specific fertilizer recommendations
    
    ### 2. Leaf Colour Chart (LCC) Analysis
    - Uses LCC readings to determine nitrogen status
    - Optimizes nitrogen application based on crop stage
    - Reduces nitrogen waste and environmental impact
    
    ### 3. Weather API Integration
    - Real-time weather data for farming decisions
    - Optimal timing for spraying and irrigation
    - Disease and pest risk assessment
    
    ### Benefits
    - Reduce fertilizer usage by 15-30%
    - Reduce pesticide usage by 20-40%
    - Improve soil health
    - Increase crop yields
    - Protect environment
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ Request/Response Models ============

class SoilAnalysisRequest(BaseModel):
    """Request model for soil analysis"""
    soil_type: SoilType
    ph_level: float = Field(..., ge=0, le=14, description="Soil pH (0-14)")
    organic_carbon: float = Field(..., ge=0, le=10, description="Organic Carbon %")
    nitrogen: float = Field(..., ge=0, description="Nitrogen kg/ha")
    phosphorus: float = Field(..., ge=0, description="Phosphorus kg/ha")
    potassium: float = Field(..., ge=0, description="Potassium kg/ha")
    zinc: Optional[float] = Field(None, ge=0, description="Zinc ppm")
    iron: Optional[float] = Field(None, ge=0, description="Iron ppm")
    manganese: Optional[float] = Field(None, ge=0, description="Manganese ppm")
    copper: Optional[float] = Field(None, ge=0, description="Copper ppm")
    boron: Optional[float] = Field(None, ge=0, description="Boron ppm")
    sulphur: Optional[float] = Field(None, ge=0, description="Sulphur ppm")


class LeafAnalysisRequest(BaseModel):
    """Request model for leaf colour chart analysis"""
    crop_type: CropType
    leaf_colour_value: int = Field(..., ge=1, le=5, description="LCC value (1-5)")
    growth_stage: str = Field(..., description="Growth stage")
    days_after_sowing: int = Field(..., ge=0)
    current_n_usage: Optional[float] = Field(None, description="Current N usage kg/ha")


class WeatherRequest(BaseModel):
    """Request model for weather analysis"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: Optional[str] = None


class CompleteAdvisoryRequest(BaseModel):
    """Complete advisory request"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: Optional[str] = None
    crop_type: CropType
    farm_size_hectares: float = Field(..., gt=0)
    soil_data: SoilAnalysisRequest
    leaf_data: LeafAnalysisRequest
    current_fertilizer_usage: Optional[dict] = None
    current_pesticide_usage: Optional[dict] = None


# ============ API Endpoints ============

@app.get("/")
async def root():
    """Root endpoint - API status"""
    return {
        "status": "running",
        "system": "Smart Farming Advisory System - THANGAVEL",
        "version": "1.0.0",
        "description": "Reduce fertilizer and pesticide usage using Soil Health Card, LCC, and Weather API",
        "endpoints": {
            "health": "/health",
            "soil_analysis": "/api/v1/soil/analyze",
            "leaf_analysis": "/api/v1/leaf/analyze",
            "weather_analysis": "/api/v1/weather/analyze",
            "complete_advisory": "/api/v1/advisory/complete",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "soil_service": "active",
            "leaf_service": "active",
            "weather_service": "active",
            "recommendation_engine": "active"
        }
    }


# ============ Soil Analysis Endpoints ============

@app.post("/api/v1/soil/analyze")
async def analyze_soil(request: SoilAnalysisRequest):
    """
    Analyze Soil Health Card data
    
    Provides:
    - Nutrient status classification
    - Soil health score
    - Recommendations for fertilizer optimization
    """
    try:
        soil_card = SoilHealthCard(
            soil_type=request.soil_type,
            ph_level=request.ph_level,
            organic_carbon=request.organic_carbon,
            nitrogen=request.nitrogen,
            phosphorus=request.phosphorus,
            potassium=request.potassium,
            zinc=request.zinc,
            iron=request.iron,
            manganese=request.manganese,
            copper=request.copper,
            boron=request.boron,
            sulphur=request.sulphur
        )
        
        result = soil_service.analyze(soil_card)
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "analysis": result.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Leaf Colour Chart Endpoints ============

@app.post("/api/v1/leaf/analyze")
async def analyze_leaf(request: LeafAnalysisRequest):
    """
    Analyze Leaf Colour Chart readings
    
    Provides:
    - Nitrogen status determination
    - Chlorophyll estimation
    - Recommended nitrogen application
    - Potential nitrogen savings
    """
    try:
        leaf_reading = LeafColourReading(
            crop_type=request.crop_type,
            leaf_colour_value=request.leaf_colour_value,
            growth_stage=request.growth_stage,
            days_after_sowing=request.days_after_sowing,
            nitrogen_deficiency_level="pending_analysis"
        )
        
        result = leaf_service.analyze(leaf_reading, request.current_n_usage)
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "analysis": result.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Weather Analysis Endpoints ============

@app.post("/api/v1/weather/analyze")
async def analyze_weather(request: WeatherRequest):
    """
    Analyze weather conditions for farming decisions
    
    Provides:
    - Spraying suitability assessment
    - Irrigation recommendations
    - Disease risk assessment
    - Pest activity risk
    - Optimal fertilizer application window
    """
    try:
        result = await weather_service.analyze(request.latitude, request.longitude)
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "analysis": result.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Complete Advisory Endpoint ============

@app.post("/api/v1/advisory/complete")
async def get_complete_advisory(request: CompleteAdvisoryRequest):
    """
    Get complete farming advisory integrating all three components
    
    This endpoint combines:
    - Soil Health Card analysis
    - Leaf Colour Chart analysis
    - Weather data analysis
    
    To provide comprehensive recommendations for:
    - Optimized fertilizer usage
    - Reduced pesticide application
    - Improved soil health
    - Environmental protection
    """
    try:
        # Create farming request
        farming_request = FarmingRequest(
            farmer_location=FarmerLocation(
                latitude=request.latitude,
                longitude=request.longitude,
                location_name=request.location_name
            ),
            soil_health_card=SoilHealthCard(
                soil_type=request.soil_data.soil_type,
                ph_level=request.soil_data.ph_level,
                organic_carbon=request.soil_data.organic_carbon,
                nitrogen=request.soil_data.nitrogen,
                phosphorus=request.soil_data.phosphorus,
                potassium=request.soil_data.potassium,
                zinc=request.soil_data.zinc,
                iron=request.soil_data.iron,
                manganese=request.soil_data.manganese,
                copper=request.soil_data.copper,
                boron=request.soil_data.boron,
                sulphur=request.soil_data.sulphur
            ),
            leaf_colour_reading=LeafColourReading(
                crop_type=request.leaf_data.crop_type,
                leaf_colour_value=request.leaf_data.leaf_colour_value,
                growth_stage=request.leaf_data.growth_stage,
                days_after_sowing=request.leaf_data.days_after_sowing,
                nitrogen_deficiency_level="pending_analysis"
            ),
            crop_type=request.crop_type,
            farm_size_hectares=request.farm_size_hectares,
            current_fertilizer_usage=request.current_fertilizer_usage,
            current_pesticide_usage=request.current_pesticide_usage
        )
        
        # Generate comprehensive advisory
        result = await recommendation_engine.generate_advisory(farming_request)
        
        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "advisory": result.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Utility Endpoints ============

@app.get("/api/v1/crops")
async def get_supported_crops():
    """Get list of supported crops"""
    return {
        "crops": [crop.value for crop in CropType],
        "soil_types": [soil.value for soil in SoilType]
    }


@app.get("/api/v1/recommendations/summary")
async def get_recommendations_summary(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    crop_type: str = Query(...)
):
    """
    Get quick recommendations summary based on location and crop
    
    Useful for quick advisory without full input data.
    """
    try:
        weather = await weather_service.analyze(latitude, longitude)
        
        crop = CropType(crop_type)
        baseline = recommendation_engine.CROP_BASELINE_RECOMMENDATIONS.get(crop, {})
        
        return {
            "status": "success",
            "location": {"latitude": latitude, "longitude": longitude},
            "crop_type": crop_type,
            "weather": {
                "condition": weather.current_weather.condition.value,
                "temperature": weather.current_weather.temperature_celsius,
                "humidity": weather.current_weather.humidity_percent,
                "spraying_suitable": weather.spraying_suitable
            },
            "baseline_recommendations": baseline,
            "quick_tips": [
                "Use Leaf Colour Chart for nitrogen management",
                "Apply fertilizer based on soil test results",
                "Spray only when weather conditions are suitable",
                "Practice integrated pest management",
                "Monitor crops regularly for early problem detection"
            ]
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid crop type")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Export/Import Endpoints ============

@app.get("/api/v1/export/advisory/{advisory_id}")
async def export_advisory(advisory_id: str):
    """
    Export advisory report (placeholder for future implementation)
    
    This would typically save to PDF or Excel format.
    """
    return {
        "status": "placeholder",
        "message": "Export functionality coming soon",
        "advisory_id": advisory_id
    }


# ============ Run with uvicorn ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
