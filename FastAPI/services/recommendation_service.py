"""
Recommendation Engine Service
Integrates soil, leaf, and weather data to provide comprehensive farming recommendations
for reducing fertilizer and pesticide usage.
"""

from typing import Dict, List, Optional
from datetime import datetime
from models import (
    SoilHealthCard, LeafColourReading, WeatherData, CropType,
    FarmerLocation, FarmingRequest, IntegratedAdvisoryResult,
    FertilizerRecommendation, PesticideRecommendation,
    SoilAnalysisResult, LeafAnalysisResult, WeatherAnalysisResult,
    NutrientLevel
)
from services.soil_service import soil_service
from services.leaf_service import leaf_service
from services.weather_service import weather_service


class RecommendationEngine:
    """Main recommendation engine for smart farming advisory"""
    
    # Standard fertilizer and pesticide recommendations per crop (kg/ha)
    CROP_BASELINE_RECOMMENDATIONS = {
        CropType.PADDY: {
            "urea": 150,      # Nitrogen
            "dap": 60,        # Phosphorus
            "mop": 40,        # Potassium
            "zinc_sulphate": 25,
            "insecticide": 2,
            "fungicide": 3,
            "herbicide": 1
        },
        CropType.WHEAT: {
            "urea": 180,
            "dap": 60,
            "mop": 40,
            "insecticide": 1.5,
            "fungicide": 2.5,
            "herbicide": 1
        },
        CropType.MAIZE: {
            "urea": 200,
            "dap": 80,
            "mop": 50,
            "zinc_sulphate": 20,
            "insecticide": 2,
            "fungicide": 2,
            "herbicide": 1.5
        },
        CropType.COTTON: {
            "urea": 200,
            "dap": 80,
            "mop": 80,
            "insecticide": 5,
            "fungicide": 4,
            "herbicide": 2
        },
        CropType.SOYBEAN: {
            "urea": 20,
            "dap": 60,
            "mop": 40,
            "insecticide": 1,
            "fungicide": 1.5,
            "herbicide": 1
        },
        CropType.SUGARCANE: {
            "urea": 250,
            "dap": 100,
            "mop": 150,
            "zinc_sulphate": 30,
            "insecticide": 8,
            "fungicide": 5,
            "herbicide": 3
        },
        CropType.GROUNDNUT: {
            "urea": 40,
            "dap": 80,
            "mop": 40,
            "gypsum": 200,
            "insecticide": 1.5,
            "fungicide": 2,
            "herbicide": 1
        }
    }
    
    def __init__(self):
        self.soil_service = soil_service
        self.leaf_service = leaf_service
        self.weather_service = weather_service
    
    def calculate_fertilizer_recommendations(
        self,
        crop_type: CropType,
        soil_analysis: SoilAnalysisResult,
        leaf_analysis: LeafAnalysisResult,
        weather_analysis: WeatherAnalysisResult,
        current_usage: Optional[Dict[str, float]] = None
    ) -> List[FertilizerRecommendation]:
        """Calculate optimized fertilizer recommendations"""
        recommendations = []
        baseline = self.CROP_BASELINE_RECOMMENDATIONS.get(crop_type, {})
        
        # Nitrogen recommendations (based on leaf and soil analysis)
        n_factor = 1.0
        n_reason = "Baseline N recommendation"
        
        if leaf_analysis.nitrogen_status == NutrientLevel.VERY_LOW:
            n_factor = 1.3
            n_reason = "Leaf analysis shows severe N deficiency - increase recommended"
        elif leaf_analysis.nitrogen_status == NutrientLevel.LOW:
            n_factor = 1.15
            n_reason = "Leaf analysis shows moderate N deficiency"
        elif leaf_analysis.nitrogen_status == NutrientLevel.HIGH:
            n_factor = 0.7
            n_reason = "Leaf analysis shows N excess - reduce to prevent pollution"
        elif leaf_analysis.nitrogen_status == NutrientLevel.VERY_HIGH:
            n_factor = 0.5
            n_reason = "Leaf analysis shows high N excess - significant reduction needed"
        
        if soil_analysis.nitrogen_status == NutrientLevel.LOW:
            n_factor *= 1.1
            n_reason += " + Soil N is low"
        elif soil_analysis.nitrogen_status == NutrientLevel.HIGH:
            n_factor *= 0.85
            n_reason += " - Soil N is adequate"
        
        # Weather adjustment
        if not weather_analysis.optimal_fertilizer_window:
            n_factor *= 0.9
            n_reason += " (weather delay)"
        
        baseline_n = baseline.get("urea", 100)
        current_n = current_usage.get("urea", baseline_n) if current_usage else baseline_n
        recommended_n = baseline_n * n_factor
        savings_n = current_n - recommended_n
        savings_percent = (savings_n / current_n * 100) if current_n > 0 else 0
        
        recommendations.append(FertilizerRecommendation(
            fertilizer_type="Urea (Nitrogen)",
            current_usage_kg_ha=current_n,
            recommended_usage_kg_ha=round(recommended_n, 2),
            savings_kg_ha=round(max(0, savings_n), 2),
            savings_percent=round(max(0, savings_percent), 2),
            reason=n_reason
        ))
        
        # Phosphorus recommendations
        p_factor = 1.0
        p_reason = "Baseline P recommendation"
        
        if soil_analysis.phosphorus_status == NutrientLevel.VERY_LOW:
            p_factor = 1.4
            p_reason = "Soil P is very low - increase for root development"
        elif soil_analysis.phosphorus_status == NutrientLevel.LOW:
            p_factor = 1.2
            p_reason = "Soil P is low"
        elif soil_analysis.phosphorus_status == NutrientLevel.HIGH:
            p_factor = 0.6
            p_reason = "Soil P is high - reduce to prevent imbalance"
        elif soil_analysis.phosphorus_status == NutrientLevel.VERY_HIGH:
            p_factor = 0.4
            p_reason = "Soil P is very high - minimal application needed"
        
        baseline_p = baseline.get("dap", 60)
        current_p = current_usage.get("dap", baseline_p) if current_usage else baseline_p
        recommended_p = baseline_p * p_factor
        savings_p = current_p - recommended_p
        savings_percent_p = (savings_p / current_p * 100) if current_p > 0 else 0
        
        recommendations.append(FertilizerRecommendation(
            fertilizer_type="DAP (Phosphorus)",
            current_usage_kg_ha=current_p,
            recommended_usage_kg_ha=round(recommended_p, 2),
            savings_kg_ha=round(max(0, savings_p), 2),
            savings_percent=round(max(0, savings_percent_p), 2),
            reason=p_reason
        ))
        
        # Potassium recommendations
        k_factor = 1.0
        k_reason = "Baseline K recommendation"
        
        if soil_analysis.potassium_status == NutrientLevel.VERY_LOW:
            k_factor = 1.3
            k_reason = "Soil K is very low - increase for plant health"
        elif soil_analysis.potassium_status == NutrientLevel.LOW:
            k_factor = 1.1
            k_reason = "Soil K is low"
        elif soil_analysis.potassium_status == NutrientLevel.HIGH:
            k_factor = 0.7
            k_reason = "Soil K is adequate - reduce application"
        
        baseline_k = baseline.get("mop", 40)
        current_k = current_usage.get("mop", baseline_k) if current_usage else baseline_k
        recommended_k = baseline_k * k_factor
        savings_k = current_k - recommended_k
        savings_percent_k = (savings_k / current_k * 100) if current_k > 0 else 0
        
        recommendations.append(FertilizerRecommendation(
            fertilizer_type="MOP (Potassium)",
            current_usage_kg_ha=current_k,
            recommended_usage_kg_ha=round(recommended_k, 2),
            savings_kg_ha=round(max(0, savings_k), 2),
            savings_percent=round(max(0, savings_percent_k), 2),
            reason=k_reason
        ))
        
        # Micronutrients (if deficient)
        micronutrients = soil_analysis.micronutrient_status
        for nutrient, status in micronutrients.items():
            if status == NutrientLevel.VERY_LOW or status == NutrientLevel.LOW:
                micronutrient_name = nutrient.replace("_", " ").title()
                recommendations.append(FertilizerRecommendation(
                    fertilizer_type=f"{micronutrient_name} Supplement",
                    current_usage_kg_ha=0,
                    recommended_usage_kg_ha=10,  # Typical application rate
                    savings_kg_ha=0,
                    savings_percent=0,
                    reason=f"Soil {nutrient} is {status.value.replace('_', ' ')} - supplementation needed"
                ))
        
        return recommendations
    
    def calculate_pesticide_recommendations(
        self,
        crop_type: CropType,
        weather_analysis: WeatherAnalysisResult,
        soil_health_score: float,
        current_usage: Optional[Dict[str, float]] = None
    ) -> List[PesticideRecommendation]:
        """Calculate optimized pesticide recommendations"""
        recommendations = []
        baseline = self.CROP_BASELINE_RECOMMENDATIONS.get(crop_type, {})
        
        # Disease risk factor
        disease_risk = weather_analysis.disease_risk
        pest_risk = weather_analysis.pest_activity_risk
        
        # Insecticide recommendations
        baseline_insecticide = baseline.get("insecticide", 2)
        insecticide_factor = 1.0
        insecticide_reason = "Baseline insecticide recommendation"
        
        if pest_risk == "HIGH":
            insecticide_factor = 1.2
            insecticide_reason = "High pest activity risk - increased monitoring and targeted application"
        elif pest_risk == "LOW":
            insecticide_factor = 0.7
            insecticide_reason = "Low pest activity - reduce prophylactic use"
        
        # IPM recommendations for insecticide reduction
        ipm_alternatives = [
            "Use pheromone traps for monitoring",
            "Introduce beneficial insects (ladybugs, parasitic wasps)",
            "Apply neem-based botanical pesticides",
            "Practice crop rotation",
            "Use insect-resistant varieties"
        ]
        
        current_insecticide = current_usage.get("insecticide", baseline_insecticide) if current_usage else baseline_insecticide
        recommended_insecticide = baseline_insecticide * insecticide_factor
        savings_insecticide = current_insecticide - recommended_insecticide
        savings_percent_i = (savings_insecticide / current_insecticide * 100) if current_insecticide > 0 else 0
        
        recommendations.append(PesticideRecommendation(
            pesticide_type="Insecticide",
            current_usage_kg_ha=current_insecticide,
            recommended_usage_kg_ha=round(recommended_insecticide, 2),
            savings_kg_ha=round(max(0, savings_insecticide), 2),
            savings_percent=round(max(0, savings_percent_i), 2),
            reason=insecticide_reason,
            alternative_methods=ipm_alternatives[:3]
        ))
        
        # Fungicide recommendations
        baseline_fungicide = baseline.get("fungicide", 2.5)
        fungicide_factor = 1.0
        fungicide_reason = "Baseline fungicide recommendation"
        
        if disease_risk == "HIGH":
            fungicide_factor = 1.3
            fungicide_reason = "High disease risk - preventive application recommended"
        elif disease_risk == "LOW":
            fungicide_factor = 0.6
            fungicide_reason = "Low disease risk - reduce preventive spraying"
        
        # Good soil health reduces disease susceptibility
        if soil_health_score > 70:
            fungicide_factor *= 0.8
            fungicide_reason += " + Good soil health reduces disease"
        
        current_fungicide = current_usage.get("fungicide", baseline_fungicide) if current_usage else baseline_fungicide
        recommended_fungicide = baseline_fungicide * fungicide_factor
        savings_fungicide = current_fungicide - recommended_fungicide
        savings_percent_f = (savings_fungicide / current_fungicide * 100) if current_fungicide > 0 else 0
        
        fungicide_alternatives = [
            "Use resistant varieties",
            "Practice proper spacing for air circulation",
            "Apply Bordeaux mixture (copper sulfate + lime)",
            "Use biological fungicides (Trichoderma, Bacillus)",
            "Remove and destroy infected plant parts"
        ]
        
        recommendations.append(PesticideRecommendation(
            pesticide_type="Fungicide",
            current_usage_kg_ha=current_fungicide,
            recommended_usage_kg_ha=round(recommended_fungicide, 2),
            savings_kg_ha=round(max(0, savings_fungicide), 2),
            savings_percent=round(max(0, savings_percent_f), 2),
            reason=fungicide_reason,
            alternative_methods=fungicide_alternatives[:3]
        ))
        
        # Herbicide recommendations
        baseline_herbicide = baseline.get("herbicide", 1)
        herbicide_factor = 1.0
        herbicide_reason = "Baseline herbicide recommendation"
        
        # Mechanical weeding is preferred when possible
        herbicide_alternatives = [
            "Practice mechanical weeding",
            "Use mulching to suppress weeds",
            "Practice proper crop spacing",
            "Use cover crops to outcompete weeds",
            "Apply manual weeding"
        ]
        
        current_herbicide = current_usage.get("herbicide", baseline_herbicide) if current_usage else baseline_herbicide
        recommended_herbicide = baseline_herbicide * herbicide_factor
        savings_herbicide = current_herbicide - recommended_herbicide
        savings_percent_h = (savings_herbicide / current_herbicide * 100) if current_herbicide > 0 else 0
        
        recommendations.append(PesticideRecommendation(
            pesticide_type="Herbicide",
            current_usage_kg_ha=current_herbicide,
            recommended_usage_kg_ha=round(recommended_herbicide, 2),
            savings_kg_ha=round(max(0, savings_herbicide), 2),
            savings_percent=round(max(0, savings_percent_h), 2),
            reason=herbicide_reason,
            alternative_methods=herbicide_alternatives[:3]
        ))
        
        return recommendations
    
    def generate_overall_recommendations(
        self,
        soil_analysis: SoilAnalysisResult,
        leaf_analysis: LeafAnalysisResult,
        weather_analysis: WeatherAnalysisResult,
        fertilizer_recommendations: List[FertilizerRecommendation],
        pesticide_recommendations: List[PesticideRecommendation]
    ) -> List[str]:
        """Generate comprehensive overall recommendations"""
        recommendations = []
        
        # Overall fertilizer savings
        total_fert_savings = sum(r.savings_percent for r in fertilizer_recommendations if r.savings_percent > 0)
        avg_fert_savings = total_fert_savings / len(fertilizer_recommendations) if fertilizer_recommendations else 0
        
        if avg_fert_savings > 20:
            recommendations.append(f"🌱 Excellent: Optimize fertilizer usage to save {avg_fert_savings:.1f}% inputs")
        elif avg_fert_savings > 10:
            recommendations.append(f"🌱 Good: Reduce fertilizer usage by {avg_fert_savings:.1f}%")
        else:
            recommendations.append("🌱 Maintain efficient fertilizer usage")
        
        # Overall pesticide savings
        total_pest_savings = sum(r.savings_percent for r in pesticide_recommendations if r.savings_percent > 0)
        avg_pest_savings = total_pest_savings / len(pesticide_recommendations) if pesticide_recommendations else 0
        
        if avg_pest_savings > 25:
            recommendations.append(f"🐝 Great: Adopt IPM to reduce pesticide usage by {avg_pest_savings:.1f}%")
        elif avg_pest_savings > 15:
            recommendations.append(f"🐝 Good: Reduce pesticide usage by {avg_pest_savings:.1f}%")
        
        # Soil health focus
        if soil_analysis.soil_health_score < 50:
            recommendations.append("🏔️ Priority: Improve soil health through organic matter addition")
        elif soil_analysis.soil_health_score > 70:
            recommendations.append("🏔️ Great soil health! Maintain current practices")
        
        # Weather-based timing
        if weather_analysis.spraying_suitable:
            recommendations.append("✅ Current weather is optimal for farm operations")
        else:
            recommendations.append("⏰ Wait for better weather conditions for spraying")
        
        # Leaf-based nitrogen management
        if leaf_analysis.nitrogen_savings_potential > 15:
            recommendations.append(f"📊 LCC-based N management can save {leaf_analysis.nitrogen_savings_potential:.1f}% nitrogen")
        
        return recommendations
    
    def generate_action_items(
        self,
        weather_analysis: WeatherAnalysisResult,
        fertilizer_recommendations: List[FertilizerRecommendation],
        pesticide_recommendations: List[PesticideRecommendation],
        soil_analysis: SoilAnalysisResult
    ) -> tuple:
        """Generate immediate and seasonal action items"""
        immediate_actions = []
        seasonal_actions = []
        
        # Immediate actions based on weather
        if weather_analysis.spraying_suitable:
            immediate_actions.append("Apply fertilizers or pesticides today (early morning or late afternoon)")
        else:
            immediate_actions.append("Delay spraying until weather improves")
        
        if weather_analysis.irrigation_needed:
            immediate_actions.append("Irrigate crops today")
        
        if weather_analysis.disease_risk == "HIGH":
            immediate_actions.append("Monitor crops for disease symptoms daily")
        
        if weather_analysis.pest_activity_risk == "HIGH":
            immediate_actions.append("Check pest traps and monitor for outbreaks")
        
        # Immediate fertilizer actions
        for rec in fertilizer_recommendations:
            if rec.savings_kg_ha > 10:
                immediate_actions.append(f"Reduce {rec.fertilizer_type} application by {rec.savings_kg_ha:.1f} kg/ha")
        
        # Seasonal actions
        seasonal_actions.append("Test soil annually and update Soil Health Card")
        seasonal_actions.append("Maintain LCC readings every 7-10 days during crop growth")
        seasonal_actions.append("Practice crop rotation to break pest cycles")
        seasonal_actions.append("Build farm compost pit for organic manure")
        seasonal_actions.append("Install rainwater harvesting system")
        
        if soil_analysis.organic_carbon_status.value in ["very_low", "low"]:
            seasonal_actions.append("Apply farmyard manure (10-15 tonnes/ha) before next season")
        
        seasonal_actions.append("Set up weather station for real-time monitoring")
        seasonal_actions.append("Adopt integrated pest management (IPM) practices")
        
        return immediate_actions, seasonal_actions
    
    async def generate_advisory(self, request: FarmingRequest) -> IntegratedAdvisoryResult:
        """Generate comprehensive farming advisory"""
        # Get location
        lat = request.farmer_location.latitude
        lon = request.farmer_location.longitude
        
        # Perform analyses
        soil_analysis = self.soil_service.analyze(request.soil_health_card)
        leaf_analysis = self.leaf_service.analyze(request.leaf_colour_reading, 
                                                   request.current_fertilizer_usage.get("urea") if request.current_fertilizer_usage else None)
        weather_analysis = await self.weather_service.analyze(lat, lon)
        
        # Calculate recommendations
        fertilizer_recommendations = self.calculate_fertilizer_recommendations(
            request.crop_type, soil_analysis, leaf_analysis, weather_analysis,
            request.current_fertilizer_usage
        )
        pesticide_recommendations = self.calculate_pesticide_recommendations(
            request.crop_type, weather_analysis, soil_analysis.soil_health_score,
            request.current_pesticide_usage
        )
        
        # Generate overall recommendations
        overall_recommendations = self.generate_overall_recommendations(
            soil_analysis, leaf_analysis, weather_analysis,
            fertilizer_recommendations, pesticide_recommendations
        )
        
        # Generate action items
        immediate_actions, seasonal_actions = self.generate_action_items(
            weather_analysis, fertilizer_recommendations, pesticide_recommendations,
            soil_analysis
        )
        
        # Calculate overall savings percentages
        total_fert_savings = sum(r.savings_percent for r in fertilizer_recommendations) / len(fertilizer_recommendations) if fertilizer_recommendations else 0
        total_pest_savings = sum(r.savings_percent for r in pesticide_recommendations) / len(pesticide_recommendations) if pesticide_recommendations else 0
        
        # Calculate environmental impact score
        env_score = 100 - (total_fert_savings * 0.3 + total_pest_savings * 0.5)
        env_score = max(0, min(100, env_score))
        
        return IntegratedAdvisoryResult(
            timestamp=datetime.now(),
            farmer_location=request.farmer_location,
            crop_type=request.crop_type,
            farm_size_hectares=request.farm_size_hectares,
            soil_analysis=soil_analysis,
            leaf_analysis=leaf_analysis,
            weather_analysis=weather_analysis,
            fertilizer_recommendations=fertilizer_recommendations,
            pesticide_recommendations=pesticide_recommendations,
            total_fertilizer_savings_percent=round(total_fert_savings, 2),
            total_pesticide_savings_percent=round(total_pest_savings, 2),
            environmental_impact_score=round(env_score, 2),
            overall_recommendations=overall_recommendations,
            immediate_actions=immediate_actions,
            seasonal_actions=seasonal_actions
        )


# Singleton instance
recommendation_engine = RecommendationEngine()
