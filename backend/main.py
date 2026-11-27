import logging
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api.websocket import WebSocketHandler
from config import config
from utils import print_system_info

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Print system information on startup
print_system_info()

# Create FastAPI app
app = FastAPI(title="Thrillophilia AI Voice Agent")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")


@app.get("/")
async def root():
    """Root endpoint - serve frontend"""
    from fastapi.responses import FileResponse
    index_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {
        "message": "Thrillophilia AI Voice Agent",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for voice agent communication"""
    handler = WebSocketHandler(websocket)
    await handler.connect()
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            await handler.handle_message(data)
    
    except WebSocketDisconnect:
        logger.info("Client disconnected")
        await handler.disconnect()
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await handler.disconnect()


def main():
    """Run the server"""
    import uvicorn
    
    logger.info(f"Starting server on {config.HOST}:{config.PORT}")
    logger.info(f"Frontend served from: {frontend_path}")
    
    uvicorn.run(
        "backend.main:app",
        host=config.HOST,
        port=config.PORT,
        reload=os.getenv("RELOAD", "true").lower() == "true",  # hot reload for local dev
        log_level="info"
    )


if __name__ == "__main__":
    main()
