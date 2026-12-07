from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.core.config import get_settings
from app.api.farms import router as farm_router
from app.api.farm_members import router as farm_members_router
from app.api.farm_invitations import router as farm_invitations_router
from app.api.fields import router as fields_router
from app.api.crops import router as crops_router
from app.api.farm_activities import router as farm_activities_router
from app.api.inventory import router as inventory_router
from app.api.livestock import router as livestock_router
from app.api.financial_transactions import router as financial_transactions_router
from app.api.farm_layouts import router as farm_layouts_router
from app.api.irrigation_records import router as irrigation_records_router
from app.api.reports import router as reports_router
from app.core.version import APP_VERSION

settings = get_settings()


app = FastAPI(
    title=settings.app_name,
    description="Farm Management System API",
    version=APP_VERSION,
)


# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
# Allows the Next.js frontend to communicate with the FastAPI backend
# during development.
#
# Frontend:
#   http://localhost:3000
#
# Backend:
#   http://127.0.0.1:8000,
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
         # Highly recommended: Add your local loopback address as well
        "http://127.0.0.1:3000",
        "https://farm-management-system-swart-six.vercel.app",
        "https://2813c629-3000.uks1.devtunnels.ms",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(farm_router)
app.include_router(farm_members_router)
app.include_router(farm_invitations_router)
app.include_router(fields_router)
app.include_router(crops_router)
app.include_router(farm_activities_router)
app.include_router(inventory_router)
app.include_router(livestock_router)
app.include_router(financial_transactions_router)
app.include_router(farm_layouts_router)
app.include_router(irrigation_records_router)
app.include_router(reports_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Return the health status of the API."""

    return {
        "status": "healthy",
        "service": "agricore-api",
        "version": APP_VERSION,
    }