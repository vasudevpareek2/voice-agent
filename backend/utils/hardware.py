import logging
import torch
import platform
import psutil
import sys
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

logger = logging.getLogger(__name__)


class HardwareDetector:
    """Detects system hardware capabilities"""
    
    @staticmethod
    def detect_gpu() -> Dict[str, Any]:
        """Detect GPU information"""
        gpu_info = {
            "available": False,
            "device": "cpu",
            "device_name": None,
            "memory_total": None,
            "memory_free": None
        }
        
        try:
            if torch.cuda.is_available():
                gpu_info["available"] = True
                gpu_info["device"] = "cuda"
                gpu_info["device_name"] = torch.cuda.get_device_name(0)
                gpu_info["memory_total"] = torch.cuda.get_device_properties(0).total_memory
                gpu_info["memory_free"] = torch.cuda.mem_get_info()[0]
                
                logger.info(f"GPU detected: {gpu_info['device_name']}")
                logger.info(f"GPU Memory: {gpu_info['memory_total'] / 1024**3:.2f} GB total, {gpu_info['memory_free'] / 1024**3:.2f} GB free")
            else:
                logger.info("No CUDA-capable GPU detected, using CPU")
        
        except Exception as e:
            logger.error(f"Error detecting GPU: {e}")
        
        return gpu_info
    
    @staticmethod
    def detect_cpu() -> Dict[str, Any]:
        """Detect CPU information"""
        cpu_info = {
            "processor": platform.processor(),
            "cores": psutil.cpu_count(logical=False),
            "threads": psutil.cpu_count(logical=True),
            "frequency": psutil.cpu_freq().current if psutil.cpu_freq() else None
        }
        
        logger.info(f"CPU: {cpu_info['processor']}")
        logger.info(f"Cores: {cpu_info['cores']} physical, {cpu_info['threads']} logical")
        
        return cpu_info
    
    @staticmethod
    def detect_memory() -> Dict[str, Any]:
        """Detect system memory information"""
        memory = psutil.virtual_memory()
        memory_info = {
            "total": memory.total,
            "available": memory.available,
            "percent": memory.percent
        }
        
        logger.info(f"System Memory: {memory_info['total'] / 1024**3:.2f} GB total, {memory_info['available'] / 1024**3:.2f} GB available ({memory_info['percent']:.1f}% used)")
        
        return memory_info
    
    @staticmethod
    def detect_system() -> Dict[str, Any]:
        """Detect overall system information"""
        system_info = {
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "gpu": HardwareDetector.detect_gpu(),
            "cpu": HardwareDetector.detect_cpu(),
            "memory": HardwareDetector.detect_memory()
        }
        
        return system_info
    
    @staticmethod
    def check_requirements() -> Dict[str, bool]:
        """Check if system meets minimum requirements"""
        requirements = {
            "gpu_available": torch.cuda.is_available(),
            "min_memory_gb": psutil.virtual_memory().total / 1024**3 >= 8,  # Minimum 8GB RAM
            "min_cores": psutil.cpu_count(logical=False) >= 2  # Minimum 2 CPU cores
        }
        
        logger.info("System requirements check:")
        for req, met in requirements.items():
            status = "✓" if met else "✗"
            logger.info(f"  {status} {req}: {met}")
        
        return requirements
    
    @staticmethod
    def recommend_config() -> Dict[str, str]:
        """Recommend configuration based on hardware"""
        gpu_info = HardwareDetector.detect_gpu()
        memory_info = HardwareDetector.detect_memory()
        
        recommendations = {
            "stt_model": "base",
            "llm_model": "Qwen/Qwen2.5-3B-Instruct",
            "llm_device": "cpu",
            "tts_device": "cpu"
        }
        
        # GPU available
        if gpu_info["available"]:
            recommendations["llm_device"] = "cuda"
            recommendations["tts_device"] = "cuda"
            
            # Large GPU memory
            if gpu_info["memory_total"] and gpu_info["memory_total"] > 8 * 1024**3:  # > 8GB
                recommendations["llm_model"] = "Qwen/Qwen2.5-7B-Instruct"
                recommendations["stt_model"] = "small"
        
        # High memory CPU
        if memory_info["total"] > 16 * 1024**3:  # > 16GB RAM
            recommendations["llm_model"] = "Qwen/Qwen2.5-7B-Instruct"
        
        logger.info("Recommended configuration:")
        for key, value in recommendations.items():
            logger.info(f"  {key}: {value}")
        
        return recommendations


def print_system_info():
    """Print system information to console"""
    logger.info("=" * 50)
    logger.info("SYSTEM INFORMATION")
    logger.info("=" * 50)
    
    system_info = HardwareDetector.detect_system()
    
    logger.info(f"Platform: {system_info['platform']}")
    logger.info(f"Python Version: {system_info['python_version']}")
    logger.info(f"GPU Available: {system_info['gpu']['available']}")
    if system_info['gpu']['available']:
        logger.info(f"GPU Name: {system_info['gpu']['device_name']}")
    logger.info(f"CPU Cores: {system_info['cpu']['cores']} physical, {system_info['cpu']['threads']} logical")
    logger.info(f"Total Memory: {system_info['memory']['total'] / 1024**3:.2f} GB")
    
    logger.info("=" * 50)
    logger.info("REQUIREMENTS CHECK")
    logger.info("=" * 50)
    
    requirements = HardwareDetector.check_requirements()
    
    logger.info("=" * 50)
    logger.info("RECOMMENDED CONFIGURATION")
    logger.info("=" * 50)
    
    recommendations = HardwareDetector.recommend_config()
    
    logger.info("=" * 50)
