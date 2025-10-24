"""
DPR Database Service: Handles database operations for DPR documents
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from bson import ObjectId
from pymongo import ReturnDocument

from app.db.mongodb import get_database
from app.core.config import settings

class DPRDatabaseService:
    """Handles database operations for DPR documents"""
    
    def __init__(self):
        self.collection_name = settings.MONGO_COLLECTION_DPR
        
    async def get_collection(self):
        """Get the DPR collection"""
        db = await get_database()
        return db[self.collection_name]
    
    async def create_dpr_document(self, document_data: Dict[str, Any]) -> str:
        """
        Create a new DPR document
        
        Args:
            document_data: Document data including file info and metadata
            
        Returns:
            str: The created document ID
        """
        collection = await self.get_collection()
        
        # Add timestamps
        now = datetime.utcnow()
        document = {
            **document_data,
            "status": "uploaded",
            "created_at": now,
            "updated_at": now,
            "version": 1
        }
        
        result = await collection.insert_one(document)
        return str(result.inserted_id)
    
    async def update_dpr_document(
        self, 
        document_id: str, 
        update_data: Dict[str, Any],
        increment_version: bool = True
    ) -> Optional[Dict[str, Any]]:
        """
        Update a DPR document
        
        Args:
            document_id: The document ID to update
            update_data: Fields to update
            increment_version: Whether to increment the version number
            
        Returns:
            Optional[Dict]: The updated document or None if not found
        """
        collection = await self.get_collection()
        
        # Prepare update
        update = {"$set": {"updated_at": datetime.utcnow(), **update_data}}
        
        if increment_version:
            update["$inc"] = {"version": 1}
        
        # Find and update the document
        result = await collection.find_one_and_update(
            {"_id": ObjectId(document_id)},
            update,
            return_document=ReturnDocument.AFTER
        )
        
        return result
    
    async def get_dpr_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a DPR document by ID
        
        Args:
            document_id: The document ID to retrieve
            
        Returns:
            Optional[Dict]: The document or None if not found
        """
        collection = await self.get_collection()
        document = await collection.find_one({"_id": ObjectId(document_id)})
        
        if document:
            # Convert ObjectId to string for JSON serialization
            document["id"] = str(document["_id"])
            
        return document
    
    async def list_dpr_documents(
        self, 
        status: Optional[str] = None,
        user_id: Optional[str] = None,
        limit: int = 10,
        skip: int = 0,
        sort_field: str = "created_at",
        sort_direction: int = -1
    ) -> List[Dict[str, Any]]:
        """
        List DPR documents with optional filtering and pagination
        
        Args:
            status: Filter by status
            user_id: Filter by user ID
            limit: Maximum number of documents to return
            skip: Number of documents to skip
            sort_field: Field to sort by
            sort_direction: Sort direction (1 for ascending, -1 for descending)
            
        Returns:
            List[Dict]: List of matching documents
        """
        collection = await self.get_collection()
        
        # Build query
        query = {}
        if status:
            query["status"] = status
        if user_id:
            query["user_id"] = user_id
        
        # Execute query
        cursor = collection.find(query)
        
        # Apply sorting
        cursor = cursor.sort(sort_field, sort_direction)
        
        # Apply pagination
        cursor = cursor.skip(skip).limit(limit)
        
        # Convert cursor to list and clean up ObjectIds
        documents = []
        async for doc in cursor:
            doc["id"] = str(doc["_id"])
            documents.append(doc)
            
        return documents
    
    async def add_analysis_result(
        self, 
        document_id: str, 
        analysis_result: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Add analysis results to a DPR document
        
        Args:
            document_id: The document ID to update
            analysis_result: The analysis results to add
            
        Returns:
            Optional[Dict]: The updated document or None if not found
        """
        return await self.update_dpr_document(
            document_id=document_id,
            update_data={
                "status": "analyzed",
                "analysis_result": analysis_result,
                "analyzed_at": datetime.utcnow()
            }
        )
    
    async def update_document_status(
        self, 
        document_id: str, 
        status: str,
        error: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Update the status of a DPR document
        
        Args:
            document_id: The document ID to update
            status: The new status
            error: Optional error message if status is 'error'
            
        Returns:
            Optional[Dict]: The updated document or None if not found
        """
        update_data = {"status": status}
        if error:
            update_data["error"] = error
            
        return await self.update_dpr_document(
            document_id=document_id,
            update_data=update_data
        )
    
    async def add_comment(
        self, 
        document_id: str, 
        user_id: str, 
        text: str,
        tags: Optional[List[str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Add a comment to a DPR document
        
        Args:
            document_id: The document ID to add the comment to
            user_id: The ID of the user adding the comment
            text: The comment text
            tags: Optional list of tags for the comment
            
        Returns:
            Optional[Dict]: The updated document or None if not found
        """
        comment = {
            "id": str(ObjectId()),
            "user_id": user_id,
            "text": text,
            "created_at": datetime.utcnow(),
            "tags": tags or []
        }
        
        collection = await self.get_collection()
        
        result = await collection.update_one(
            {"_id": ObjectId(document_id)},
            {
                "$push": {"comments": comment},
                "$set": {"updated_at": datetime.utcnow()}
            },
            return_document=ReturnDocument.AFTER
        )
        
        if result.modified_count > 0:
            return await self.get_dpr_document(document_id)
        return None


# Global instance for easy import
dpr_db_service = DPRDatabaseService()
