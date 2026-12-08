from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import Settings
from app.database import make_engine, make_session_factory
from app.routers import projects, tasks, users


def create_app(settings=None, engine=None):
    settings = settings or Settings()
    owns_engine = engine is None
    engine = engine if engine is not None else make_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(app):
        try:
            yield
        finally:
            if owns_engine:
                await engine.dispose()

    app = FastAPI(title="Корпоративный трекер задач", debug=settings.debug, lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, error):
        issues = [{key: issue[key] for key in ("loc", "msg", "type")} for issue in error.errors()]
        return JSONResponse(status_code=422, content={"detail": issues})

    app.state.sessions = make_session_factory(engine)
    for module in (users, projects, tasks):
        app.include_router(module.router)
    return app


app = create_app()
