@echo off
echo Starting Mineral News Monitor...
echo.
echo Make sure you have installed the requirements:
echo pip install -r requirements.txt
echo python -m spacy download en_core_web_sm
echo.
echo Starting Streamlit application...
streamlit run app.py
pause
