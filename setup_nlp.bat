@echo off
echo ======================================
echo NLP Dependencies Installation Script
echo ======================================
echo.

echo Installing Python NLP packages...
pip install -r nlp_requirements.txt

echo.
echo Downloading and installing spaCy language model...
python -m spacy download en_core_web_sm

echo.
echo Downloading NLTK datasets...
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('vader_lexicon')"

echo.
echo Setting up Hugging Face cache directory...
if not exist "%USERPROFILE%\.cache\huggingface" mkdir "%USERPROFILE%\.cache\huggingface"

echo.
echo Verifying installation...
python check_nlp_dependencies.py

echo.
echo Setup complete!
echo Now you can run the test script with: python test_nlp_endpoints.py
echo.