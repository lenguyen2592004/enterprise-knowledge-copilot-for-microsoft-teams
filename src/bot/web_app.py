"""Web application using FastAPI for bot endpoint."""
import logging
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.config import settings
from src.bot.bot_adapter import get_bot_adapter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise Knowledge Copilot API",
)

# Bot adapter
bot_adapter = get_bot_adapter()


class MessageRequest(BaseModel):
    """Request model for chat messages."""
    text: str
    user_id: Optional[str] = "anonymous"
    conversation_id: Optional[str] = "default"


class MessageResponse(BaseModel):
    """Response model for chat messages."""
    answer: str
    sources: list
    metadata: dict


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/health")
async def health():
    """Health check."""
    return {"status": "healthy"}


@app.post("/api/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    """Main chat endpoint."""
    try:
        # Check for commands
        if request.text.startswith("/"):
            parts = request.text.split()
            command = parts[0]
            args = parts[1:] if len(parts) > 1 else []
            result = await bot_adapter.handle_command(command, args)
            return MessageResponse(
                answer=result["text"],
                sources=[],
                metadata=result.get("metadata", {}),
            )
        
        # Process normal message
        result = await bot_adapter.process_message(
            text=request.text,
            user_id=request.user_id,
            conversation_id=request.conversation_id,
        )
        
        return MessageResponse(
            answer=result["text"],
            sources=result.get("attachments", []),
            metadata=result.get("metadata", {}),
        )
    
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/messages")
async def bot_framework_messages(request: Request):
    """Bot Framework compatible endpoint."""
    try:
        body = await request.json()
        
        # Extract message from Bot Framework format
        if body.get("type") == "message":
            text = body.get("text", "")
            user_id = body.get("from", {}).get("id", "anonymous")
            conversation_id = body.get("conversation", {}).get("id", "default")
            
            result = await bot_adapter.process_message(
                text=text,
                user_id=user_id,
                conversation_id=conversation_id,
            )
            
            # Return Bot Framework format
            return {
                "type": "message",
                "text": result["text"],
                "attachments": result.get("attachments", []),
            }
        
        return {"type": "ok"}
    
    except Exception as e:
        logger.error(f"Error in bot framework endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def stats():
    """Get engine statistics."""
    return bot_adapter.rag_engine.get_stats()


@app.post("/api/reset")
async def reset():
    """Reset conversation memory."""
    bot_adapter.rag_engine.clear_memory()
    return {"status": "reset"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
