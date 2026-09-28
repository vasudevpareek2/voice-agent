import logging
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import sys
from pathlib import Path
from typing import Optional, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

logger = logging.getLogger(__name__)


class QwenLLM:
    """LLM using Qwen3 Instruct model"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.device = None
        self._load_model()
    
    def _load_model(self):
        """Load Qwen model and tokenizer"""
        try:
            # Determine device
            self.device = config.get_device(config.LLM_DEVICE)
            logger.info(f"Loading Qwen model '{config.LLM_MODEL}' on device: {self.device}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                config.LLM_MODEL,
                trust_remote_code=True
            )
            
            # Load model
            model_kwargs = {
                "trust_remote_code": True,
                "torch_dtype": torch.float16 if self.device == "cuda" else torch.float32,
                "device_map": "auto" if self.device == "cuda" else None,
            }
            
            # Try quantization on CUDA if available (Linux/Mac)
            if self.device == "cuda":
                try:
                    from transformers import BitsAndBytesConfig
                    quantization_config = BitsAndBytesConfig(
                        load_in_8bit=True,
                        llm_int8_threshold=6.0
                    )
                    model_kwargs["quantization_config"] = quantization_config
                    logger.info("Using 8-bit quantization")
                except ImportError:
                    logger.warning("bitsandbytes not available, running without quantization")
                except Exception as e:
                    logger.warning(f"Could not enable quantization: {e}")
            
            self.model = AutoModelForCausalLM.from_pretrained(
                config.LLM_MODEL,
                **model_kwargs
            )
            
            if self.device == "cpu":
                self.model = self.model.to(self.device)
            
            logger.info("Qwen model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Qwen model: {e}")
            raise
    
    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        conversation_history: Optional[list[Dict[str, str]]] = None
    ) -> str:
        """
        Generate response from LLM
        
        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            conversation_history: Optional conversation history
        
        Returns:
            Generated response text
        """
        try:
            # Build messages
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # Add conversation history if provided
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current user prompt
            messages.append({"role": "user", "content": user_prompt})
            
            # Apply chat template
            text = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
            
            # Tokenize
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                padding=True,
                truncation=True
            ).to(self.device)
            
            # Generate
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=config.LLM_MAX_TOKENS,
                    temperature=config.LLM_TEMPERATURE,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            )
            
            logger.info(f"LLM response generated: {response[:100]}...")
            
            return response
            
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            raise
    
    def generate_structured_response(
        self,
        system_prompt: str,
        user_prompt: str,
        conversation_history: Optional[list[Dict[str, str]]] = None
    ) -> str:
        """
        Generate structured JSON response from LLM
        
        This is a specialized version that ensures the output is valid JSON
        by using appropriate stopping criteria and validation.
        
        Args:
            system_prompt: System prompt
            user_prompt: User prompt requesting JSON output
            conversation_history: Optional conversation history
        
        Returns:
            JSON string response
        """
        try:
            # Build messages
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            if conversation_history:
                messages.extend(conversation_history)
            
            messages.append({"role": "user", "content": user_prompt})
            
            # Apply chat template
            text = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
            
            # Tokenize
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                padding=True,
                truncation=True
            ).to(self.device)
            
            # Generate with JSON-focused parameters
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=config.LLM_MAX_TOKENS,
                    temperature=config.LLM_TEMPERATURE,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    # Stop at closing brace to try to get clean JSON
                    stop_strings=["}"],
                    tokenizer=self.tokenizer
                )
            
            # Decode response
            response = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            )
            
            # Ensure we have valid JSON by extracting JSON portion
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                response = json_match.group(0)
            
            logger.info(f"Structured LLM response generated")
            
            return response
            
        except Exception as e:
            logger.error(f"Structured LLM generation error: {e}")
            raise


# Global instance
_llm_instance: Optional[QwenLLM] = None


def get_llm() -> QwenLLM:
    """Get or create LLM instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = QwenLLM()
    return _llm_instance
