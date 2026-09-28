import logging
import json
import base64
import sys
from pathlib import Path
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent import TravelAgent, MessageType, WebSocketMessage, StateUpdateMessage, AssistantResponseMessage, ErrorMessage, StatusMessage
from ai import get_stt, get_tts

logger = logging.getLogger(__name__)


class WebSocketHandler:
    """Handles WebSocket connections for voice agent"""
    
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.agent = TravelAgent()
        self.stt = get_stt()
        self.tts = get_tts()
        self.is_speaking = False
    
    async def connect(self):
        """Accept WebSocket connection"""
        await self.websocket.accept()
        logger.info("WebSocket connection established")
    
    async def send_message(self, message: WebSocketMessage):
        """Send a message to the client"""
        try:
            await self.websocket.send_json(message.model_dump())
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    async def send_status(self, status: str):
        """Send status update to client"""
        message = StatusMessage(data={"status": status})
        await self.send_message(message)
    
    async def send_error(self, error_message: str):
        """Send error message to client"""
        message = ErrorMessage(data={"message": error_message})
        await self.send_message(message)
    
    async def send_state_update(self):
        """Send current state to client"""
        state = self.agent.get_current_state()
        message = StateUpdateMessage(data={"state": state.model_dump()})
        await self.send_message(message)
    
    async def send_assistant_response(self, text: str):
        """Send assistant response to client"""
        message = AssistantResponseMessage(data={"text": text})
        await self.send_message(message)
    
    async def send_audio(self, audio_bytes: bytes):
        """Send audio data to client"""
        # Encode audio as base64
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        message = {
            "type": "audio_chunk",
            "data": {
                "audio": audio_base64,
                "format": "wav"
            }
        }
        await self.websocket.send_json(message)
    
    async def handle_audio_data(self, audio_data: bytes):
        """Handle incoming audio data from client"""
        try:
            await self.send_status("thinking")
            
            # Transcribe audio
            transcription = self.stt.transcribe(audio_data)
            
            if not transcription or transcription.strip() == "":
                await self.send_status("idle")
                return
            
            # Send transcription to client
            await self.websocket.send_json({
                "type": "user_transcript",
                "data": {"text": transcription}
            })
            
            # Process with agent
            await self.process_transcription(transcription)
            
        except Exception as e:
            logger.error(f"Error handling audio data: {e}")
            await self.send_error(f"Processing error: {str(e)}")
            await self.send_status("idle")
    
    async def process_transcription(self, transcription: str):
        """Process transcription through agent pipeline"""
        try:
            # Send transcription to client (for display)
            await self.websocket.send_json({
                "type": "user_transcript",
                "data": {"text": transcription}
            })
            
            # Process with agent (agent has its own rule-based LLM now)
            response = self.agent.process_user_input(transcription)
            
            # Send state update
            await self.send_state_update()
            
            # Send assistant response
            await self.send_assistant_response(response.response)
            
            # Check if conversation is complete
            if response.conversation_complete:
                await self.send_status("complete")
                # Don't return immediately - let the TTS finish first
                # The conversation will end naturally
            
            # Generate speech
            await self.send_status("speaking")
            self.is_speaking = True
            
            try:
                # TTS now returns text for browser-based TTS
                tts_output = self.tts.synthesize(response.response)
                # Send as text for browser to convert to speech
                await self.websocket.send_json({
                    "type": "tts_text",
                    "data": {
                        "text": tts_output
                    }
                })
            except Exception as e:
                logger.error(f"TTS error: {e}")
                await self.send_error("Speech generation failed")
            
            self.is_speaking = False
            await self.send_status("listening")
            
        except Exception as e:
            logger.error(f"Error processing transcription: {e}")
            await self.send_error(f"Processing error: {str(e)}")
            await self.send_status("idle")
    
    async def handle_start_call(self):
        """Handle start call command"""
        try:
            logger.info("Starting call")
            
            # Reset agent to clear previous state
            self.agent.reset()
            logger.info("Agent state reset")
            
            # Send initial greeting
            greeting = self.agent.get_initial_greeting()
            await self.send_assistant_response(greeting)
            
            # Send state update to show all fields as pending
            await self.send_state_update()
            
            # Generate speech for greeting (using browser TTS)
            await self.send_status("speaking")
            self.is_speaking = True
            
            try:
                tts_output = self.tts.synthesize(greeting)
                # Send as text for browser to convert to speech
                await self.websocket.send_json({
                    "type": "tts_text",
                    "data": {
                        "text": tts_output
                    }
                })
            except Exception as e:
                logger.error(f"TTS error for greeting: {e}")
                await self.send_error("Speech generation failed")
            
            self.is_speaking = False
            await self.send_status("listening")
            
        except Exception as e:
            logger.error(f"Error starting call: {e}")
            await self.send_error(f"Failed to start call: {str(e)}")
            await self.send_status("idle")
    
    async def handle_end_call(self):
        """Handle end call command"""
        try:
            logger.info("Ending call")
            await self.send_status("idle")
            
            # Reset agent for next call
            self.agent.reset()
            
        except Exception as e:
            logger.error(f"Error ending call: {e}")
    
    async def handle_interrupt(self):
        """Handle user interrupt (stop current speech)"""
        try:
            if self.is_speaking:
                logger.info("User interrupted speech")
                self.is_speaking = False
                await self.send_status("listening")
        except Exception as e:
            logger.error(f"Error handling interrupt: {e}")
    
    async def handle_message(self, message_data: Dict[str, Any]):
        """Handle incoming WebSocket message"""
        try:
            message_type = message_data.get("type")
            data = message_data.get("data", {})
            
            if message_type == "start_call":
                await self.handle_start_call()
            
            elif message_type == "end_call":
                await self.handle_end_call()
            
            elif message_type == "audio_data":
                # Skip audio data for now - using text input only
                logger.info("Audio data received but skipped (using text input)")
                pass
            
            elif message_type == "text_input":
                # Handle text input as fallback for audio issues
                text = data.get("text", "")
                logger.info(f"Received text input: {text}")
                await self.process_transcription(text)
            
            elif message_type == "interrupt":
                await self.handle_interrupt()
            
            else:
                logger.warning(f"Unknown message type: {message_type}")
        
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await self.send_error(f"Message handling error: {str(e)}")
    
    async def disconnect(self):
        """Handle WebSocket disconnection"""
        logger.info("WebSocket connection closed")
        self.agent.reset()
