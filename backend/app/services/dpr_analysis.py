"""DPR Analysis Service"""
from typing import Dict, Any
from motor.motor_asyncio import AsyncIOMotorCollection
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

class DPRAnalysisService:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    async def analyze_document(self, document_id: str) -> Dict[str, Any]:
        """Analyze a DPR document and store results"""
        try:
            # Get document from database
            document = await self.collection.find_one({"_id": ObjectId(document_id)})
            if not document:
                raise ValueError("Document not found")

            # Get text content for analysis
            text_content = document.get("extracted_info", {}).get("text", "")
            if not text_content:
                raise ValueError("No text content available for analysis")

            # Perform analysis
            analysis_results = {
                "completeness_score": self._calculate_completeness(text_content),
                "technical_feasibility_score": self._assess_technical_feasibility(text_content),
                "compliance_score": self._check_compliance(text_content),
                "missing_sections": self._identify_missing_sections(text_content),
                "recommendations": self._generate_recommendations(text_content)
            }

            # Calculate overall score
            analysis_results["overall_score"] = (
                analysis_results["completeness_score"] +
                analysis_results["technical_feasibility_score"] +
                analysis_results["compliance_score"]
            ) / 3

            # Update document with results
            await self.collection.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "status": "analyzed",
                        "analysis_results": analysis_results
                    }
                }
            )

            return analysis_results

        except Exception as e:
            logger.error(f"Error analyzing document {document_id}: {str(e)}")
            # Update document with error status
            await self.collection.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "status": "error",
                        "error": str(e)
                    }
                }
            )
            raise

    def _calculate_completeness(self, text: str) -> float:
        """Calculate document completeness score"""
        # Required sections for a DPR
        required_sections = [
            "executive summary",
            "project background",
            "scope of work",
            "technical specifications",
            "cost estimates",
            "implementation schedule",
            "environmental impact",
            "risk assessment"
        ]
        
        # Convert to lowercase for case-insensitive matching
        text_lower = text.lower()
        
        # Count found sections
        found_sections = sum(1 for section in required_sections if section in text_lower)
        
        # Calculate score (0-100)
        return (found_sections / len(required_sections)) * 100

    def _assess_technical_feasibility(self, text: str) -> float:
        """Assess technical feasibility score"""
        # Technical aspects to check
        technical_aspects = [
            "specifications",
            "standards",
            "methodology",
            "technology",
            "equipment",
            "materials",
            "engineering",
            "construction",
            "testing",
            "quality control"
        ]
        
        text_lower = text.lower()
        aspects_found = sum(1 for aspect in technical_aspects if aspect in text_lower)
        
        return (aspects_found / len(technical_aspects)) * 100

    def _check_compliance(self, text: str) -> float:
        """Check compliance with guidelines"""
        # Compliance requirements
        compliance_items = [
            "regulations",
            "guidelines",
            "permits",
            "approvals",
            "certifications",
            "safety",
            "quality",
            "environmental",
            "legal",
            "standards"
        ]
        
        text_lower = text.lower()
        compliant_items = sum(1 for item in compliance_items if item in text_lower)
        
        return (compliant_items / len(compliance_items)) * 100

    def _identify_missing_sections(self, text: str) -> list:
        """Identify missing required sections"""
        required_sections = {
            "executive summary": ["executive summary", "overview", "synopsis"],
            "project background": ["background", "introduction", "context"],
            "scope of work": ["scope", "objectives", "deliverables"],
            "technical specifications": ["technical", "specifications", "requirements"],
            "cost estimates": ["cost", "budget", "financial", "estimates"],
            "implementation schedule": ["schedule", "timeline", "milestones"],
            "environmental impact": ["environmental", "impact assessment", "eco"],
            "risk assessment": ["risk", "mitigation", "challenges"]
        }
        
        text_lower = text.lower()
        missing_sections = []
        
        for section, keywords in required_sections.items():
            if not any(keyword in text_lower for keyword in keywords):
                missing_sections.append(section)
        
        return missing_sections

    def _generate_recommendations(self, text: str) -> list:
        """Generate improvement recommendations"""
        recommendations = []
        text_lower = text.lower()
        
        # Check for detailed cost breakdown
        if "cost breakdown" not in text_lower or "detailed cost" not in text_lower:
            recommendations.append("Include detailed cost breakdown with itemized expenses")
            
        # Check for environmental assessment
        if "environmental impact" not in text_lower:
            recommendations.append("Add comprehensive environmental impact assessment")
            
        # Check for risk mitigation
        if "risk mitigation" not in text_lower:
            recommendations.append("Include risk mitigation strategies")
            
        # Check for timeline
        if "timeline" not in text_lower and "schedule" not in text_lower:
            recommendations.append("Add detailed project timeline with milestones")
            
        # Check for technical details
        if "technical specifications" not in text_lower:
            recommendations.append("Provide detailed technical specifications")
        
        return recommendations or ["No specific recommendations at this time"]