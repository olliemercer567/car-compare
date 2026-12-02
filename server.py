
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List


from query_lifestyle import load_processed_database, filter_by_lifestyle

app = FastAPI(
    title="UK Car Lifestyle Matcher API",
    description="Exposes processed vehicle metrics (Stroller test, ULEZ, etc.) to the frontend."
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CAR_DATABASE = load_processed_database()

@app.get("/api/cars")
def get_cars(
    max_price: Optional[float] = None,
    ulez_exempt: Optional[bool] = False,
    min_stroller: Optional[str] = None
):
    """
    Endpoint for your frontend search and compare filters.
    """
    filtered_results = filter_by_lifestyle(
        listings=CAR_DATABASE,
        max_price=max_price,
        require_ulez_exempt=ulez_exempt,
        min_stroller_grade=min_stroller
    )
    
    return {
        "status": "success",
        "results_count": len(filtered_results),
        "data": filtered_results
    }

@app.get("/api/compare")
def compare_cars(ids: str = Query(..., description="Comma-separated list of vehicle IDs to compare")):
    """
    Endpoint explicitly for the side-by-side comparison screen.
    Example: /api/compare?ids=123,456,789
    """
    id_list = ids.split(",")
    matched_cars = [car for car in CAR_DATABASE if str(car.get("id")) in id_list]
    
    return {
        "status": "success",
        "data": matched_cars
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)