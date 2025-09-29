# app/utils/calibration.py
# =========================
from typing import List, Tuple, Dict, Optional, Any
import json
import os
import math
from bisect import bisect_left

class IsotonicCalibrator:
    """
    Isotonic calibration for improving probability predictions.
    
    This class implements isotonic regression to calibrate probability outputs,
    ensuring they better reflect true deficiency rates while maintaining monotonicity.
    """
    
    def __init__(self):
        self.calibration_points: List[Tuple[float, float]] = []
        self.is_fitted = False
        self.nutrient_name = ""
    
    def fit(self, raw_probabilities: List[float], true_labels: List[bool]) -> None:
        """
        Fit isotonic calibration from raw predictions and true labels.
        
        Args:
            raw_probabilities: Uncalibrated probabilities from the model
            true_labels: Ground truth binary labels (True = deficient)
        """
        if len(raw_probabilities) != len(true_labels):
            raise ValueError("Probabilities and labels must have same length")
        
        if len(raw_probabilities) == 0:
            raise ValueError("Need at least one data point for calibration")
        
        # Sort by raw probability
        sorted_data = sorted(zip(raw_probabilities, true_labels))
        
        # Pool Adjacent Violators (PAV) algorithm for isotonic regression
        bins = []
        for raw_prob, label in sorted_data:
            bins.append([raw_prob, float(label), 1])  # [x, y_sum, count]
        
        # Apply PAV algorithm
        i = 0
        while i < len(bins) - 1:
            if bins[i][1] / bins[i][2] > bins[i + 1][1] / bins[i + 1][2]:
                # Merge bins
                combined_x = (bins[i][0] * bins[i][2] + bins[i + 1][0] * bins[i + 1][2]) / (bins[i][2] + bins[i + 1][2])
                combined_y = bins[i][1] + bins[i + 1][1]
                combined_count = bins[i][2] + bins[i + 1][2]
                
                bins[i] = [combined_x, combined_y, combined_count]
                bins.pop(i + 1)
                
                # Back up if possible
                if i > 0:
                    i -= 1
            else:
                i += 1
        
        # Convert to calibration points
        self.calibration_points = []
        for bin_data in bins:
            raw_x = bin_data[0]
            calibrated_y = bin_data[1] / bin_data[2]  # Average of true labels in bin
            self.calibration_points.append((raw_x, calibrated_y))
        
        # Ensure endpoints
        if self.calibration_points[0][0] > 0.0:
            self.calibration_points.insert(0, (0.0, 0.0))
        if self.calibration_points[-1][0] < 1.0:
            self.calibration_points.append((1.0, 1.0))
        
        self.is_fitted = True
    
    def predict(self, raw_probabilities: List[float]) -> List[float]:
        """
        Apply isotonic calibration to raw probabilities.
        
        Args:
            raw_probabilities: Uncalibrated probabilities
            
        Returns:
            Calibrated probabilities
        """
        if not self.is_fitted:
            return raw_probabilities  # Return uncalibrated if not fitted
        
        calibrated = []
        for raw_prob in raw_probabilities:
            calibrated_prob = self._interpolate_calibration(raw_prob)
            calibrated.append(calibrated_prob)
        
        return calibrated
    
    def _interpolate_calibration(self, raw_prob: float) -> float:
        """Linear interpolation between calibration points."""
        raw_prob = max(0.0, min(1.0, raw_prob))  # Clamp to [0, 1]
        
        if len(self.calibration_points) == 0:
            return raw_prob
        
        # Find surrounding points
        x_values = [point[0] for point in self.calibration_points]
        idx = bisect_left(x_values, raw_prob)
        
        if idx == 0:
            return self.calibration_points[0][1]
        elif idx >= len(self.calibration_points):
            return self.calibration_points[-1][1]
        else:
            # Linear interpolation
            x1, y1 = self.calibration_points[idx - 1]
            x2, y2 = self.calibration_points[idx]
            
            if x2 == x1:
                return y1
            
            alpha = (raw_prob - x1) / (x2 - x1)
            return y1 + alpha * (y2 - y1)
    
    def save(self, filepath: str) -> None:
        """Save calibrator to file."""
        data = {
            "calibration_points": self.calibration_points,
            "is_fitted": self.is_fitted,
            "nutrient_name": self.nutrient_name
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
    
    def load(self, filepath: str) -> None:
        """Load calibrator from file."""
        if not os.path.exists(filepath):
            self.is_fitted = False
            return
        
        with open(filepath, "r") as f:
            data = json.load(f)
        
        self.calibration_points = data.get("calibration_points", [])
        self.is_fitted = data.get("is_fitted", False)
        self.nutrient_name = data.get("nutrient_name", "")

class CalibrationPipeline:
    """
    Management system for nutrient-specific calibrators.
    """
    
    def __init__(self, calibration_dir: str = "calibration_models"):
        self.calibration_dir = calibration_dir
        self.calibrators: Dict[str, IsotonicCalibrator] = {}
        self._ensure_dir()
    
    def _ensure_dir(self):
        """Create calibration directory if it doesn't exist."""
        if not os.path.exists(self.calibration_dir):
            os.makedirs(self.calibration_dir)
    
    def get_calibrator(self, nutrient: str) -> IsotonicCalibrator:
        """Get or create calibrator for a nutrient."""
        if nutrient not in self.calibrators:
            self.calibrators[nutrient] = IsotonicCalibrator()
            self.calibrators[nutrient].nutrient_name = nutrient
            
            # Try to load existing calibration
            filepath = os.path.join(self.calibration_dir, f"{nutrient.lower()}_calibrator.json")
            self.calibrators[nutrient].load(filepath)
        
        return self.calibrators[nutrient]
    
    def calibrate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply calibration to scoring results.
        
        Args:
            results: Output from score_all_nutrients
            
        Returns:
            Results with calibrated probabilities added
        """
        calibrated_results = []
        
        for result in results:
            nutrient = result["name"]
            raw_prob = result["probability"]
            
            calibrator = self.get_calibrator(nutrient)
            
            # Create calibrated result
            calibrated_result = dict(result)
            
            if calibrator.is_fitted:
                calibrated_prob = calibrator.predict([raw_prob])[0]
                calibrated_result["probability_calibrated"] = calibrated_prob
                calibrated_result["calibration_applied"] = True
                
                # Update uncertainty bounds if present
                if "uncertainty" in result:
                    uncertainty = result["uncertainty"]
                    raw_bounds = uncertainty["confidence_interval_90"]
                    calibrated_bounds = calibrator.predict(raw_bounds)
                    
                    calibrated_result["uncertainty"]["confidence_interval_90_calibrated"] = calibrated_bounds
                    calibrated_result["uncertainty"]["calibrated_uncertainty_width"] = calibrated_bounds[1] - calibrated_bounds[0]
            else:
                calibrated_result["probability_calibrated"] = raw_prob
                calibrated_result["calibration_applied"] = False
            
            calibrated_results.append(calibrated_result)
        
        return calibrated_results
    
    def train_calibrator(
        self, 
        nutrient: str, 
        raw_probabilities: List[float], 
        true_labels: List[bool]
    ) -> None:
        """
        Train a calibrator for a specific nutrient.
        
        Args:
            nutrient: Nutrient name (e.g., "Iron", "Zinc")
            raw_probabilities: Uncalibrated model predictions
            true_labels: Ground truth labels
        """
        calibrator = self.get_calibrator(nutrient)
        calibrator.fit(raw_probabilities, true_labels)
        
        # Save the trained calibrator
        filepath = os.path.join(self.calibration_dir, f"{nutrient.lower()}_calibrator.json")
        calibrator.save(filepath)
        
        print(f"✅ Trained and saved calibrator for {nutrient}")
        print(f"   Calibration points: {len(calibrator.calibration_points)}")
    
    def get_calibration_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all calibrators."""
        status = {}
        
        for nutrient in ["Iron", "Zinc"]:
            calibrator = self.get_calibrator(nutrient)
            status[nutrient] = {
                "is_fitted": calibrator.is_fitted,
                "calibration_points": len(calibrator.calibration_points),
                "file_exists": os.path.exists(
                    os.path.join(self.calibration_dir, f"{nutrient.lower()}_calibrator.json")
                )
            }
        
        return status

# Global calibration pipeline instance
_calibration_pipeline = None

def get_calibration_pipeline() -> CalibrationPipeline:
    """Get the global calibration pipeline instance."""
    global _calibration_pipeline
    if _calibration_pipeline is None:
        _calibration_pipeline = CalibrationPipeline()
    return _calibration_pipeline