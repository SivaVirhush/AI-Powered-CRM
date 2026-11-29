"""Initialize the shared CRM settings row."""

from alembic import op


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "INSERT INTO crm_settings (id, organization_name) VALUES (1, 'AI Powered CRM') "
        "ON CONFLICT (id) DO NOTHING"
    )


def downgrade():
    # Preserve organization settings when reverting past this data migration.
    pass
