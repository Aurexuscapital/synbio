"""
Production FastAPI application with real providers
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import structlog

from core.settings import settings
from routers import t2d, simulations, experiments, webhooks, results

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

app = FastAPI(
    title="SynBio Cloud API (Production)",
    description="Production API for synthetic biology platform with real providers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://web:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "synbio-cloud-api-production",
        "version": "1.0.0",
        "providers": {
            "llm": settings.llm_provider,
            "embedding": settings.embedding_provider,
            "structure": settings.structure_provider,
            "metabolic": settings.metabolic_provider,
            "lab": settings.lab_provider,
            "safety": settings.safety_provider
        }
    }

# Include routers
app.include_router(t2d.router)
app.include_router(simulations.router)
app.include_router(experiments.router)
app.include_router(webhooks.router)
app.include_router(results.router)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting SynBio Cloud Production API", version="1.0.0")
    logger.info("Production API started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down SynBio Cloud Production API")

if __name__ == "__main__":
    uvicorn.run(
        "production_main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
