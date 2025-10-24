"""
Test Document Uploader
======================

This script uploads a test document to the API for analysis.
"""
import requests
import os
import sys
import uuid
from datetime import datetime

# API Configuration
API_BASE_URL = "http://localhost:8000/api/v1"
DOCUMENTS_ENDPOINT = f"{API_BASE_URL}/documents"

# Sample document paths
DEFAULT_SAMPLE_PATH = os.path.join("tests", "data", "sample_dpr.txt")

def upload_document(file_path=None, doc_title=None):
    """Upload a document to the API"""
    
    # Use default sample if no file specified
    if file_path is None:
        file_path = DEFAULT_SAMPLE_PATH
    
    # Generate document title if not provided
    if doc_title is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        doc_title = f"Test Document {timestamp}"
    
    # Check if file exists
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return None
    
    # Prepare file upload
    try:
        with open(file_path, 'rb') as f:
            file_content = f.read()
            
        # Determine file extension
        _, file_extension = os.path.splitext(file_path)
        
        # Prepare multipart form data
        files = {
            'file': (os.path.basename(file_path), file_content)
        }
        
        data = {
            'title': doc_title
        }
        
        # Send request
        print(f"Uploading {file_path} as '{doc_title}'...")
        response = requests.post(DOCUMENTS_ENDPOINT, files=files, data=data)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Document uploaded successfully!")
            print(f"  Document ID: {data.get('document_id')}")
            print(f"  Title: {data.get('title')}")
            return data
        else:
            print(f"✗ Upload failed with status code {response.status_code}")
            print(f"  Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"✗ Upload error: {str(e)}")
        return None

def create_sample_document(output_path=None):
    """Create a sample document for testing"""
    
    if output_path is None:
        # Create directory if it doesn't exist
        os.makedirs("tests/data", exist_ok=True)
        output_path = DEFAULT_SAMPLE_PATH
    
    print(f"Creating sample document at {output_path}...")
    
    sample_text = """# Detailed Project Report: Road Infrastructure Development in Assam

## Executive Summary
This project aims to develop a 45km road infrastructure connecting rural areas in Assam.
The estimated cost is Rs. 75 crore with a timeline of 24 months.

## Introduction
The proposed road will connect 15 villages with the main highway, benefiting approximately 25,000 residents.

## Objectives
1. Improve connectivity for rural communities
2. Reduce travel time by 40%
3. Enable economic development in isolated regions
4. Provide all-weather road access to remote areas

## Scope
The project includes:
- Construction of 45km of two-lane road
- 3 major bridges and 12 culverts
- Roadside drainage systems
- Safety features including signage and barriers

## Methodology
The construction will follow IRC standards using modern techniques:
- Detailed soil testing and geotechnical investigation
- Use of locally sourced materials where possible
- Quality control measures as per MoRTH specifications
- Environmental impact minimization approaches

## Budget
Total Project Cost: Rs. 75 crore
- Land acquisition: Rs. 15 crore
- Construction materials: Rs. 32 crore
- Labor and equipment: Rs. 18 crore
- Contingency: Rs. 10 crore

## Timeline
- Planning and approvals: 3 months
- Land acquisition: 6 months
- Construction phase 1: 8 months
- Construction phase 2: 7 months
- Testing and handover: 2 months

## Risk Assessment
- Potential delays during monsoon season
- Land acquisition challenges in certain sections
- Material supply constraints
- Labor availability during harvest seasons

## Environmental Impact
- Minimal forest clearing required
- Wildlife crossing provisions included
- Water body protection measures in place

## Sustainability
The project incorporates:
- Use of renewable materials where feasible
- Energy-efficient construction equipment
- Low-maintenance design features
- Local workforce training and employment

## Conclusion
This road development project will significantly improve the quality of life for residents
while supporting economic growth in the region. The benefits outweigh the investment costs
with an estimated ROI of 18% over 10 years.

## Recommendations
1. Proceed with immediate approval of funding
2. Establish a dedicated project monitoring committee
3. Involve local community representatives in planning
4. Implement phased construction approach
"""
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(sample_text)
        print(f"✓ Sample document created successfully at {output_path}")
        return output_path
    except Exception as e:
        print(f"✗ Error creating sample document: {str(e)}")
        return None

def main():
    """Main function"""
    print("\n" + "="*40)
    print(" TEST DOCUMENT UPLOADER ")
    print("="*40)
    
    # Check arguments
    if len(sys.argv) > 1:
        # Upload existing file
        file_path = sys.argv[1]
        upload_document(file_path)
    else:
        # Create and upload sample document
        sample_path = create_sample_document()
        if sample_path:
            upload_document(sample_path)
    
    print("\nDone!")

if __name__ == "__main__":
    main()