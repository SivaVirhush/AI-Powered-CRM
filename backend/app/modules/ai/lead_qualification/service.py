from app.modules.ai.shared import IntegrationStatus


def integration_status() -> IntegrationStatus:
    return IntegrationStatus(
        key="lead-qualification",
        title="AI Lead Qualification & Nurturing",
        description="Reserve a workspace for assessing buying intent and reviewing suggested lead follow-ups.",
        reserved_sections=("Lead scores", "Recommendations", "Nurturing activity"),
    )
