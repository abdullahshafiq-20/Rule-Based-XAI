@echo off
echo =====================================
echo XAI Job Matching - Streamlit Dashboard
echo =====================================
echo.

echo Checking if demo data exists...
if not exist demo_data.json (
    echo Demo data not found. Generating...
    python demoData.py
    echo.
)

echo Starting Streamlit app...
echo.
echo The dashboard will open in your browser at http://localhost:8501
echo Press Ctrl+C to stop the server
echo.

streamlit run streamlit_app.py

