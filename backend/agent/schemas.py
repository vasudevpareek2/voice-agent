from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum


class AgentState(BaseModel):
    """Represents the current state of the conversation"""
    destination: Optional[str] = None
    travel_dates: Optional[str] = None
    travellers: Optional[int] = None
    budget: Optional[str] = None
    trip_type: Optional[str] = None
    confirmed: bool = False
    conversation_complete: bool = False


class ExtractedInfo(BaseModel):
    """Information extracted from customer response"""
    destination: Optional[str] = None
    travel_dates: Optional[str] = None
    travellers: Optional[int] = None
    budget: Optional[str] = None
    trip_type: Optional[str] = None


class LLMResponse(BaseModel):
    """Structured response from LLM"""
    extracted: ExtractedInfo
    missing_fields: List[str] = Field(default_factory=list)
    next_question: str = ""
    response: str = ""
    conversation_complete: bool = False


class MessageType(str, Enum):
    """WebSocket message types"""
    USER_TRANSCRIPT = "user_transcript"
    ASSISTANT_RESPONSE = "assistant_response"
    STATE_UPDATE = "state_update"
    AUDIO_CHUNK = "audio_chunk"
    ERROR = "error"
    STATUS = "status"


class WebSocketMessage(BaseModel):
    """Base WebSocket message structure"""
    type: MessageType
    data: Dict[str, Any] = Field(default_factory=dict)


class UserTranscriptMessage(WebSocketMessage):
    """Message containing user speech transcription"""
    type: MessageType = MessageType.USER_TRANSCRIPT
    data: Dict[str, Any] = Field(default_factory=lambda: {"text": ""})


class AssistantResponseMessage(WebSocketMessage):
    """Message containing AI response"""
    type: MessageType = MessageType.ASSISTANT_RESPONSE
    data: Dict[str, Any] = Field(default_factory=lambda: {"text": ""})


class StateUpdateMessage(WebSocketMessage):
    """Message containing updated agent state"""
    type: MessageType = MessageType.STATE_UPDATE
    data: Dict[str, Any] = Field(default_factory=lambda: {"state": {}})


class AudioChunkMessage(WebSocketMessage):
    """Message containing audio chunk for playback"""
    type: MessageType = MessageType.AUDIO_CHUNK
    data: Dict[str, Any] = Field(default_factory=lambda: {"audio": "", "format": "wav"})


class ErrorMessage(WebSocketMessage):
    """Message containing error information"""
    type: MessageType = MessageType.ERROR
    data: Dict[str, Any] = Field(default_factory=lambda: {"message": ""})


class StatusMessage(WebSocketMessage):
    """Message containing status update"""
    type: MessageType = MessageType.STATUS
    data: Dict[str, Any] = Field(default_factory=lambda: {"status": "idle"})
