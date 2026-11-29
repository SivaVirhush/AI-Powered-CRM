import os
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import passwords
from app.database.session import engine
from app.main import app
from app.modules.employees.models import User


PASSWORD = "test-only-password"
PEOPLE = {
    "admin": ("Avery Admin", "admin@example.com", "admin"),
    "sales": ("Maya Seller", "maya@example.com", "sales"),
    "other_sales": ("Alex Seller", "alex@example.com", "sales"),
    "support": ("Jordan Support", "jordan@example.com", "support"),
    "other_support": ("Sam Support", "sam@example.com", "support"),
}


@pytest.fixture(scope="session")
def password_hash():
    return passwords.hash(PASSWORD)


@pytest.fixture
def client(tmp_path, monkeypatch, password_hash):
    postgres = os.getenv("CRM_TEST_DATABASE_URL")
    schema = f"crm_test_{uuid4().hex}"
    if postgres:
        controller = create_engine(postgres)
        with controller.begin() as connection:
            connection.execute(text(f"CREATE SCHEMA {schema}"))
        url = make_url(postgres).update_query_dict({"options": f"-csearch_path={schema}"})
        database_url = url.render_as_string(hide_password=False)
    else:
        database_url = f"sqlite:///{(tmp_path / 'crm.sqlite3').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", "test-only-secret-for-the-crm-test-suite")
    settings.cache_clear()
    engine.cache_clear()
    try:
        command.upgrade(Config("alembic.ini"), "head")
        with Session(engine()) as db:
            db.add_all(User(name=name, email=email, role=role, password_hash=password_hash)
                       for name, email, role in PEOPLE.values())
            db.commit()
        with TestClient(app) as test_client:
            yield test_client
    finally:
        engine().dispose()
        engine.cache_clear()
        settings.cache_clear()
        if postgres:
            with controller.begin() as connection:
                connection.execute(text(f"DROP SCHEMA {schema} CASCADE"))
            controller.dispose()


@pytest.fixture
def login(client):
    def sign_in(role):
        response = client.post("/api/auth/token", data={"username": PEOPLE[role][1], "password": PASSWORD})
        assert response.status_code == 200, response.text
        return {"Authorization": "Bearer " + response.json()["access_token"]}
    return sign_in
