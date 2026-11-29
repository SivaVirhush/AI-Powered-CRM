from alembic import context

from app.core.config import settings
from app.database import models
from app.database.base import Base
from app.database.session import engine


def configure(**kwargs):
    context.configure(target_metadata=Base.metadata, compare_type=True, **kwargs)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    configure(url=settings().database_url, literal_binds=True)
else:
    with engine().connect() as connection:
        configure(connection=connection)
