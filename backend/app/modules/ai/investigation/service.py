from app.modules.ai.shared import IntegrationStatus


def integration_status() -> IntegrationStatus:
    return IntegrationStatus(
        key="investigation",
        title="AI Investigation Agent",
        description="Reserve a workspace for complaint investigations, supporting evidence, and reports for human review.",
        reserved_sections=("Investigation queue", "Evidence", "Investigation reports"),
    )
