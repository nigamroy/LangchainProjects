from schema import FeedbackAnalysis


sample = FeedbackAnalysis(
    category ="product_quality",
    sentiment="negative",
    urgency="high",
    summary="The product is not good.",
    suggested_action="The product should be improved."
)

print(sample)
print(sample.category)