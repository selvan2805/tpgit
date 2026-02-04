"""
Unit Tests for Smart Farming Advisory System
Tests for Soil, Leaf, Weather, and Recommendation services.
"""

import sys
import os
import pytest
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import (
    SoilHealthCard, LeafColourReading, CropType, SoilType, 
    NutrientLevel, FarmerLocation, FarmingRequest
)
from services.soil_service import SoilAnalysisService
from services.leaf_service import LeafColourChartService
from services.weather_service import WeatherService, WeatherCondition
from services.recommendation_service import RecommendationEngine


# ============ Soil Service Tests ============

class TestSoilAnalysisService:
    """Tests for Soil Health Card Analysis Service"""
    
    @pytest.fixture
    def soil_service(self):
        return SoilAnalysisService()
    
    def test_ph_categorization_acidic(self, soil_service):
        """Test pH categorization for acidic soils"""
        assert soil_service.get_ph_category(5.0) == "strongly_acidic"
        assert soil_service.get_ph_category(6.0) == "moderately_acidic"
    
    def test_ph_categorization_neutral(self, soil_service):
        """Test pH categorization for neutral soils"""
        assert soil_service.get_ph_category(7.0) == "neutral"
        assert soil_service.get_ph_category(7.2) == "neutral"
    
    def test_ph_categorization_alkaline(self, soil_service):
        """Test pH categorization for alkaline soils"""
        assert soil_service.get_ph_category(8.0) == "moderately_alkaline"
        assert soil_service.get_ph_category(9.0) == "strongly_alkaline"
    
    def test_nutrient_level_categorization(self, soil_service):
        """Test nutrient level categorization"""
        # Nitrogen
        assert soil_service.get_nutrient_level(50, "nitrogen") == "very_low"
        assert soil_service.get_nutrient_level(150, "nitrogen") == "low"
        assert soil_service.get_nutrient_level(280, "nitrogen") == "medium"
        assert soil_service.get_nutrient_level(400, "nitrogen") == "high"
        assert soil_service.get_nutrient_level(550, "nitrogen") == "very_high"
    
    def test_soil_health_score_calculation(self, soil_service):
        """Test soil health score calculation"""
        score = soil_service.calculate_soil_health_score(
            ph_category="neutral",
            oc_status="medium",
            n_status="medium",
            p_status="medium",
            k_status="medium"
        )
        # Should be moderate score
        assert 50 < score < 80
    
    def test_soil_health_score_excellent(self, soil_service):
        """Test soil health score for excellent soil"""
        score = soil_service.calculate_soil_health_score(
            ph_category="neutral",
            oc_status="high",
            n_status="high",
            p_status="high",
            k_status="high"
        )
        assert score >= 80
    
    def test_soil_health_score_poor(self, soil_service):
        """Test soil health score for poor soil"""
        score = soil_service.calculate_soil_health_score(
            ph_category="strongly_acidic",
            oc_status="very_low",
            n_status="very_low",
            p_status="very_low",
            k_status="very_low"
        )
        assert score < 40
    
    def test_analyze_healthy_soil(self, soil_service):
        """Test complete soil analysis for healthy soil"""
        soil_card = SoilHealthCard(
            soil_type=SoilType.LOAMY,
            ph_level=7.0,
            organic_carbon=0.8,
            nitrogen=300,
            phosphorus=35,
            potassium=250,
            zinc=1.2,
            iron=8.0
        )
        
        result = soil_service.analyze(soil_card)
        
        assert result.ph_category == "neutral"
        assert result.organic_carbon_status == "high"
        assert result.nitrogen_status == "medium"
        assert result.phosphorus_status == "medium"
        assert result.potassium_status == "medium"
        assert result.soil_health_score > 60
        assert len(result.recommendations) > 0
    
    def test_analyze_deficient_soil(self, soil_service):
        """Test complete soil analysis for deficient soil"""
        soil_card = SoilHealthCard(
            soil_type=SoilType.SANDY,
            ph_level=5.0,
            organic_carbon=0.2,
            nitrogen=80,
            phosphorus=10,
            potassium=80,
            zinc=0.2
        )
        
        result = soil_service.analyze(soil_card)
        
        assert result.ph_category == "strongly_acidic"
        assert result.organic_carbon_status == "very_low"
        assert result.nitrogen_status == "very_low"
        assert result.soil_health_score < 40
        assert "lime" in " ".join(result.recommendations).lower()


