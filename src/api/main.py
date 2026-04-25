from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn
import uuid
from datetime import datetime
import os

from src.models.chat import ChatRequest, ChatResponse, SystemHealth
from src.services.chat_service import ChatService
from src.services.nlp_service import NLPService
from src.integrations.crm_integration import CRMIntegration
from src.integrations.ticketing_integration import TicketingIntegration
from src.utils.logger import get_logger
from config.settings import settings

logger = get_logger(__name__)

# Global service instances
chat_service: ChatService = None
nlp_service: NLPService = None
crm_integration: CRMIntegration = None
ticketing_integration: TicketingIntegration = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global chat_service, nlp_service, crm_integration, ticketing_integration
    
    logger.info("Starting Azure AI Foundry Chatbot API...")
    
    try:
        # Initialize services
        nlp_service = NLPService()
        chat_service = ChatService(nlp_service)
        crm_integration = CRMIntegration()
        ticketing_integration = TicketingIntegration()
        
        logger.info("All services initialized successfully")
        yield
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise
    finally:
        logger.info("Shutting down Azure AI Foundry Chatbot API...")


# Create FastAPI application
app = FastAPI(
    title="Azure AI Foundry Chatbot API",
    description="Intelligent Customer Support Chatbot",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


@app.get("/", response_model=dict)
async def root():
    """Root endpoint"""
    return {
        "message": "Azure AI Foundry Chatbot API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health", response_model=SystemHealth)
async def health_check():
    """Health check endpoint"""
    try:
        # Check service health
        services_status = {
            "api": "healthy",
            "nlp_service": "healthy" if nlp_service else "unhealthy",
            "crm_integration": "healthy" if crm_integration else "unhealthy",
            "ticketing_integration": "healthy" if ticketing_integration else "unhealthy"
        }
        
        overall_status = "healthy" if all(
            status == "healthy" for status in services_status.values()
        ) else "degraded"
        
        return SystemHealth(
            status=overall_status,
            timestamp=datetime.utcnow(),
            services=services_status,
            response_time_ms=0.0,  # Would be measured in production
            database_connected=True,  # Would check actual connection
            redis_connected=True,    # Would check actual connection
            azure_ai_connected=nlp_service is not None
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service unavailable"
        )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint"""
    try:
        if not chat_service:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Chat service not available"
            )
        
        # Process the chat request
        response = await chat_service.process_message(
            message=request.message,
            session_id=request.session_id,
            user_id=request.user_id,
            context=request.context
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Chat processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat message"
        )


@app.get("/customer/{customer_id}")
async def get_customer(customer_id: str):
    """Retrieve customer information"""
    try:
        if not crm_integration:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="CRM integration not available"
            )
        
        customer_info = await crm_integration.get_customer(customer_id)
        if not customer_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        return customer_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve customer {customer_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve customer information"
        )


@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """Retrieve chat session information"""
    try:
        if not chat_service:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Chat service not available"
            )
        
        session = await chat_service.get_session(session_id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        return session
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve session {session_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve session information"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_debug,
        log_level=settings.log_level.lower()
    )
