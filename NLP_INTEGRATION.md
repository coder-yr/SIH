# NLP Integration for DPR Assessment System

This directory contains the NLP integration for the DPR Assessment System. The NLP service provides document analysis, risk assessment, compliance checking, and report generation capabilities.

## Overview

The NLP integration includes:

1. **NLP Service** (`app/services/nlp_service.py`): Core service for text analysis
   - Document structure analysis
   - Entity extraction
   - Keyword identification
   - Sentiment analysis
   - Topic detection
   - Section detection
   - Risk assessment
   - Technical feasibility evaluation
   - Financial viability analysis

2. **API Endpoint Integration**:
   - Risk Prediction (`app/api/v1/endpoints/risk_prediction.py`)
   - Compliance Checking (`app/api/v1/endpoints/compliance.py`)
   - Report Generation (`app/api/v1/endpoints/reports.py`)

## Installation

To set up the NLP dependencies:

### Windows
```bash
# Run the setup script
setup_nlp.bat
```

### Linux/macOS
```bash
# Make the script executable
chmod +x setup_nlp.sh

# Run the setup script
./setup_nlp.sh
```

## Testing the NLP Integration

1. **Check Dependencies**:
   ```bash
   python check_nlp_dependencies.py
   ```

2. **Upload Test Document**:
   ```bash
   python upload_test_document.py
   ```
   
3. **Test the API Endpoints**:
   ```bash
   # Test all endpoints
   python test_nlp_endpoints.py
   
   # Test specific endpoint
   python test_nlp_endpoints.py risk
   python test_nlp_endpoints.py compliance
   python test_nlp_endpoints.py report
   ```

## NLP Components

### Libraries Used

- **spaCy**: For NER, linguistic features, and pattern matching
- **NLTK**: For text preprocessing, sentiment analysis
- **Transformers**: For advanced NLP tasks like summarization and zero-shot classification

### Key Features

- **Document Analysis**: Extraction of key sections, entities, and themes
- **Risk Assessment**: Identification of risk factors and mitigation strategies
- **Compliance Checking**: Validation against regulatory requirements
- **Report Generation**: Automatic summarization and insight extraction

## Customization

The NLP service includes domain-specific patterns for DPR analysis:

- **Project Sections**: Predefined list of common DPR document sections
- **Financial Patterns**: Patterns to identify financial information
- **Technical Patterns**: Patterns to identify technical specifications
- **Risk Patterns**: Patterns to identify risk factors

## Error Handling

The NLP service includes robust error handling:

- Graceful degradation when NLP models fail to load
- Fallback to manual data when text analysis fails
- Detailed logging for diagnostics

## Performance Considerations

- Text processing is limited to 100,000 characters to avoid memory issues
- Long texts are split into smaller chunks for summarization
- Models are loaded only when needed

## Future Improvements

- Add support for Assamese and Hindi text analysis
- Implement domain-specific fine-tuning for DPR documents
- Enhance entity recognition for infrastructure projects
- Add more sophisticated risk prediction models