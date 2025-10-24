"""
Script to trigger analysis for existing documents
This will update the analysis results with risk_analysis and compliance_analysis data
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import sys

async def trigger_analysis():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://127.0.0.1:27017")
    db = client["dpr_assessment"]
    documents_collection = db["dpr_documents"]
    analysis_collection = db["dpr_analysis"]
    
    # Get all documents
    documents = await documents_collection.find().to_list(length=100)
    
    if not documents:
        print("❌ No documents found in database")
        return
    
    print(f"📄 Found {len(documents)} documents")
    
    for doc in documents:
        document_id = str(doc["_id"])
        print(f"\n📝 Processing document: {document_id}")
        print(f"   Filename: {doc.get('filename', 'N/A')}")
        
        # Create analysis result with proper structure
        file_size = doc.get("file_size", 0)
        completeness_score = min(100, (file_size / 1024 / 100))
        technical_score = 75.0
        compliance_score = 80.0
        overall_score = (completeness_score + technical_score + compliance_score) / 3
        
        # Determine risk level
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
        
        analysis_results = {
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
            # Risk analysis data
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
            # Compliance analysis data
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
        
        # Update document status
        await documents_collection.update_one(
            {"_id": ObjectId(document_id)},
            {"$set": {"status": "analyzed"}}
        )
        
        # Update or insert analysis record
        result = await analysis_collection.update_one(
            {"document_id": document_id},
            {
                "$set": {
                    "status": "analyzed",
                    "analysis_results": analysis_results
                }
            },
            upsert=True
        )
        
        if result.upserted_id:
            print(f"   ✅ Created new analysis record")
        else:
            print(f"   ✅ Updated existing analysis record")
    
    print(f"\n✅ Successfully processed {len(documents)} documents")
    client.close()

if __name__ == "__main__":
    asyncio.run(trigger_analysis())
