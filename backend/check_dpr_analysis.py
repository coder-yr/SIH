from motor.motor_asyncio import AsyncIOMotorClient
import asyncio
from bson import ObjectId
import json

async def main():
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["dpr_assessment"]
    
    doc_id = "68dfe2d6bae493c01ff334bc"
    
    # Check if document exists in dpr_documents
    print(f"\nChecking document {doc_id} in dpr_documents collection:")
    doc = await db.dpr_documents.find_one({"_id": ObjectId(doc_id)})
    print(f"Document exists: {doc is not None}")
    if doc:
        # Convert ObjectId to string for JSON serialization
        doc['_id'] = str(doc['_id'])
        if 'created_at' in doc:
            doc['created_at'] = str(doc['created_at'])
        if 'updated_at' in doc:
            doc['updated_at'] = str(doc['updated_at'])
        print(json.dumps(doc, indent=2))
    
    # Check if analysis record exists in dpr_analysis
    print(f"\nChecking for analysis record in dpr_analysis collection:")
    analysis = await db.dpr_analysis.find_one({"document_id": doc_id})
    print(f"Analysis record exists: {analysis is not None}")
    if analysis:
        analysis['_id'] = str(analysis['_id'])
        if 'created_at' in analysis:
            analysis['created_at'] = str(analysis['created_at'])
        if 'updated_at' in analysis:
            analysis['updated_at'] = str(analysis['updated_at'])
        print(json.dumps(analysis, indent=2))
    else:
        print(f"No analysis record found for document_id: {doc_id}")
    
    # If analysis record doesn't exist, create one for testing
    if not analysis:
        print(f"\nCreating a test analysis record for document_id: {doc_id}")
        new_analysis = {
            "document_id": doc_id,
            "status": "uploaded",  # Options: uploaded, processing, analyzed, error
            "created_at": None,  # Will be set by MongoDB
            "updated_at": None   # Will be set by MongoDB
        }
        
        result = await db.dpr_analysis.insert_one(new_analysis)
        print(f"Created analysis record with ID: {result.inserted_id}")
        
        # Retrieve and print the newly created record
        new_record = await db.dpr_analysis.find_one({"_id": result.inserted_id})
        if new_record:
            new_record['_id'] = str(new_record['_id'])
            print(json.dumps(new_record, indent=2))

asyncio.run(main())