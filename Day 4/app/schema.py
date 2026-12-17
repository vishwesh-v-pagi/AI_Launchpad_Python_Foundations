from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    feedback: str = Field(
        min_length=3,
        description="Customer feedback to analyse"
    )


class AnalysisResponse(BaseModel):
    sentiment: str
    positive_points: list[str]
    negative_points: list[str]
    suggested_improvement: str