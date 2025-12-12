import os
import csv
import io
import requests
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

# Setup templates
templates = Jinja2Templates(directory="templates")

# CONFIGURATION
# Replace this with your actual Published CSV link
DEFAULT_SHEET_URL = "https://docs.google.com/spreadsheets/d/e/YOUR_SHEET_ID_HERE/pub?output=csv"
SHEET_URL = os.getenv("SHEET_CSV_URL", DEFAULT_SHEET_URL)

class Bot(BaseModel):
    id: str
    name: str
    category: str
    description: str
    image_url: str
    notebook_link: str
    status: str

def fetch_data() -> List[Bot]:
    """Fetches and parses the CSV data from Google Sheets."""
    try:
        if "YOUR_SHEET_ID" in SHEET_URL:
             # Demo data if URL not set
            return [
                Bot(id="1", name="Demo Bot 1", category="Demo", description="Please configure your Sheet URL in main.py", image_url="", notebook_link="#", status="active"),
                Bot(id="2", name="Demo Bot 2", category="Tips", description="Deploy to Cloud Run to see real data.", image_url="", notebook_link="#", status="active")
            ]

        response = requests.get(SHEET_URL)
        response.raise_for_status()
        
        # Parse CSV
        content = response.content.decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(content))
        
        bots = []
        for row in csv_reader:
            # Clean keys (trim whitespace)
            clean_row = {k.strip(): v for k, v in row.items()}
            
            # Map loosely to model
            bots.append(Bot(
                id=clean_row.get("id", ""),
                name=clean_row.get("name", "Unknown"),
                category=clean_row.get("category", "Uncategorized"),
                description=clean_row.get("description", ""),
                image_url=clean_row.get("image_url", ""),
                notebook_link=clean_row.get("notebook_link", "#"),
                status=clean_row.get("status", "hidden")
            ))
            
        return [b for b in bots if b.status == 'active']
        
    except Exception as e:
        print(f"Error fetching data: {e}")
        return []

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    bots = fetch_data()
    return templates.TemplateResponse("index.html", {"request": request, "bots": bots})

@app.get("/health")
def health_check():
    return {"status": "ok"}
