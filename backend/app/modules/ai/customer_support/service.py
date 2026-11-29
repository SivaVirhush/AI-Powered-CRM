from app.modules.ai.shared import IntegrationStatus


def integration_status() -> IntegrationStatus:
    return IntegrationStatus(
        key="customer-support",
        title="AI Customer Support",
        description="Reserve a workspace for routine queries and customer handoffs that need a support employee.",
        reserved_sections=("Customer queries", "Knowledge sources", "Human handoffs"),
    )
