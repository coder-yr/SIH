import pymongo
import json
from bson import ObjectId

class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, ObjectId):
            return str(obj)
        return super().default(obj)

def list_document_ids():
    # Connect to MongoDB
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["dpr_assessment"]
    
    # Check collections
    print("Available collections in dpr_assessment database:")
    collections = db.list_collection_names()
    print(collections)
    
    # Find documents in the dpr_documents collection
    if "dpr_documents" in collections:
        print("\nDPR Documents:")
        docs = list(db.dpr_documents.find({}, {"_id": 1, "title": 1, "status": 1}).limit(10))
        print(json.dumps(docs, indent=4, cls=JSONEncoder))
    
    # Find documents in the dpr_analysis collection
    if "dpr_analysis" in collections:
        print("\nDPR Analysis:")
        analyses = list(db.dpr_analysis.find({}, {"_id": 1, "document_id": 1}).limit(10))
        print(json.dumps(analyses, indent=4, cls=JSONEncoder))
    
    client.close()

if __name__ == "__main__":
    list_document_ids()