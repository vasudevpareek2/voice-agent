import os
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from dotenv import load_dotenv
    # Load .env from parent directory (project root)
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(env_path)
except ImportError:
    # If dotenv is not available, use environment variables as-is
    pass

class Config:
    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # STT (Whisper)
    STT_MODEL: str = os.getenv("STT_MODEL", "base")
    STT_DEVICE: Optional[str] = os.getenv("STT_DEVICE", None)  # None = auto-detect
    
    # LLM (Qwen3)
    LLM_MODEL: str = os.getenv("LLM_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
    LLM_BASE_URL: Optional[str] = os.getenv("LLM_BASE_URL", None)
    LLM_API_KEY: Optional[str] = os.getenv("LLM_API_KEY", None)
    LLM_DEVICE: Optional[str] = os.getenv("LLM_DEVICE", None)  # None = auto-detect
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "512"))
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    
    # TTS (Qwen3-TTS)
    TTS_MODEL: str = os.getenv("TTS_MODEL", "Qwen/Qwen2-Audio")
    TTS_DEVICE: Optional[str] = os.getenv("TTS_DEVICE", None)  # None = auto-detect
    
    @staticmethod
    def get_device(preferred: Optional[str] = None) -> str:
        """Auto-detect available device (CUDA/CPU)"""
        if preferred:
            return preferred
        
        try:
            import torch
            if torch.cuda.is_available():
                return "cuda"
        except ImportError:
            pass
        
        return "cpu"

config = Config()
