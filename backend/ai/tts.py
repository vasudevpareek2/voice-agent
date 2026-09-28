import logging
import numpy as np
import soundfile as sf
import io
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

logger = logging.getLogger(__name__)


class QwenTTS:
    """Text-to-Speech using a simple implementation for Phase 1 POC"""
    
    def __init__(self):
        self.device = None
        self.sampling_rate = 22050
        logger.info("TTS initialized (placeholder implementation)")
    
    def synthesize(self, text: str) -> str:
        """
        Return text for browser-based TTS (Web Speech API)
        
        Args:
            text: Text to convert to speech
        
        Returns:
            Text string (for browser TTS)
        
        Note: For Phase 1 POC, we return text for browser-based TTS instead of audio
        This avoids model download issues and provides real speech immediately
        """
        try:
            logger.info(f"Preparing text for browser TTS: {text[:50]}...")
            logger.info("Text-based TTS ready (using browser Web Speech API)")
            return text
            
        except Exception as e:
            logger.error(f"TTS preparation error: {e}")
            raise
    
    def _generate_placeholder_audio(self, text: str) -> np.ndarray:
        """
        Generate placeholder audio (beep pattern to indicate AI speech)
        
        This is a temporary implementation. In production, replace with actual TTS.
        """
        # Generate audio based on text length (approximate speaking time)
        duration = min(len(text) * 0.08, 4.0)  # Max 4 seconds
        samples = int(duration * self.sampling_rate)
        
        # Generate a pleasant beep pattern to indicate AI is speaking
        t = np.linspace(0, duration, samples, False)
        
        # Create a pleasant two-tone pattern
        audio = 0.15 * np.sin(2 * np.pi * 880 * t)  # A5 note
        audio += 0.1 * np.sin(2 * np.pi * 1100 * t)  # Add some harmonics
        
        # Apply amplitude envelope for natural sound
        envelope = np.ones_like(t)
        fade_samples = int(0.05 * self.sampling_rate)
        if samples > 2 * fade_samples:
            envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
            envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)
        
        audio *= envelope
        
        return audio.astype(np.float32)
    
    def _audio_to_wav_bytes(self, audio: np.ndarray, sample_rate: int) -> bytes:
        """Convert numpy audio array to WAV bytes"""
        buffer = io.BytesIO()
        sf.write(buffer, audio, sample_rate, format='WAV', subtype='PCM_16')
        buffer.seek(0)
        return buffer.read()
    
    def synthesize_stream(self, text: str):
        """
        Synthesize speech in streaming fashion (generator)
        
        Args:
            text: Text to convert to speech
        
        Yields:
            Audio chunks
        """
        audio_bytes = self.synthesize(text)
        
        chunk_size = 4096
        for i in range(0, len(audio_bytes), chunk_size):
            yield audio_bytes[i:i + chunk_size]


# Global instance
_tts_instance: Optional[QwenTTS] = None


def get_tts() -> QwenTTS:
    """Get or create TTS instance"""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = QwenTTS()
    return _tts_instance
