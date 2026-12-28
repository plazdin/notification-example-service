import os
import tempfile
from contextlib import contextmanager
from typing import Generator
from unittest.mock import patch

import pytest
from api.deps import auth_user
from db.base_class import Base
from db.deps import get_ro_session, get_session
from fastapi.testclient import TestClient
from helpers.auth_helper import AuthHelper
from main import app
from providers.auth_provider import AuthProvider
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

from tests.integration import TEST_API_TOKEN


@pytest.fixture
def temp_session():
    """
    Session factory for testing with limited connection pool.

    Yields a sessionmaker bound to a file-based SQLite with QueuePool limited to 5
    connections so that concurrent WebSocket tests truly hit the pool limit.
    """
    temp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    temp_db.close()
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{temp_db.name}"

    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=QueuePool,
        pool_size=5,  # this is what makes the pool fail if there's many bad closed sessions
        max_overflow=0,
        pool_timeout=1.0,
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    yield TestingSessionLocal
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    os.unlink(temp_db.name)


@pytest.fixture
def limited_temp_session(temp_session):
    """
    Alias of temp_session for backwards compatibility.
    """
    return temp_session


@pytest.fixture
def authed_client(temp_session):
    session_factory = temp_session

    def override_get_session() -> Generator:
        s = session_factory()
        try:
            yield s
        finally:
            s.close()

    def override_ro_session() -> Generator:
        s = session_factory()
        try:
            yield s
        finally:
            s.close()

    @contextmanager
    def override_ro_ws_session():
        s = session_factory()
        s.flush = lambda: None
        try:
            yield s
        finally:
            s.close()

    # Externals
    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_ro_session] = override_ro_session
    app.dependency_overrides[auth_user] = lambda: {"cognito:username": "550e8400-e29b-41d4-a716-446655440000"}

    with (
        patch("api.external.notification.get_ro_ws_session", override_ro_ws_session),
        patch.object(AuthHelper, "get_uuid_from_token", return_value="550e8400-e29b-41d4-a716-446655440000"),
        patch("api.ws_deps.AuthProvider.get_user_data", return_value={"enabled": True}),
    ):
        client = TestClient(app, headers={"Authorization": TEST_API_TOKEN})
        yield client

    # Clean up
    app.dependency_overrides.pop(get_session, None)
    app.dependency_overrides.pop(get_ro_session, None)
    app.dependency_overrides.pop(auth_user, None)


@pytest.fixture
def super_user() -> dict:
    return {
        "uuid": "5f9b92f0-e4b8-4319-b7fe-f9160f1c4455",
        "username": "johnsmith",
        "name": "John",
        "last_name": "Smith",
        "country_phoneCode": "+54",
        "phone_number": "1112341234",
        "email": "jhonsmith@mail.com",
        "enabled": True,
        "last_login": "2025-02-20T13:36:55",
        "created_at": "2025-02-19T19:25:08",
        "updated_at": "2025-02-20T13:36:55",
        "role_template": {
            "id": 1,
            "name": "superuser",
            "description": "can do everything",
            "enabled": True,
            "permissions": [
                {"id": 1, "name": "create_appointment"},
                {"id": 2, "name": "read_appointment"},
                {"id": 3, "name": "read_customer"},
            ],
            "created_at": "2025-02-19T19:25:08",
        },
    }


@pytest.fixture
def get_user_data_mocks(monkeypatch, super_user: dict):
    """
    Patch intended to be used in tests that requires fetching user data from the
    auth service. This will patch various methods and return the super_user.
    This will end the days where yo had to make multiple patch.object lines..
    """
    patcher = patch.object(AuthProvider, "get_user_data", return_value=super_user)
    patcher2 = patch.object(AuthProvider, "get_user_full_data", return_value=super_user)
    patcher3 = patch.object(AuthHelper, "get_uuid_from_token", return_value=super_user["uuid"])
    patcher4 = patch.object(AuthProvider, "get_users_data", return_value=[super_user])

    patcher.start()
    patcher2.start()
    patcher3.start()
    patcher4.start()
    yield

    patcher.stop()
    patcher2.stop()
    patcher3.stop()
    patcher4.stop()
