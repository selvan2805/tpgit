"""
Soil Health Card Analysis Service
Analyzes soil data and provides recommendations for optimized fertilizer usage.
"""

from typing import Dict, List
from models import SoilHealthCard, SoilAnalysisResult, SoilPHLevel, NutrientLevel


class SoilAnalysisService:
    """Service for analyzing soil health card data"""
    
    # Standard nutrient thresholds (can be customized based on regional standards)
    NUTRIENT_THRESHOLDS = {
        "organic_carbon": {
            "very_low": 0.2,
            "low": 0.4,
            "medium": 0.6,
            "high": 0.8,
            "very_high": 1.0
        },
        "nitrogen": {
            "very_low": 100,
            "low": 200,
            "medium": 300,
            "high": 450,
            "very_high": 600
        },
        "phosphorus": {
            "very_low": 10,
            "low": 20,
            "medium": 35,
            "high": 50,
            "very_high": 70
        },
        "potassium": {
            "very_low": 100,
            "low": 150,
            "medium": 250,
            "high": 350,
            "very_high": 500
        },
        "zinc": {
            "very_low": 0.3,
            "low": 0.6,
            "medium": 1.0,
            "high": 1.5,
            "very_high": 2.0
        },
        "iron": {
            "very_low": 2.0,
            "low": 4.0,
            "medium": 6.0,
            "high": 10.0,
            "very_high": 15.0
        },
        "manganese": {
            "very_low": 2.0,
            "low": 4.0,
            "medium": 6.0,
            "high": 10.0,
            "very_high": 15.0
        },
        "copper": {
            "very_low": 0.2,
            "low": 0.4,
            "medium": 0.6,
            "high": 1.0,
            "very_high": 1.5
        },
        "boron": {
            "very_low": 0.2,
            "low": 0.4,
            "medium": 0.6,
            "high": 1.0,
            "very_high": 1.5
        },
        "sulphur": {
            "very_low": 5,
            "low": 10,
            "medium": 20,
            "high": 30,
            "very_high": 50
        }
    }
    
    def __init__(self):
        pass
    
    def get_ph_category(self, ph: float) -> SoilPHLevel:
        """Categorize pH level"""
        if ph < 5.5:
            return SoilPHLevel.STRONGLY_ACIDIC
        elif ph < 6.5:
            return SoilPHLevel.MODERATELY_ACIDIC
        elif ph < 7.5:
            return SoilPHLevel.NEUTRAL
        elif ph < 8.5:
            return SoilPHLevel.MODERATELY_ALKALINE
        else:
            return SoilPHLevel.STRONGLY_ALKALINE
    
    def get_nutrient_level(self, value: float, nutrient: str) -> NutrientLevel:
        """Determine nutrient level category"""
        thresholds = self.NUTRIENT_THRESHOLDS.get(nutrient, {})
        if value < thresholds.get("very_low", 0):
            return NutrientLevel.VERY_LOW
        elif value < thresholds.get("low", 0):
            return NutrientLevel.LOW
        elif value < thresholds.get("medium", 0):
            return NutrientLevel.MEDIUM
        elif value < thresholds.get("high", 0):
            return NutrientLevel.HIGH
        else:
            return NutrientLevel.VERY_HIGH
    
    def calculate_soil_health_score(self, 
                                    ph_category: SoilPHLevel,
                                    oc_status: NutrientLevel,
                                    n_status: NutrientLevel,
                                    p_status: NutrientLevel,
                                    k_status: NutrientLevel) -> float:
        """Calculate overall soil health score (0-100)"""
        score = 0
        
        # pH contribution (30 points)
        if ph_category == SoilPHLevel.NEUTRAL:
            score += 30
        elif ph_category in [SoilPHLevel.MODERATELY_ACIDIC, SoilPHLevel.MODERATELY_ALKALINE]:
            score += 20
        else:
            score += 10
        
        # Organic Carbon contribution (25 points)
        oc_scores = {
            NutrientLevel.VERY_LOW: 5,
            NutrientLevel.LOW: 10,
            NutrientLevel.MEDIUM: 18,
            NutrientLevel.HIGH: 22,
            NutrientLevel.VERY_HIGH: 25
        }
        score += oc_scores.get(oc_status, 0)
        
        # NPK contribution (45 points total)
        npk_scores = {
            NutrientLevel.VERY_LOW: 3,
            NutrientLevel.LOW: 7,
            NutrientLevel.MEDIUM: 12,
            NutrientLevel.HIGH: 14,
            NutrientLevel.VERY_HIGH: 15
        }
        score += npk_scores.get(n_status, 0)
        score += npk_scores.get(p_status, 0)
        score += npk_scores.get(k_status, 0)
        
        return min(100, score)
    
    def generate_soil_recommendations(self, 
                                       soil_card: SoilHealthCard,
                                       ph_category: SoilPHLevel,
                                       oc_status: NutrientLevel,
                                       n_status: NutrientLevel,
                                       p_status: NutrientLevel,
                                       k_status: NutrientLevel,
                                       micronutrient_status: Dict[str, NutrientLevel]) -> List[str]:
        """Generate soil-specific recommendations"""
        recommendations = []
        
        # pH recommendations
        if ph_category == SoilPHLevel.STRONGLY_ACIDIC:
            recommendations.append("Apply agricultural lime to raise soil pH (recommend 2-3 tonnes/ha)")
        elif ph_category == SoilPHLevel.STRONGLY_ALKALINE:
            recommendations.append("Apply elemental sulfur or gypsum to lower soil pH")
        elif ph_category == SoilPHLevel.MODERATELY_ACIDIC:
            recommendations.append("Consider light liming (1-1.5 tonnes/ha) for optimal nutrient availability")
        
        # Organic Carbon recommendations
        if oc_status in [NutrientLevel.VERY_LOW, NutrientLevel.LOW]:
            recommendations.append("Increase organic matter: apply farmyard manure (10-15 tonnes/ha)")
            recommendations.append("Practice crop residue management and mulching")
            recommendations.append("Consider green manuring with dhaincha or sunhemp")
        
        # Nitrogen recommendations
        if n_status in [NutrientLevel.VERY_LOW, NutrientLevel.LOW]:
            recommendations.append("Increase nitrogen application through organic sources")
            recommendations.append("Consider biological nitrogen fixation with legumes")
        elif n_status in [NutrientLevel.HIGH, NutrientLevel.VERY_HIGH]:
            recommendations.append("Reduce nitrogen fertilizer application by 25-30%")
            recommendations.append("Avoid over-application to prevent environmental pollution")
        
        # Phosphorus recommendations
        if p_status in [NutrientLevel.VERY_LOW, NutrientLevel.LOW]:
            recommendations.append("Apply phosphorus-rich fertilizers (DAP, SSP)")
            recommendations.append("Use phosphate solubilizing bacteria to improve P availability")
        elif p_status in [NutrientLevel.HIGH, NutrientLevel.VERY_HIGH]:
            recommendations.append("Reduce phosphorus application significantly")
            recommendations.append("Excess P can inhibit zinc and iron uptake")
        
        # Potassium recommendations
        if k_status in [NutrientLevel.VERY_LOW, NutrientLevel.LOW]:
            recommendations.append("Apply potash fertilizers (MOP)")
            recommendations.append("Consider K-rich organic sources like wood ash")
        elif k_status in [NutrientLevel.HIGH, NutrientLevel.VERY_HIGH]:
            recommendations.append("Reduce potassium application")
            recommendations.append("Excess K can imbalance Mg and Ca uptake")
        
        # Micronutrient recommendations
        for nutrient, status in micronutrient_status.items():
            if status in [NutrientLevel.VERY_LOW, NutrientLevel.LOW]:
                recommendations.append(f"Address {nutrient.upper()} deficiency through soil or foliar application")
        
        # General recommendations
        recommendations.append("Practice integrated nutrient management for sustainable soil health")
        recommendations.append("Rotate crops to break pest and disease cycles")
        
        return recommendations
    
    def analyze(self, soil_card: SoilHealthCard) -> SoilAnalysisResult:
        """Perform complete soil analysis"""
        # Analyze pH
        ph_category = self.get_ph_category(soil_card.ph_level)
        
        # Analyze macronutrients
        oc_status = self.get_nutrient_level(soil_card.organic_carbon, "organic_carbon")
        n_status = self.get_nutrient_level(soil_card.nitrogen, "nitrogen")
        p_status = self.get_nutrient_level(soil_card.phosphorus, "phosphorus")
        k_status = self.get_nutrient_level(soil_card.potassium, "potassium")
        
        # Analyze micronutrients
        micronutrient_status = {}
        micronutrients = ["zinc", "iron", "manganese", "copper", "boron", "sulphur"]
        for nutrient in micronutrients:
            value = getattr(soil_card, nutrient, None)
            if value is not None:
                micronutrient_status[nutrient] = self.get_nutrient_level(value, nutrient)
        
        # Calculate health score
        health_score = self.calculate_soil_health_score(
            ph_category, oc_status, n_status, p_status, k_status
        )
        
        # Generate recommendations
        recommendations = self.generate_soil_recommendations(
            soil_card, ph_category, oc_status, n_status, p_status, k_status, micronutrient_status
        )
        
        return SoilAnalysisResult(
            ph_category=ph_category,
            organic_carbon_status=oc_status,
            nitrogen_status=n_status,
            phosphorus_status=p_status,
            potassium_status=k_status,
            micronutrient_status=micronutrient_status,
            soil_health_score=health_score,
            recommendations=recommendations
        )


# Singleton instance
soil_service = SoilAnalysisService()
