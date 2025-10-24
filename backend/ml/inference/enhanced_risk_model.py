"""
Enhanced Risk Prediction Model for DPR Analysis
Predicts project risks based on DPR content and extracted features
"""
import os
import joblib
import numpy as np
from typing import Dict, List, Any, Tuple
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler
import logging

logger = logging.getLogger(__name__)

class FeatureExtractor(BaseEstimator, TransformerMixin):
    """Extracts features from DPR data for risk prediction"""
    
    def __init__(self):
        self.text_vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english'
        )
    
    def fit(self, X, y=None):
        # Fit text vectorizer on project descriptions
        texts = [x.get('project_description', '') for x in X]
        self.text_vectorizer.fit(texts)
        return self
    
    def transform(self, X):
        features = []
        
        for doc in X:
            # Text features
            text = doc.get('project_description', '')
            text_features = self.text_vectorizer.transform([text]).toarray()[0]
            
            # Numeric features
            numeric_features = [
                doc.get('total_cost', 0) / 1e6,  # Scale cost to millions
                doc.get('duration_months', 0) / 12.0,  # Convert to years
                len(doc.get('sections', {})),  # Number of sections
                len(doc.get('risk_factors', [])),  # Number of identified risks
                sum(1 for r in doc.get('risk_factors', []) 
                    if r.get('severity', '').lower() == 'high')
            ]
            
            # Categorical features
            project_type = doc.get('project_type', '').lower()
            type_features = [
                1 if 'infra' in project_type else 0,
                1 if 'health' in project_type else 0,
                1 if 'educat' in project_type else 0,
                1 if 'tourism' in project_type else 0
            ]
            
            # Combine all features
            combined = np.concatenate([
                text_features,
                numeric_features,
                type_features
            ])
            features.append(combined)
            
        return np.array(features)

