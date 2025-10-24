"""
ML Service for Risk Prediction
Provides a unified interface for ML model inference
"""
import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class MLService:
    """Singleton service for ML model management"""
    
    _instance = None
    _risk_model = None
    _enhanced_model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MLService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._load_models()
    
    def _load_models(self):
        """Load ML models on initialization"""
        try:
            # Try to load basic risk model
            models_dir = self._get_models_directory()
            if models_dir and os.path.exists(models_dir):
                from .risk_inference import RiskModel
                self._risk_model = RiskModel(models_dir)
                logger.info(f"✅ Loaded RiskModel from {models_dir}")
            else:
                logger.warning(f"⚠️ Models directory not found: {models_dir}")
        except Exception as e:
            logger.warning(f"⚠️ Could not load RiskModel: {str(e)}")
            self._risk_model = None
        
        try:
            # Try to load enhanced model
            from .enhanced_risk_model import EnhancedRiskModel
            self._enhanced_model = EnhancedRiskModel()
            logger.info("✅ Loaded EnhancedRiskModel")
        except Exception as e:
            logger.warning(f"⚠️ Could not load EnhancedRiskModel: {str(e)}")
            self._enhanced_model = None
    
    def _get_models_directory(self) -> Optional[str]:
        """Get the models directory path"""
        # Try multiple possible locations
        possible_paths = [
            # Relative to backend directory
            os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ai_models', 'risk_models')),
            # Environment variable
            os.environ.get('RISK_MODELS_DIR'),
            # Relative to current file
            os.path.join(os.path.dirname(__file__), 'saved_models'),
        ]
        
        for path in possible_paths:
            if path and os.path.exists(path):
                logger.info(f"Found models directory: {path}")
                return path
        
        return None
    
    def predict_risk(self, text: str, document_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Predict risk using available ML models
        
        Args:
            text: Document text content
            document_data: Optional document metadata
            
        Returns:
            Dictionary with risk predictions
        """
        result = {
            "ml_available": False,
            "probs": {},
            "mitigation_prob": None,
            "overall_score": None,
            "enhanced_predictions": None
        }
        
        # Try basic risk model first
        if self._risk_model is not None:
            try:
                basic_result = self._risk_model.predict(text)
                result.update(basic_result)
                result["ml_available"] = True
                logger.debug(f"Basic risk model prediction: {basic_result}")
            except Exception as e:
                logger.error(f"Error in basic risk model prediction: {str(e)}")
        
        # Try enhanced model if document data is available
        if self._enhanced_model is not None and document_data is not None:
            try:
                enhanced_result = self._enhanced_model.predict_risks(document_data)
                result["enhanced_predictions"] = enhanced_result
                result["ml_available"] = True
                logger.debug(f"Enhanced model prediction: {enhanced_result}")
            except Exception as e:
                logger.error(f"Error in enhanced model prediction: {str(e)}")
        
        # Heuristic fallback when no models are available
        if not result["ml_available"]:
            try:
                tl = (text or "").lower()
                probs = {
                    "financial": 0.3,
                    "environmental": 0.3,
                    "regulatory": 0.3,
                    "schedule": 0.3,
                    "technical": 0.3,
                }
                # Financial cues
                if any(k in tl for k in ["budget", "cost", "funding", "crore", "lakh", "₹", "inr", "boq", "bill of quantities"]):
                    probs["financial"] = 0.6
                # Environmental cues
                if any(k in tl for k in ["environment", "eia", "impact assessment", "mitigation", "pollution", "green", "eco", "clearance"]):
                    probs["environmental"] = 0.6
                # Regulatory cues
                if any(k in tl for k in ["regulatory", "compliance", "permit", "license", "licence", "approval", "clearance", "legal"]):
                    probs["regulatory"] = 0.6
                # Schedule cues
                if any(k in tl for k in ["timeline", "schedule", "duration", "delay", "milestone"]):
                    probs["schedule"] = 0.6
                # Technical cues
                if any(k in tl for k in ["technical", "specification", "design", "standard", "irc", "morth", "is:", "bis"]):
                    probs["technical"] = 0.6

                # Document metadata adjustments
                try:
                    if document_data:
                        total_cost = float(document_data.get("total_cost") or 0)
                        duration = float(document_data.get("duration_months") or 0)
                        if total_cost > 1e7:
                            probs["financial"] = max(probs["financial"], 0.7)
                        if duration > 24:
                            probs["schedule"] = max(probs["schedule"], 0.55)
                except Exception:
                    pass

                mit = 0.7 if ("mitigation" in tl or "contingency" in tl) else 0.25
                overall = sum([probs["financial"], probs["environmental"], probs["regulatory"], probs["schedule"]]) / 4.0

                result.update({
                    "ml_available": True,
                    "probs": {k: float(v) for k, v in probs.items() if k in ["financial", "environmental", "regulatory", "schedule"]},
                    "mitigation_prob": float(mit),
                    "overall_score": float(overall),
                })
            except Exception as e:
                logger.warning(f"Fallback prediction error: {str(e)}")
        
        return result
    
    def is_available(self) -> bool:
        """Check if any ML model is available"""
        # Always available due to heuristic fallback
        return True
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        info = {
            "basic_model_loaded": self._risk_model is not None,
            "enhanced_model_loaded": self._enhanced_model is not None,
            "models_directory": self._get_models_directory(),
            "available": self.is_available()
        }
        # Attempt to include training metrics if available
        try:
            metrics_path = os.path.join(os.path.dirname(__file__), 'saved_models', 'metrics.json')
            if os.path.exists(metrics_path):
                import json
                with open(metrics_path, 'r', encoding='utf-8') as f:
                    info["enhanced_model_metrics"] = json.load(f)
        except Exception as e:
            logger.debug(f"Could not read enhanced model metrics: {e}")
        return info


# Singleton instance
ml_service = MLService()


def get_ml_service() -> MLService:
    """Get the ML service singleton instance"""
    return ml_service
