from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppException
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.routers.tasks import router as tasks_router
from app.routers.users import router as users_router

# app = FastAPI(title="Employee Task Management API")

# @app.get("/health")
# def health_check():
#     return {"status": "healthy"}

def create_app() -> FastAPI:
    app = FastAPI(
        title="Employee Task Management API",
        description=(
            "A learning project demonstrating layered backend architecture."
        ),
        version="1.0.0",
    )

    # Each application instance receives fresh in-memory repositories.
    app.state.user_repository = UserRepository()
    app.state.task_repository = TaskRepository()

    @app.exception_handler(AppException)
    async def handle_app_exception(
        request: Request,
        exc: AppException,
    ):
        from app.core.exceptions import ConflictError, NotFoundError

        if isinstance(exc, NotFoundError):
            status_code = 404
        elif isinstance(exc, ConflictError):
            status_code = 409
        else:
            status_code = 400

        return JSONResponse(
            status_code=status_code,
            content={"detail": exc.message},
        )

    @app.get("/health", tags=["Health"])
    def health_check():
        return {"status": "healthy"}

    app.include_router(users_router)
    app.include_router(tasks_router)

    return app


app = create_app()