from app.modules.ai.shared import IntegrationStatus


def integration_status() -> IntegrationStatus:
    return IntegrationStatus(
        key="sentiment-churn",
        title="Customer Sentiment & Churn Analysis",
        description="Reserve a workspace for reviewing customer sentiment, repeated complaints, and signals of churn.",
        reserved_sections=("Sentiment scores", "Churn risk", "Alerts"),
    )
