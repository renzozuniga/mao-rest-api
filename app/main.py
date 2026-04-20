from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401 — registers all models with Base.metadata
from app.config import settings
from app.database import Base, engine
from app.routers import auth, categories, orders, products, users

# Create tables on startup (suitable for portfolio/demo; use Alembic for production migrations)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "E-commerce REST API built with **FastAPI** + **PostgreSQL**.\n\n"
        "Features: JWT authentication, role-based access control (Admin / Customer), "
        "product catalogue, order management, and automatic Swagger documentation.\n\n"
        "**Test credentials (demo):**\n"
        "- Admin: `admin@mao.dev` / `Admin1234!`\n"
        "- Customer: `customer@mao.dev` / `Customer1234!`\n\n"
        "Run `python seed.py` to populate the database with demo data."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_prefix = settings.API_V1_STR
app.include_router(auth.router, prefix=_prefix)
app.include_router(users.router, prefix=_prefix)
app.include_router(categories.router, prefix=_prefix)
app.include_router(products.router, prefix=_prefix)
app.include_router(orders.router, prefix=_prefix)


@app.get("/", tags=["Health"])
def health_check():
    """Health check endpoint — confirms the API is running."""
    return {"status": "ok", "version": settings.VERSION, "docs": "/docs"}
