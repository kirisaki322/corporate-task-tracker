from fastapi.testclient import TestClient
import pytest

from app.config import TestSettings
from app.database import make_engine
from app.main import create_app
from app.models import Base


@pytest.fixture
def api():
    settings = TestSettings()
    engine = make_engine(settings.database_url)
    app = create_app(settings, engine)
    with TestClient(app) as client:
        # Run setup and teardown in TestClient's event loop.
        async def prepare():
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)

        assert client.portal is not None
        try:
            client.portal.call(prepare)
            yield client
        finally:
            client.portal.call(engine.dispose)


@pytest.fixture
def user_data():
    return {"name": "Анна", "email": "anna@example.com", "password": "example-password"}


@pytest.fixture
def user(api, user_data):
    response = api.post("/users", json=user_data)
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def project(api, user):
    response = api.post("/projects", json={"title": "Проект", "owner_id": user["id"]})
    assert response.status_code == 201
    return response.json()
