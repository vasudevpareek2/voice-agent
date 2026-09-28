import logging
import io
import torch
import whisper
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

logger = logging.getLogger(__name__)


class WhisperSTT:
    """Speech-to-Text using Whisper"""
    
    def __init__(self):
        self.model = None
        self.device = None
        self._load_model()
    
    def _load_model(self):
        """Load Whisper model"""
        try:
            # Determine device
            self.device = config.get_device(config.STT_DEVICE)
            logger.info(f"Loading Whisper model '{config.STT_MODEL}' on device: {self.device}")
            
            # Load model
            self.model = whisper.load_model(config.STT_MODEL, device=self.device)
            logger.info("Whisper model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def transcribe(self, audio_data: bytes, sample_rate: int = 16000) -> str:
        """
        Transcribe audio data to text
        
        Args:
            audio_data: Raw audio bytes
            sample_rate: Sample rate of the audio (default: 16000 for Whisper)
        
        Returns:
            Transcribed text
        """
        try:
            # Convert bytes to numpy array
            import numpy as np
            
            # Audio data comes as WebM bytes, need to decode
            # For Phase 1 POC, we'll use a simpler approach
            # Convert raw bytes assuming they're float32 audio data
            try:
                audio_array = np.frombuffer(audio_data, dtype=np.float32)
            except:
                # If that fails, try int16
                audio_array = np.frombuffer(audio_data, dtype=np.int16)
                audio_array = audio_array.astype(np.float32) / 32768.0
            
            # Ensure array is writable to avoid PyTorch warning
            audio_array = audio_array.copy()
            
            # Reshape if needed (Whisper expects mono audio)
            if len(audio_array.shape) == 1:
                audio_array = audio_array.reshape(-1)
            
            # Check if array is empty
            if len(audio_array) == 0:
                logger.warning("Empty audio array received")
                return ""
            
            # Transcribe
            result = self.model.transcribe(
                audio_array,
                language="en",  # Assume English for now
                fp16=self.device == "cuda"  # Use FP16 on CUDA
            )
            
            transcription = result["text"].strip()
            logger.info(f"Transcription: {transcription}")
            
            return transcription
            
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise
    
    def transcribe_file(self, audio_path: str) -> str:
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Transcribed text
        """
        try:
            result = self.model.transcribe(
                audio_path,
                language="en",
                fp16=self.device == "cuda"
            )
            
            transcription = result["text"].strip()
            logger.info(f"Transcription from file: {transcription}")
            
            return transcription
            
        except Exception as e:
            logger.error(f"File transcription error: {e}")
            raise


# Global instance
_stt_instance: Optional[WhisperSTT] = None


def get_stt() -> WhisperSTT:
    """Get or create STT instance"""
    global _stt_instance
    if _stt_instance is None:
        _stt_instance = WhisperSTT()
    return _stt_instance
