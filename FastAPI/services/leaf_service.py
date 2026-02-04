"""
Leaf Colour Chart Analysis Service
Uses Leaf Colour Chart (LCC) readings to determine nitrogen status and optimize N application.
"""

from typing import Dict, List
from models import LeafColourReading, LeafAnalysisResult, CropType, NutrientLevel


class LeafColourChartService:
    """Service for analyzing leaf colour chart readings"""
    
    # Standard LCC thresholds for different crops
    # LCC value 1-5: 1 = pale yellow (N deficient), 5 = dark green (N sufficient)
    CROP_LCC_THRESHOLDS = {
        CropType.PADDY: {
            "critical_value": 3,
            "optimal_values": {
                "vegetative": (3.5, 4.5),
                "tillering": (4.0, 5.0),
                "panicle_initiation": (3.5, 4.5),
                "flowering": (3.0, 4.0)
            },
            "standard_n_rate": 100,  # kg N/ha for critical value
            "n_adjustment_per_unit": 25  # kg N per LCC unit
        },
        CropType.WHEAT: {
            "critical_value": 3,
            "optimal_values": {
                "tillering": (3.5, 4.5),
                "jointing": (4.0, 5.0),
                "flowering": (3.5, 4.5)
            },
            "standard_n_rate": 120,
            "n_adjustment_per_unit": 30
        },
        CropType.MAIZE: {
            "critical_value": 3,
            "optimal_values": {
                "vegetative": (4.0, 5.0),
                "tasseling": (3.5, 4.5),
                "grain_filling": (3.0, 4.0)
            },
            "standard_n_rate": 150,
            "n_adjustment_per_unit": 35
        },
        CropType.COTTON: {
            "critical_value": 3.5,
            "optimal_values": {
                "vegetative": (4.0, 5.0),
                "flowering": (3.5, 4.5),
                "boll_development": (3.0, 4.0)
            },
            "standard_n_rate": 100,
            "n_adjustment_per_unit": 25
        },
        CropType.SOYBEAN: {
            "critical_value": 3,
            "optimal_values": {
                "vegetative": (3.5, 4.5),
                "flowering": (3.0, 4.0),
                "pod_development": (3.5, 4.5)
            },
            "standard_n_rate": 30,
            "n_adjustment_per_unit": 10
        },
        CropType.SUGARCANE: {
            "critical_value": 3,
            "optimal_values": {
                "tillering": (4.0, 5.0),
                "grand_growth": (3.5, 4.5),
                "maturation": (3.0, 4.0)
            },
            "standard_n_rate": 200,
            "n_adjustment_per_unit": 50
        },
        CropType.GROUNDNUT: {
            "critical_value": 3,
            "optimal_values": {
                "vegetative": (3.5, 4.5),
                "flowering": (3.0, 4.0),
                "pod_filling": (3.5, 4.5)
            },
            "standard_n_rate": 40,
            "n_adjustment_per_unit": 15
        }
    }
    
    # Chlorophyll estimation based on LCC value
    CHLOROPHYLL_ESTIMATION = {
        1: 0.2,
        2: 0.35,
        3: 0.5,
        4: 0.7,
        5: 0.9
    }
    
    def __init__(self):
        pass
    
    def get_optimal_n_status(self, lcc_value: float, crop_type: CropType, growth_stage: str) -> NutrientLevel:
        """Determine nitrogen status based on LCC value"""
        crop_config = self.CROP_LCC_THRESHOLDS.get(crop_type, {})
        critical_value = crop_config.get("critical_value", 3)
        optimal_range = crop_config.get("optimal_values", {}).get(growth_stage.lower(), (3.0, 4.5))
        
        if lcc_value < critical_value:
            if lcc_value < critical_value - 1:
                return NutrientLevel.VERY_LOW
            return NutrientLevel.LOW
        elif lcc_value >= optimal_range[0] and lcc_value <= optimal_range[1]:
            return NutrientLevel.OPTIMAL
        elif lcc_value > optimal_range[1]:
            return NutrientLevel.HIGH
        else:
            return NutrientLevel.MEDIUM
    
    def calculate_nitrogen_recommendation(self, 
                                          lcc_value: float,
                                          crop_type: CropType,
                                          growth_stage: str,
                                          days_after_sowing: int) -> float:
        """Calculate recommended nitrogen application based on LCC"""
        crop_config = self.CROP_LCC_THRESHOLDS.get(crop_type, {})
        critical_value = crop_config.get("critical_value", 3)
        standard_n_rate = crop_config.get("standard_n_rate", 100)
        n_adjustment = crop_config.get("n_adjustment_per_unit", 25)
        
        # Calculate N rate based on LCC deviation from critical value
        if lcc_value < critical_value:
            # Deficient - need more N
            deficit = critical_value - lcc_value
            recommended_n = standard_n_rate + (deficit * n_adjustment)
        else:
            # Sufficient - can reduce N
            excess = lcc_value - critical_value
            recommended_n = max(0, standard_n_rate - (excess * n_adjustment * 0.5))
        
        # Stage-specific adjustments
        if growth_stage.lower() in ["vegetative", "tillering", "jointing"]:
            recommended_n *= 1.2  # Higher N in vegetative stage
        elif growth_stage.lower() in ["flowering", "maturation", "grain_filling"]:
            recommended_n *= 0.8  # Reduced N in later stages
        
        return round(recommended_n, 2)
    
    def calculate_nitrogen_savings(self, 
                                    current_n: float,
                                    recommended_n: float) -> float:
        """Calculate potential nitrogen savings"""
        if current_n > recommended_n:
            savings = current_n - recommended_n
            savings_percent = (savings / current_n) * 100
            return savings, savings_percent
        return 0, 0
    
    def estimate_chlorophyll(self, lcc_value: float) -> float:
        """Estimate chlorophyll content based on LCC value"""
        return self.CHOROPHYLL_ESTIMATION.get(int(lcc_value), 0.5)
    
    def generate_leaf_recommendations(self,
                                       lcc_value: float,
                                       crop_type: CropType,
                                       growth_stage: str,
                                       n_status: NutrientLevel,
                                       recommended_n: float,
                                       savings_percent: float) -> List[str]:
        """Generate leaf colour chart recommendations"""
        recommendations = []
        
        if n_status == NutrientLevel.VERY_LOW:
            recommendations.append(f"CRITICAL: Apply Urea immediately ({recommended_n:.0f} kg N/ha)")
            recommendations.append("Consider foliar spray of urea (2% solution) for quick recovery")
            recommendations.append("Split N application: 50% now, 50% after 7-10 days")
        elif n_status == NutrientLevel.LOW:
            recommendations.append(f"Apply additional nitrogen ({recommended_n:.0f} kg N/ha)")
            recommendations.append("Use split application for better utilization")
        elif n_status == NutrientLevel.MEDIUM:
            recommendations.append(f"Maintain current N levels ({recommended_n:.0f} kg N/ha)")
            recommendations.append("Monitor LCC regularly (every 7 days)")
        elif n_status == NutrientLevel.OPTIMAL:
            recommendations.append(f"Current N status is optimal ({recommended_n:.0f} kg N/ha)")
            recommendations.append(f"Potential nitrogen savings: {savings_percent:.1f}%")
            recommendations.append("Continue monitoring with LCC")
        elif n_status == NutrientLevel.HIGH:
            recommendations.append(f"Reduce nitrogen application ({recommended_n:.0f} kg N/ha)")
            recommendations.append(f"Potential nitrogen savings: {savings_percent:.1f}%")
            recommendations.append("Avoid further N application to prevent lodging and disease")
        
        # Crop-specific recommendations
        if crop_type == CropType.PADDY:
            recommendations.append("For paddy: Apply N in 3 splits (50% basal, 25% at tillering, 25% at panicle initiation)")
        elif crop_type == CropType.WHEAT:
            recommendations.append("For wheat: Apply N in 2 splits (50% at sowing, 50% at first irrigation)")
        elif crop_type == CropType.MAIZE:
            recommendations.append("For maize: Apply N in 2 splits (60% at sowing, 40% at 30 DAS)")
        
        recommendations.append("Best time for N application: early morning or late afternoon")
        recommendations.append("Avoid N application before heavy rainfall")
        
        return recommendations
    
    def analyze(self, leaf_reading: LeafColourReading, current_n_usage: float = None) -> LeafAnalysisResult:
        """Perform complete leaf colour chart analysis"""
        crop_type = leaf_reading.crop_type
        lcc_value = leaf_reading.leaf_colour_value
        growth_stage = leaf_reading.growth_stage.lower()
        
        # Determine N status
        n_status = self.get_optimal_n_status(lcc_value, crop_type, growth_stage)
        
        # Calculate recommended N
        recommended_n = self.calculate_nitrogen_recommendation(
            lcc_value, crop_type, growth_stage, leaf_reading.days_after_sowing
        )
        
        # Calculate savings
        savings_kg = 0
        savings_percent = 0
        if current_n_usage:
            savings_kg, savings_percent = self.calculate_nitrogen_savings(
                current_n_usage, recommended_n
            )
        
        # Estimate chlorophyll
        chlorophyll = self.estimate_chlorophyll(lcc_value)
        
        # Generate recommendations
        recommendations = self.generate_leaf_recommendations(
            lcc_value, crop_type, growth_stage, n_status, recommended_n, savings_percent
        )
        
        return LeafAnalysisResult(
            crop_type=crop_type,
            colour_value=lcc_value,
            nitrogen_status=n_status,
            chlorophyll_estimate=chlorophyll,
            recommended_nitrogen_kg_ha=recommended_n,
            nitrogen_savings_potential=savings_percent,
            recommendations=recommendations
        )


# Singleton instance
leaf_service = LeafColourChartService()
