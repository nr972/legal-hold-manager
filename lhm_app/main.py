import os
import signal
import threading
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from lhm_app.auth import require_admin
from lhm_app.config import settings
from lhm_app.database import Base, engine
from lhm_app.models.user import User


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description="Litigation hold management tool for creating, issuing, tracking, and managing legal holds",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", f"http://localhost:{settings.frontend_port}"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import models so they register with Base
import lhm_app.models  # noqa: F401, E402

# Include routers
from lhm_app.routers import (  # noqa: E402
    acknowledgments,
    audit,
    auth,
    custodians,
    dashboard,
    holds,
    hold_notices,
    reminders,
    simulated_emails,
)

app.include_router(auth.router)
app.include_router(holds.router)
app.include_router(custodians.router)
app.include_router(hold_notices.router)
app.include_router(acknowledgments.router)
app.include_router(audit.router)
app.include_router(dashboard.router)
app.include_router(reminders.router)
app.include_router(simulated_emails.router)


@app.get("/health")
def health_check():
    return {"status": "healthy", "app": settings.app_name}


@app.post("/api/v1/shutdown")
def shutdown(admin: User = Depends(require_admin)):
    """Gracefully shut down the application. Sends SIGTERM to the process group
    after a short delay so the HTTP response is returned first."""

    def _delayed_shutdown():
        import time
        time.sleep(0.5)
        # Send SIGTERM to the entire process group so start.sh's trap fires
        os.kill(os.getpid(), signal.SIGTERM)

    threading.Thread(target=_delayed_shutdown, daemon=True).start()
    return {"status": "shutting_down"}
