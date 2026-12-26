from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="AssurQuote",
    description="Insurance quotation demonstration API",
    version="1.0.0"
)

class QuoteRequest(BaseModel):
    age: int = Field(ge=18, le=100)
    vehicle_value: float = Field(gt=0)

@app.get("/")
def home():
    return {"application": "AssurQuote", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/quote")
def calculate_quote(data: QuoteRequest):
    rate = 0.05 if data.age < 25 else 0.03
    return {
        "annual_premium": round(data.vehicle_value * rate, 2),
        "currency": "TND"
    }
