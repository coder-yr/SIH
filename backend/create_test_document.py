"""Script to create a test document and analysis entry"""
import asyncio
import json
from bson import ObjectId
from datetime import datetime

async def create_test_document():
    print("Creating test document and analysis entry")
    
    try:
        # Import MongoDB connection
        from app.db.mongodb import get_database
        
        # Connect to database
        db = await get_database()
        print("Successfully connected to database")
        
        # Create a test document
        new_document = {
            "title": "Test DPR Document",
            "filename": "test_document.pdf",
            "file_path": "uploads/test_document.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "project_type": "Road",
            "state": "Assam",
            "uploaded_by": "test_user",
            "status": "uploaded",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        document_result = await db.dpr_documents.insert_one(new_document)
        document_id = str(document_result.inserted_id)
        print(f"\nCreated new document with ID: {document_id}")
        
        # Create analysis entry for this document
        new_analysis = {
            "document_id": document_id,
            "status": "uploaded",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        analysis_result = await db.dpr_analysis.insert_one(new_analysis)
        print(f"Created new analysis entry with ID: {analysis_result.inserted_id}")
        
        # Verify both were created
        doc = await db.dpr_documents.find_one({"_id": ObjectId(document_id)})
        analysis = await db.dpr_analysis.find_one({"document_id": document_id})
        
        print("\n=== Document Details ===")
        print(json.dumps({k: str(v) for k, v in doc.items()}, indent=2))
        
        print("\n=== Analysis Details ===")
        print(json.dumps({k: str(v) for k, v in analysis.items()}, indent=2))
        
        print(f"\nTo test the API endpoint, use this document ID: {document_id}")
        print(f"curl -X GET \"http://localhost:8000/api/v1/analysis/status/{document_id}\" -H \"Authorization: Bearer YOUR_TOKEN\"")
        
        return document_id
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("Starting document creation script")
    document_id = asyncio.run(create_test_document())
    print(f"Document creation script completed. New ID: {document_id}")