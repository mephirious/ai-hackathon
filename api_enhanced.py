from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Tuple, Optional, Literal
from rag_pipeline_enhanced import EnhancedRAGPipeline
import uvicorn
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="AstanaWalk AI API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag = EnhancedRAGPipeline(csv_path="data/gis.csv")

class QueryRequest(BaseModel):
    query: str
    location_text: Optional[str] = None
    user_location: Optional[Tuple[float, float]] = None
    max_distance_km: float = Field(default=3.0, ge=0.1, le=10.0)
    time_budget_min: Optional[int] = Field(default=None, ge=5, le=480)
    user_context: Optional[Literal["tourist", "local", "with_children", "business"]] = None
    categories: Optional[List[str]] = None

class POIResponse(BaseModel):
    name: str
    lat: float
    lon: float
    distance_km: float
    walk_time_min: float
    description: str
    category: Optional[str] = None
    hours: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    rating: Optional[float] = None

class RecommendationItem(BaseModel):
    poi_name: str
    distance_km: float
    walk_time_min: int
    motivation: str
    plan_of_action: str
    estimated_visit_min: int
    sources: List[str]

class RecommendationResponse(BaseModel):
    recommendations: List[RecommendationItem]
    nearby_poi: List[POIResponse]
    user_location: Tuple[float, float]
    query_confidence: Literal["high", "medium", "low"]

def geocode_location(location_text: str) -> Optional[Tuple[float, float]]:
    """Geocode location text using Geoapify API."""
    api_key = os.getenv("GEOAPIFY_API_KEY")
    if not api_key:
        return None
    
    try:
        url = "https://api.geoapify.com/v1/geocode/search"
        params = {
            "text": f"{location_text}, Астана",
            "apiKey": api_key,
            "limit": 1,
            "lang": "ru"
        }
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("features"):
                lon, lat = data["features"][0]["geometry"]["coordinates"]
                return (lat, lon)
    except Exception:
        pass
    return None

@app.post("/recommend", response_model=RecommendationResponse)
async def get_recommendations(request: QueryRequest):
    try:
        user_location = request.user_location
        
        if not user_location and request.location_text:
            user_location = geocode_location(request.location_text)
            if not user_location:
                raise HTTPException(status_code=400, detail="Не удалось найти местоположение")
        
        if not user_location:
            raise HTTPException(status_code=400, detail="user_location или location_text обязательны")
        
        result = rag.retrieve_and_generate(
            user_location=user_location,
            query=request.query,
            max_distance_km=request.max_distance_km,
            time_budget_min=request.time_budget_min,
            user_context=request.user_context,
            categories=request.categories or []
        )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.0"}

if __name__ == "__main__":
    uvicorn.run("api_enhanced:app", host="127.0.0.1", port=8081, reload=True)

