from typing import Literal
from pydantic import BaseModel, Field 

class FeedbackAnalysis(BaseModel):
    category: Literal[
        "product_quality",
        "packaging",
        "delivery",
        "customer_service",
        "pricing",
        "other",
        
        
    ] = Field(description="The primary issue discussed in the feedback.")

    sentiment: Literal[
        "positive",
        "negative",
        "neutral",
        "mixed"
    ] = Field(description="The sentiment expressed in the feedback.")

    urgency: Literal[
    "high",
    "medium",
    "low"
     ] = Field(description="The urgency of the feedback.")

    summary: str = Field(description="The summary of the feedback.")

    suggested_action: str = Field(description="The suggested action to be taken for the feedback.")

   

    