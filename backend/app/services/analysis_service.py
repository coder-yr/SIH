from typing import Dict, Any
import asyncio
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from app.core.config import settings
from app.services.nlp_service import NLPService

class AnalysisService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.documents_collection = self.db["dpr_documents"]
        self.analysis_collection = self.db["dpr_analysis"]
        self.nlp_service = NLPService() # Initialize NLP Service

    async def start_analysis(self, document_id: str) -> None:
        """Start the analysis process for a document"""
        try:
            # Update status to processing in both collections
            await self.documents_collection.update_one(
                {"_id": ObjectId(document_id)},
                {"$set": {"status": "processing"}}
            )
            
            await self.analysis_collection.update_one(
                {"document_id": document_id},
                {"$set": {"status": "processing"}}
            )
            
            # Simulate analysis processing time (remove in production)
            await asyncio.sleep(5)
            
            # Perform document analysis
            document = await self.documents_collection.find_one({"_id": ObjectId(document_id)})
            if document:
                analysis_results = await self._analyze_document(document)
                
                # Update document with analysis results
                await self.documents_collection.update_one(
                    {"_id": ObjectId(document_id)},
                    {"$set": {"status": "analyzed"}}
                )
                
                # Update analysis collection with results
                await self.analysis_collection.update_one(
                    {"document_id": document_id},
                    {
                        "$set": {
                            "status": "analyzed",
                            "analysis_results": analysis_results
                        }
                    }
                )
        except Exception as e:
            # If analysis fails, update status and store error in both collections
            await self.documents_collection.update_one(
                {"_id": ObjectId(document_id)},
                {"$set": {"status": "error"}}
            )
            
            await self.analysis_collection.update_one(
                {"document_id": document_id},
                {
                    "$set": {
                        "status": "error",
                        "error": str(e)
                    }
                }
            )
            raise

    async def _analyze_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform actual document analysis using NLP service.
        """
        extracted_info = document.get("extracted_info", {})
        text_content = extracted_info.get("text", "")
        document_id = str(document.get("_id", ""))

        # Perform NLP analysis
        nlp_results = self.nlp_service.analyze(text_content)

        # --- DYNAMIC SCORING LOGIC ---
        # 1. Completeness Score (based on keywords and sections)
        required_keywords = ['objective', 'scope', 'budget', 'timeline', 'risk']
        found_keywords = {kw.lower() for kw in nlp_results['keywords']}
        completeness_score = (len(found_keywords.intersection(required_keywords)) / len(required_keywords)) * 100 if required_keywords else 0

        # 2. Technical Feasibility Score (based on entities and sentiment)
        technical_entities = {'technology', 'engineering', 'construction', 'material'}
        found_entities = {ent[1].lower() for ent in nlp_results['entities']}
        technical_relevance = len(found_entities.intersection(technical_entities)) > 0
        positive_sentiment = nlp_results['sentiment']['compound'] > 0
        technical_score = 70 + (20 if technical_relevance else 0) + (10 if positive_sentiment else 0)

        # 3. Compliance Score (based on compliance-related keywords)
        compliance_keywords = {'regulation', 'guideline', 'standard', 'approval', 'environmental'}
        compliance_score = (len(found_keywords.intersection(compliance_keywords)) / len(compliance_keywords)) * 100 if compliance_keywords else 0
        
        overall_score = (completeness_score + technical_score + compliance_score) / 3
        
        # Determine risk level based on overall score
        if overall_score >= 80:
            risk_level = "Low Risk"
            risk_score = 85.0
        elif overall_score >= 60:
            risk_level = "Moderate Risk"
            risk_score = 65.0
        else:
            risk_level = "High Risk"
            risk_score = 45.0
        
        # Determine compliance status
        if compliance_score >= 90:
            compliance_status = "Fully Compliant"
        elif compliance_score >= 70:
            compliance_status = "Partially Compliant"
        else:
            compliance_status = "Non-Compliant"
        
        return {
            "completeness_score": completeness_score,
            "technical_feasibility_score": technical_score,
            "compliance_score": compliance_score,
            "overall_score": overall_score,
            "missing_sections": [],
            "inconsistencies": [],
            "recommendations": [
                "Consider adding more detailed cost breakdown",
                "Include environmental impact assessment"
            ],
            # Add risk analysis data for frontend
            "risk_analysis": {
                "document_id": document_id,
                "risk_level": risk_level,
                "risk_score": risk_score,
                "risk_factors": [
                    {
                        "category": "Technical Feasibility",
                        "severity": "medium" if technical_score < 80 else "low",
                        "description": "Technical implementation assessment",
                        "mitigation": "Conduct detailed technical review"
                    },
                    {
                        "category": "Document Completeness",
                        "severity": "low" if completeness_score > 70 else "high",
                        "description": "Document completeness evaluation",
                        "mitigation": "Add missing sections and details"
                    }
                ],
                "overall_risk_score": risk_score,
                "risk_distribution": {
                    "high": 0 if risk_level == "Low Risk" else (1 if risk_level == "High Risk" else 0),
                    "medium": 1 if risk_level == "Moderate Risk" else 0,
                    "low": 1 if risk_level == "Low Risk" else 0
                }
            },
            # Add compliance analysis data for frontend
            "compliance_analysis": {
                "document_id": document_id,
                "overall_status": compliance_status,
                "compliance_score": compliance_score,
                "requirements": [
                    {
                        "category": "Environmental Compliance",
                        "status": "compliant" if compliance_score > 75 else "non_compliant",
                        "requirements_met": int(compliance_score / 100 * 10),
                        "total_requirements": 10,
                        "details": "Environmental regulations assessment"
                    },
                    {
                        "category": "Safety Standards",
                        "status": "compliant" if compliance_score > 70 else "partial",
                        "requirements_met": int(compliance_score / 100 * 8),
                        "total_requirements": 8,
                        "details": "Safety standards evaluation"
                    },
                    {
                        "category": "Legal Requirements",
                        "status": "compliant" if compliance_score > 80 else "non_compliant",
                        "requirements_met": int(compliance_score / 100 * 12),
                        "total_requirements": 12,
                        "details": "Legal compliance check"
                    }
                ],
                "non_compliance_items": [] if compliance_score > 90 else [
                    {
                        "item": "Missing environmental impact assessment",
                        "severity": "medium",
                        "recommendation": "Add comprehensive environmental impact study"
                    }
                ],
                "recommendations": [
                    "Review all compliance requirements thoroughly",
                    "Update documentation to meet latest standards"
                ]
            }
        }

    async def get_analysis_status(self, document_id: str) -> Dict[str, Any]:
        """Get the current analysis status and results for a document"""
        try:
            # First check if document exists
            document = await self.documents_collection.find_one({"_id": ObjectId(document_id)})
            if not document:
                return {
                    "document_id": document_id,
                    "status": "not_found"
                }
            
            # Get analysis record
            analysis = await self.analysis_collection.find_one({"document_id": document_id})
            if not analysis:
                return {
                    "document_id": document_id,
                    "status": document.get("status", "unknown")
                }
                
            response = {
                "document_id": str(document_id),
                "status": analysis.get("status", document.get("status", "unknown"))
            }
            
            # Include analysis results if available
            if analysis.get("status") == "analyzed":
                response["results"] = analysis.get("analysis_results", {})
            elif analysis.get("status") == "error":
                response["error"] = analysis.get("error")
                
            return response
        except Exception as e:
            return {
                "document_id": document_id,
                "status": "error",
                "error": str(e)
            }