from fastapi import FastAPI
import analytics

app = FastAPI()

@app.get("/api/locations")
def get_locations():
    return analytics.get_locations()

@app.get("/api/analytics/summary")
def get_summary(
        location_id: int | None = None, 
        start_date: str | None = None, 
        end_date: str | None = None,
    ):
    return analytics.get_summary(
        location_id,
        start_date,
        end_date,
    )

@app.get("/api/analytics/trends")
def get_revenue_trends(
        location_id: int | None = None, 
        start_date: str | None = None, 
        end_date: str | None = None,
    ):
    return analytics.get_revenue_trends(
        location_id,
        start_date,
        end_date,
    )

@app.get("/api/analytics/locations")
def get_location_breakdown(
        location_id: int | None = None, 
        start_date: str | None = None, 
        end_date: str | None = None,
    ):
    return analytics.get_location_breakdown(
        location_id,
        start_date,
        end_date,
    )