from functools import lru_cache

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

from app.core.config import settings


@lru_cache
def engine():
    url = settings().database_url
    options = {"connect_args": {"check_same_thread": False}} if url.startswith("sqlite") else {}
    database = create_engine(url, pool_pre_ping=True, **options)
    if database.dialect.name == "sqlite":
        @event.listens_for(database, "connect")
        def enable_foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")
    return database


def get_db():
    with Session(engine(), expire_on_commit=False) as session:
        yield session
