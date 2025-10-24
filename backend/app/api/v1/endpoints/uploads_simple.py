from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import HTMLResponse
from app.services.file_service import FileService
from app.services.pdf_service import PDFService
from app.core.config import settings
from app.api.services import get_file_service, get_pdf_service

router = APIRouter()


@router.get("/upload-simple")
async def upload_simple_info():
    """
    GET endpoint to provide information about the upload functionality
    and a simple test interface.
    """
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>DPR File Upload Test</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            .container { background: #f5f5f5; padding: 20px; border-radius: 8px; }
            .endpoint { background: #e3f2fd; padding: 15px; border-radius: 5px; margin: 10px 0; }
            .method { color: #1976d2; font-weight: bold; }
            .upload-form { background: white; padding: 20px; border-radius: 5px; margin-top: 20px; }
            input[type="file"] { margin: 10px 0; }
            button { background: #1976d2; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
            button:hover { background: #1565c0; }
            .result { margin-top: 20px; padding: 15px; border-radius: 5px; }
            .success { background: #e8f5e8; color: #2e7d32; }
            .error { background: #ffebee; color: #c62828; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 DPR Quality Assessment System</h1>
            <h2>📄 File Upload API</h2>
            
            <div class="endpoint">
                <h3>API Endpoint Information:</h3>
                <p><span class="method">POST</span> /api/v1/dpr/upload-simple</p>
                <p><strong>Purpose:</strong> Upload and process DPR documents (PDF, DOC, DOCX, TXT)</p>
                <p><strong>Max File Size:</strong> 50MB</p>
                <p><strong>Supported Formats:</strong> .pdf, .doc, .docx, .txt</p>
            </div>
            
            <div class="upload-form">
                <h3>🧪 Test File Upload</h3>
                <form id="uploadForm" enctype="multipart/form-data">
                    <p>Select a file to upload:</p>
                    <input type="file" id="fileInput" name="file" accept=".pdf,.doc,.docx,.txt" required>
                    <br><br>
                    <button type="submit">Upload File</button>
                </form>
                
                <div id="result"></div>
            </div>
            
            <div class="endpoint">
                <h3>📋 How to use with curl:</h3>
                <pre>curl -X POST "http://localhost:8000/api/v1/dpr/upload-simple" \\
     -F "file=@your-document.pdf"</pre>
            </div>
            
            <div class="endpoint">
                <h3>🐍 How to use with Python:</h3>
                <pre>import requests

files = {'file': ('document.pdf', open('document.pdf', 'rb'), 'application/pdf')}
response = requests.post('http://localhost:8000/api/v1/dpr/upload-simple', files=files)
print(response.json())</pre>
            </div>
        </div>
        
        <script>
            document.getElementById('uploadForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const fileInput = document.getElementById('fileInput');
                const resultDiv = document.getElementById('result');
                
                if (!fileInput.files[0]) {
                    resultDiv.innerHTML = '<div class="error">Please select a file first!</div>';
                    return;
                }
                
                const formData = new FormData();
                formData.append('file', fileInput.files[0]);
                
                try {
                    resultDiv.innerHTML = '<div>⏳ Uploading...</div>';
                    
                    const response = await fetch('/api/v1/dpr/upload-simple', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const result = await response.json();
                    
                    if (response.ok) {
                        let extractedInfo = '';
                        if (result.extracted && Object.keys(result.extracted).length > 0) {
                            const tablesCount = (result.extracted.tables && Array.isArray(result.extracted.tables)) ? result.extracted.tables.length : 0;
                            const tableEngine = result.extracted.table_extraction_method || 'n/a';
                            extractedInfo = `
                                <h4>📑 PDF Information:</h4>
                                <p>Pages: ${result.extracted.page_count || 0}</p>
                                <p>Text Preview: ${result.extracted.text_preview ? result.extracted.text_preview.substring(0, 100) + '...' : 'No text extracted'}</p>
                                <p>Tables Detected: ${tablesCount} (engine: ${tableEngine})</p>
                            `;
                        }
                        
                        resultDiv.innerHTML = `
                            <div class="success">
                                <h4>✅ Upload Successful!</h4>
                                <p><strong>File:</strong> ${result.file_name}</p>
                                <p><strong>Size:</strong> ${result.file_size} bytes</p>
                                <p><strong>Message:</strong> ${result.message}</p>
                                ${extractedInfo}
                            </div>
                        `;
                    } else {
                        resultDiv.innerHTML = `<div class="error">❌ Error: ${result.detail}</div>`;
                    }
                } catch (error) {
                    resultDiv.innerHTML = `<div class="error">❌ Network Error: ${error.message}</div>`;
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@router.post("/upload-simple")
async def upload_simple(
    file: UploadFile = File(...),
    file_service: FileService = Depends(get_file_service),
    pdf_service: PDFService = Depends(get_pdf_service)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    # Read to compute size
    content = await file.read()
    size = len(content)
    await file.seek(0)
    
    # Check for empty files explicitly
    if size == 0:
        raise HTTPException(status_code=400, detail="Empty file. Please upload a file with content")
    
    # Use combined validation
    is_valid, error_message = file_service.validate_file(file.filename, size)
    if not is_valid:
        status_code = 413 if "large" in error_message else 400
        raise HTTPException(status_code=status_code, detail=error_message)

    # Save file
    saved_path = await file_service.save_uploaded_file(file, user_id="test")

    # Extract basic info for PDFs
    extracted = {}
    if file.filename.lower().endswith(".pdf"):
        try:
            extracted = await pdf_service.extract_full_info(saved_path)
        except Exception:
            extracted = await pdf_service.extract_basic_info(saved_path)

    return {
        "message": "uploaded",
        "file_name": file.filename,
        "file_size": size,
        "saved_path": saved_path,
        "extracted": extracted,
    }
