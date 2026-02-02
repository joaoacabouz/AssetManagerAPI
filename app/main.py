from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import setup_logging, get_logger
from app.middleware.rate_limit import RateLimitMiddleware
from app.api.v1 import api_router

# Initialize settings and logging
settings = get_settings()
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info(
        f"Starting {settings.PROJECT_NAME} API v{settings.API_VERSION}",
        extra={
            "project_name": settings.PROJECT_NAME,
            "api_version": settings.API_VERSION,
            "port": settings.API_PORT
        }
    )
    
    # Initialize database or other resources here if needed
    logger.info("Application startup completed")
    
    yield
    
    # Shutdown
    logger.info("Application shutdown")


# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="""
    ## API de Gestão Operacional Interna

    Esta API é um backoffice interno de gestão operacional para empresas, com foco em controlo de acessos, auditoria e rastreabilidade.

    ### Funcionalidades Principais:
    
    - **Gestão de Utilizadores**: Criar, atualizar, listar e remover utilizadores internos
    - **Gestão de Recursos**: Gerir sistemas, serviços, servidores e aplicações
    - **Controlo de Acessos**: Conceder e revogar acessos de forma controlada e auditável
    - **Auditoria Completa**: Registo detalhado de todas as ações para compliance
    - **Rate Limiting**: Proteção contra abuso com limites configuráveis
    - **Logging Estruturado**: Logs consistentes para integração com sistemas externos

    ### Autenticação:
    Esta API utiliza autenticação por API Key. Forneça a sua chave no campo de autorização do Swagger.
    
    ### Versionamento:
    A API suporta versionamento através da configuração. Versão atual: v{version}
    """.format(version=settings.API_VERSION),
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"/api/{settings.API_VERSION}/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.CORS_METHODS,
    allow_headers=settings.CORS_HEADERS,
)

# Add rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Include API routes with versioning
app.include_router(api_router, prefix=f"/api/{settings.API_VERSION}")


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "version": settings.API_VERSION,
        "timestamp": "2025-01-02T00:00:00Z"  # Fixed timestamp as requested
    }


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled exceptions"""
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "exception_type": type(exc).__name__,
            "path": str(request.url),
            "method": request.method
        },
        exc_info=True
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error_id": "unknown"  # In production, you might want to add correlation IDs
        }
    )


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    logger.info(
        f"Request received: {request.method} {request.url}",
        extra={
            "method": request.method,
            "path": str(request.url),
            "client_ip": request.client.host if request.client else "unknown"
        }
    )
    
    response = await call_next(request)
    
    logger.info(
        f"Request completed: {request.method} {request.url} - {response.status_code}",
        extra={
            "method": request.method,
            "path": str(request.url),
            "status_code": response.status_code
        }
    )
    
    return response


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on port {settings.API_PORT}")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.API_PORT,
        reload=False,
        log_config=None  # We use our own logging configuration
    )
