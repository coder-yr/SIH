// MongoDB initialization script for DPR Assessment System
db = db.getSiblingDB('dpr_documents');

// Create application user
db.createUser({
  user: 'dpr_app_user',
  pwd: 'secure_app_password_123',
  roles: [
    {
      role: 'readWrite',
      db: 'dpr_documents'
    }
  ]
});

// Create collections with validation schemas
db.createCollection('users', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["email", "username", "full_name", "hashed_password", "role"],
      properties: {
        email: {
          bsonType: "string",
          pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
          description: "must be a valid email address"
        },
        username: {
          bsonType: "string",
          minLength: 3,
          maxLength: 50,
          description: "must be a string between 3-50 characters"
        },
        full_name: {
          bsonType: "string",
          minLength: 2,
          maxLength: 100,
          description: "must be a string between 2-100 characters"
        },
        hashed_password: {
          bsonType: "string",
          description: "must be a hashed password string"
        },
        role: {
          bsonType: "string",
          enum: ["user", "analyst", "admin"],
          description: "must be one of: user, analyst, admin"
        },
        is_active: {
          bsonType: "bool",
          description: "must be a boolean value"
        },
        department: {
          bsonType: ["string", "null"],
          description: "optional department string"
        }
      }
    }
  }
});

db.createCollection('dpr_documents', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["title", "file_name", "file_path", "file_size", "project_type", "state", "uploaded_by"],
      properties: {
        title: {
          bsonType: "string",
          minLength: 5,
          maxLength: 200,
          description: "must be a string between 5-200 characters"
        },
        project_type: {
          bsonType: "string",
          enum: ["road", "healthcare", "tourism", "education", "infrastructure", "agriculture", "other"],
          description: "must be a valid project type"
        },
        state: {
          bsonType: "string",
          enum: ["Arunachal Pradesh", "Assam", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Sikkim", "Tripura"],
          description: "must be a valid northeastern state"
        },
        status: {
          bsonType: "string",
          enum: ["uploaded", "processing", "analyzed", "approved", "rejected"],
          description: "must be a valid status"
        },
        priority: {
          bsonType: "string",
          enum: ["low", "medium", "high", "urgent"],
          description: "must be a valid priority level"
        },
        estimated_cost: {
          bsonType: ["number", "null"],
          minimum: 0,
          description: "must be a non-negative number if provided"
        }
      }
    }
  }
});

db.createCollection('dpr_analysis', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["document_id", "completeness_score", "technical_feasibility_score", "compliance_score", "overall_score"],
      properties: {
        completeness_score: {
          bsonType: "number",
          minimum: 0,
          maximum: 100,
          description: "must be a number between 0-100"
        },
        technical_feasibility_score: {
          bsonType: "number",
          minimum: 0,
          maximum: 100,
          description: "must be a number between 0-100"
        },
        compliance_score: {
          bsonType: "number",
          minimum: 0,
          maximum: 100,
          description: "must be a number between 0-100"
        },
        overall_score: {
          bsonType: "number",
          minimum: 0,
          maximum: 100,
          description: "must be a number between 0-100"
        }
      }
    }
  }
});

db.createCollection('risk_assessments', {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["document_id", "cost_overrun_risk", "timeline_delay_risk", "environmental_risk", "overall_risk_score"],
      properties: {
        risk_category: {
          bsonType: "string",
          enum: ["low", "medium", "high", "critical"],
          description: "must be a valid risk category"
        }
      }
    }
  }
});

// Create indexes for better performance
db.users.createIndex({ "email": 1 }, { unique: true });
db.users.createIndex({ "username": 1 }, { unique: true });

db.dpr_documents.createIndex({ "uploaded_by": 1 });
db.dpr_documents.createIndex({ "status": 1 });
db.dpr_documents.createIndex({ "project_type": 1 });
db.dpr_documents.createIndex({ "state": 1 });
db.dpr_documents.createIndex({ "created_at": -1 });

db.dpr_analysis.createIndex({ "document_id": 1 }, { unique: true });
db.dpr_analysis.createIndex({ "overall_score": -1 });

db.risk_assessments.createIndex({ "document_id": 1 });
db.risk_assessments.createIndex({ "overall_risk_score": -1 });

print("MongoDB initialization completed successfully!");
print("Database: dpr_documents");
print("Collections created: users, dpr_documents, dpr_analysis, risk_assessments");
print("Indexes created for optimal performance");