class EnhancedRiskModel:
    """Enhanced risk prediction model for DPR analysis"""
    
    RISK_CATEGORIES = [
        'cost_overrun',
        'schedule_delay',
        'technical_challenges',
        'regulatory_issues',
        'environmental_impact',
        'resource_shortage'
    ]
    
    def __init__(self, models_dir: str = None):
        """Initialize the risk prediction model"""
        self.models_dir = models_dir or os.path.join(os.path.dirname(__file__), 'saved_models')
        self.models = {}
        self.feature_extractor = None
        self.scaler = StandardScaler()
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models or initialize new ones"""
        os.makedirs(self.models_dir, exist_ok=True)

        # Initialize feature extractor
        self.feature_extractor = FeatureExtractor()

        # Try to load fitted preprocessing (vectorizer + scaler)
        preprocess_path = os.path.join(self.models_dir, 'preprocess.joblib')
        try:
            if os.path.exists(preprocess_path):
                data = joblib.load(preprocess_path)
                fe = data.get('feature_extractor')
                sc = data.get('scaler')
                if fe is not None:
                    self.feature_extractor = fe
                if sc is not None:
                    self.scaler = sc
        except Exception as e:
            logger.warning(f"Failed to load preprocessing: {e}")
        
        # Initialize or load models for each risk category
        for category in self.RISK_CATEGORIES:
            model_path = os.path.join(self.models_dir, f'{category}_model.joblib')
            if os.path.exists(model_path):
                self.models[category] = joblib.load(model_path)
            else:
                # Initialize new model if none exists
                self.models[category] = Pipeline([
                    ('classifier', RandomForestClassifier(
                        n_estimators=100,
                        random_state=42,
                        class_weight='balanced'
                    ))
                ])
    
    def train(self, X: List[Dict], y: Dict[str, List[float]]):
        """
        Train risk prediction models
        
        Args:
            X: List of DPR documents with extracted features
            y: Dictionary of risk category to list of labels (0-1)
        """
        # Extract features
        X_features = self.feature_extractor.fit_transform(X)
        X_scaled = self.scaler.fit_transform(X_features)
        
        # Train each model
        for category in self.RISK_CATEGORIES:
            if category in y and len(y[category]) == len(X):
                logger.info(f"Training {category} model...")
                self.models[category].fit(X_scaled, y[category])
                
                # Save the trained model
                model_path = os.path.join(self.models_dir, f'{category}_model.joblib')
                joblib.dump(self.models[category], model_path)

        # Persist preprocessing so inference can transform consistently
        try:
            preprocess_path = os.path.join(self.models_dir, 'preprocess.joblib')
            joblib.dump({
                'feature_extractor': self.feature_extractor,
                'scaler': self.scaler
            }, preprocess_path)
        except Exception as e:
            logger.warning(f"Failed to save preprocessing artifacts: {e}")
    
    def predict_risks(self, dpr_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Predict risks for a single DPR document
        
        Args:
            dpr_data: Dictionary containing DPR document data
            
        Returns:
            Dictionary of risk category to probability (0-1)
        """
        try:
            # Extract features
            X = self.feature_extractor.transform([dpr_data])
            X_scaled = self.scaler.transform(X)
            
            # Make predictions for each risk category
            predictions = {}
            for category in self.RISK_CATEGORIES:
                if category in self.models:
                    proba = self.models[category].predict_proba(X_scaled)[0]
                    # Get probability of positive class (index 1)
                    predictions[category] = float(proba[1]) if len(proba) > 1 else float(proba[0])
            
            # Calculate overall risk score (weighted average)
            weights = {
                'cost_overrun': 0.25,
                'schedule_delay': 0.2,
                'technical_challenges': 0.2,
                'regulatory_issues': 0.15,
                'environmental_impact': 0.1,
                'resource_shortage': 0.1
            }
            
            overall_risk = sum(
                predictions.get(cat, 0) * weight 
                for cat, weight in weights.items()
            )
            
            predictions['overall_risk'] = min(1.0, max(0.0, overall_risk))
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error predicting risks: {str(e)}", exc_info=True)
            return {category: 0.0 for category in self.RISK_CATEGORIES + ['overall_risk']}
    
    def generate_mitigation_recommendations(self, 
                                         dpr_data: Dict[str, Any], 
                                         risk_predictions: Dict[str, float]) -> List[Dict]:
        """
        Generate mitigation recommendations based on predicted risks
        
        Args:
            dpr_data: The DPR document data
            risk_predictions: Dictionary of risk predictions from predict_risks()
            
        Returns:
            List of mitigation recommendations with priority
        """
        recommendations = []
        
        # High-level recommendations based on risk categories
        if risk_predictions.get('cost_overrun', 0) > 0.6:
            recommendations.append({
                'category': 'cost_overrun',
                'priority': 'high',
                'recommendation': 'Implement strict budget controls and contingency planning',
                'confidence': risk_predictions['cost_overrun']
            })
        
        if risk_predictions.get('schedule_delay', 0) > 0.6:
            recommendations.append({
                'category': 'schedule_delay',
                'priority': 'high',
                'recommendation': 'Develop detailed project schedule with buffer periods',
                'confidence': risk_predictions['schedule_delay']
            })
        
        # Add more specific recommendations based on project type and content
        project_type = dpr_data.get('project_type', '').lower()
        
        if 'infra' in project_type and risk_predictions.get('technical_challenges', 0) > 0.5:
            recommendations.append({
                'category': 'technical_challenges',
                'priority': 'medium',
                'recommendation': 'Conduct detailed geotechnical survey before project start',
                'confidence': risk_predictions['technical_challenges']
            })
        
        # Sort by priority (high to low) and confidence (high to low)
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        recommendations.sort(key=lambda x: (
            priority_order.get(x['priority'], 2), 
            -x['confidence']
        ))
        
        return recommendations

# Example usage:
if __name__ == "__main__":
    # Initialize model
    model = EnhancedRiskModel()
    
    # Example DPR data
    example_dpr = {
        'project_title': 'Road Construction Project',
        'project_type': 'Infrastructure Development',
        'total_cost': 250000000,  # 250 million INR
        'duration_months': 24,
        'project_description': 'Construction of a 50km highway connecting two major cities...',
        'sections': {
            'executive_summary': '...',
            'risk_analysis': '...',
            # ... other sections
        },
        'risk_factors': [
            {'description': 'Land acquisition delays', 'severity': 'high'},
            {'description': 'Monsoon impact on construction', 'severity': 'medium'}
        ]
    }
    
    # Predict risks
    risks = model.predict_risks(example_dpr)
    print("\nPredicted Risks:")
    for category, prob in risks.items():
        print(f"- {category}: {prob:.1%}")
    
    # Generate recommendations
    recommendations = model.generate_mitigation_recommendations(example_dpr, risks)
    print("\nRecommended Mitigations:")
    for rec in recommendations:
        print(f"- [{rec['priority'].upper()}] {rec['recommendation']} (Confidence: {rec['confidence']:.0%})")