# ============ Leaf Service Tests ============

class TestLeafColourChartService:
    """Tests for Leaf Colour Chart Analysis Service"""
    
    @pytest.fixture
    def leaf_service(self):
        return LeafColourChartService()
    
    def test_chlorophyll_estimation(self, leaf_service):
        """Test chlorophyll estimation from LCC value"""
        assert leaf_service.estimate_chlorophyll(1) == 0.2
        assert leaf_service.estimate_chlorophyll(3) == 0.5
        assert leaf_service.estimate_chlorophyll(5) == 0.9
    
    def test_nitrogen_recommendation_deficient(self, leaf_service):
        """Test N recommendation for deficient crop"""
        recommended_n = leaf_service.calculate_nitrogen_recommendation(
            lcc_value=2.0,
            crop_type=CropType.PADDY,
            growth_stage="vegetative",
            days_after_sowing=30
        )
        assert recommended_n > 100  # Should recommend more N
    
    def test_nitrogen_recommendation_sufficient(self, leaf_service):
        """Test N recommendation for sufficient crop"""
        recommended_n = leaf_service.calculate_nitrogen_recommendation(
            lcc_value=4.5,
            crop_type=CropType.PADDY,
            growth_stage="vegetative",
            days_after_sowing=30
        )
        assert recommended_n < 100  # Should recommend less N
    
    def test_nitrogen_savings_calculation(self, leaf_service):
        """Test nitrogen savings calculation"""
        savings, percent = leaf_service.calculate_nitrogen_savings(150, 100)
        assert savings == 50
        assert percent == 33.33
    
    def test_nitrogen_savings_no_savings(self, leaf_service):
        """Test nitrogen savings when no savings possible"""
        savings, percent = leaf_service.calculate_nitrogen_savings(80, 100)
        assert savings == 0
        assert percent == 0
    
    def test_analyze_paddy_lcc(self, leaf_service):
        """Test LCC analysis for paddy crop"""
        leaf_reading = LeafColourReading(
            crop_type=CropType.PADDY,
            leaf_colour_value=2.5,
            growth_stage="tillering",
            days_after_sowing=45
        )
        
        result = leaf_service.analyze(leaf_reading, current_n_usage=150)
        
        assert result.crop_type == "paddy"
        assert result.colour_value == 2.5
        assert result.nitrogen_status in ["very_low", "low"]
        assert result.recommended_nitrogen_kg_ha > 100
        assert result.nitrogen_savings_potential > 0
    
    def test_analyze_wheat_lcc(self, leaf_service):
        """Test LCC analysis for wheat crop"""
        leaf_reading = LeafColourReading(
            crop_type=CropType.WHEAT,
            leaf_colour_value=4.0,
            growth_stage="jointing",
            days_after_sowing=60
        )
        
        result = leaf_service.analyze(leaf_reading)
        
        assert result.crop_type == "wheat"
        assert result.recommended_nitrogen_kg_ha > 0


# ============ Weather Service Tests ============

