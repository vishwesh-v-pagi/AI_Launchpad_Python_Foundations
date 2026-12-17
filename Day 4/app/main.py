from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from app.schema import FeedbackRequest, AnalysisResponse
from app.ai_service import generate_summary


app = FastAPI(
    title="AI Customer Feedback Intelligence API",
    description="Analyse customer feedback using Generative AI",
    version="1.0.0"
)


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def home():
    return {
        "message": "AI Customer Feedback Intelligence API is running"
    }


@app.post("/analyze", response_model=AnalysisResponse)
def analyze_feedback(request: FeedbackRequest):

    try:
        result = generate_summary(request.feedback)

        return AnalysisResponse(
            sentiment=result["sentiment"],
            positive_points=result["positive_points"],
            negative_points=result["negative_points"],
            suggested_improvement=result["suggested_improvement"]
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI analysis failed: {str(error)}"
        )