class TestWeatherService:
    """Tests for Weather Analysis Service"""
    
    @pytest.fixture
    def weather_service(self):
        return WeatherService()
    
    def test_weather_condition_mapping(self, weather_service):
        """Test weather condition mapping"""
        assert weather_service.get_weather_condition("Clear") == "sunny"
        assert weather_service.get_weather_condition("Rain") == "rainy"
        assert weather_service.get_weather_condition("Clouds") == "partly_cloudy"
    
    def test_spraying_suitable_optimal(self, weather_service):
        """Test spraying suitability for optimal conditions"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=60,
            rainfall_mm=0,
            wind_speed_kmh=10,
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        suitable, reasons = weather_service.analyze_spraying_conditions(weather)
        assert suitable == True
        assert len(reasons) == 0
    
    def test_spraying_not_suitable_high_wind(self, weather_service):
        """Test spraying not suitable due to high wind"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=60,
            rainfall_mm=0,
            wind_speed_kmh=25,  # Too high
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        suitable, reasons = weather_service.analyze_spraying_conditions(weather)
        assert suitable == False
        assert any("wind" in r.lower() for r in reasons)
    
    def test_spraying_not_suitable_rain(self, weather_service):
        """Test spraying not suitable due to rain"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=80,
            rainfall_mm=10,  # Rain
            wind_speed_kmh=5,
            condition=WeatherCondition.RAINY,
            forecast_date=datetime.now()
        )
        
        suitable, reasons = weather_service.analyze_spraying_conditions(weather)
        assert suitable == False
        assert any("rain" in r.lower() for r in reasons)
    
    def test_irrigation_needed(self, weather_service):
        """Test irrigation need assessment"""
        from models import WeatherData
        
        # Dry conditions
        weather = WeatherData(
            location="test",
            temperature_celsius=35,
            humidity_percent=30,
            rainfall_mm=0,
            wind_speed_kmh=10,
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        needed = weather_service.analyze_irrigation_needs(weather)
        assert needed == True
    
    def test_irrigation_not_needed_recent_rain(self, weather_service):
        """Test irrigation not needed after rain"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=80,
            rainfall_mm=20,  # Heavy rain
            wind_speed_kmh=10,
            condition=WeatherCondition.RAINY,
            forecast_date=datetime.now()
        )
        
        needed = weather_service.analyze_irrigation_needs(weather)
        assert needed == False
    
    def test_disease_risk_high_humidity(self, weather_service):
        """Test disease risk assessment for high humidity"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=90,  # High humidity
            rainfall_mm=5,
            wind_speed_kmh=3,
            condition=WeatherCondition.CLOUDY,
            forecast_date=datetime.now()
        )
        
        risk = weather_service.assess_disease_risk(weather)
        assert risk == "HIGH"
    
    def test_disease_risk_low(self, weather_service):
        """Test disease risk assessment for low risk"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=30,
            humidity_percent=50,  # Low humidity
            rainfall_mm=0,
            wind_speed_kmh=20,  # Good air circulation
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        risk = weather_service.assess_disease_risk(weather)
        assert risk == "LOW"
    
    def test_pest_risk_warm_dry(self, weather_service):
        """Test pest risk for warm, dry conditions"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=32,  # Warm
            humidity_percent=40,  # Dry
            rainfall_mm=0,
            wind_speed_kmh=10,
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        risk = weather_service.assess_pest_risk(weather)
        assert risk in ["HIGH", "MODERATE"]
    
    def test_optimal_fertilizer_window(self, weather_service):
        """Test optimal fertilizer application window"""
        from models import WeatherData
        
        # Optimal conditions
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=60,
            rainfall_mm=0,
            wind_speed_kmh=10,
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        is_optimal = weather_service.check_optimal_fertilizer_window(weather)
        assert is_optimal == True
    
    def test_not_optimal_fertilizer_window_rain(self, weather_service):
        """Test not optimal fertilizer window due to rain"""
        from models import WeatherData
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=70,
            rainfall_mm=5,  # Rain
            wind_speed_kmh=10,
            condition=WeatherCondition.RAINY,
            forecast_date=datetime.now()
        )
        
        is_optimal = weather_service.check_optimal_fertilizer_window(weather)
        assert is_optimal == False


# ============ Recommendation Engine Tests ============

class TestRecommendationEngine:
    """Tests for Recommendation Engine"""
    
    @pytest.fixture
    def engine(self):
        return RecommendationEngine()
    
    def test_fertilizer_recommendations_basic(self, engine):
        """Test basic fertilizer recommendations"""
        # Create mock analysis results
        from models import SoilAnalysisResult, LeafAnalysisResult, WeatherAnalysisResult
        from services.soil_service import SoilAnalysisService
        from services.leaf_service import LeafColourChartService
        from services.weather_service import WeatherService
        
        soil_service = SoilAnalysisService()
        leaf_service = LeafColourChartService()
        
        soil_card = SoilHealthCard(
            soil_type=SoilType.LOAMY,
            ph_level=7.0,
            organic_carbon=0.6,
            nitrogen=300,
            phosphorus=35,
            potassium=250
        )
        soil_analysis = soil_service.analyze(soil_card)
        
        leaf_reading = LeafColourReading(
            crop_type=CropType.PADDY,
            leaf_colour_value=3.5,
            growth_stage="tillering",
            days_after_sowing=45
        )
        leaf_analysis = leaf_service.analyze(leaf_reading)
        
        weather_analysis = WeatherAnalysisResult(
            current_weather=None,
            spraying_suitable=True,
            irrigation_needed=False,
            disease_risk="LOW",
            pest_activity_risk="LOW",
            optimal_fertilizer_window=True,
            recommendations=[]
        )
        
        recommendations = engine.calculate_fertilizer_recommendations(
            crop_type=CropType.PADDY,
            soil_analysis=soil_analysis,
            leaf_analysis=leaf_analysis,
            weather_analysis=weather_analysis
        )
        
        assert len(recommendations) > 0
        assert any(r.fertilizer_type == "Urea (Nitrogen)" for r in recommendations)
        assert any(r.fertilizer_type == "DAP (Phosphorus)" for r in recommendations)
        assert any(r.fertilizer_type == "MOP (Potassium)" for r in recommendations)
    
    def test_pesticide_recommendations_basic(self, engine):
        """Test basic pesticide recommendations"""
        from models import WeatherAnalysisResult, WeatherData, WeatherCondition
        from datetime import datetime
        
        weather = WeatherData(
            location="test",
            temperature_celsius=25,
            humidity_percent=60,
            rainfall_mm=0,
            wind_speed_kmh=10,
            condition=WeatherCondition.SUNNY,
            forecast_date=datetime.now()
        )
        
        weather_analysis = WeatherAnalysisResult(
            current_weather=weather,
            spraying_suitable=True,
            irrigation_needed=False,
            disease_risk="LOW",
            pest_activity_risk="LOW",
            optimal_fertilizer_window=True,
            recommendations=[]
        )
        
        recommendations = engine.calculate_pesticide_recommendations(
            crop_type=CropType.PADDY,
            weather_analysis=weather_analysis,
            soil_health_score=70
        )
        
        assert len(recommendations) > 0
        assert any(r.pesticide_type == "Insecticide" for r in recommendations)
        assert any(r.pesticide_type == "Fungicide" for r in recommendations)
        assert any(r.pesticide_type == "Herbicide" for r in recommendations)
    
    def test_crop_baseline_recommendations(self, engine):
        """Test crop baseline recommendations exist"""
        for crop in CropType:
            baseline = engine.CROP_BASELINE_RECOMMENDATIONS.get(crop)
            assert baseline is not None
            assert "urea" in baseline
            assert "dap" in baseline
            assert "mop" in baseline


# ============ API Endpoint Tests ============

class TestAPIEndpoints:
    """Tests for API endpoints"""
    
    @pytest.fixture
    def client(self):
        from main import app
        from httpx import AsyncClient
        return AsyncClient(app=app, base_url="http://test")
    
    @pytest.mark.asyncio
    async def test_root_endpoint(self):
        """Test root endpoint returns status"""
        from main import app
        from httpx import AsyncClient
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "running"
            assert "Smart Farming Advisory System" in data["system"]
    
    @pytest.mark.asyncio
    async def test_health_endpoint(self):
        """Test health endpoint returns status"""
        from main import app
        from httpx import AsyncClient
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "services" in data


# ============ Run Tests ============

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
