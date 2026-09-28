import json
import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.state import ConversationStateManager
from agent.schemas import AgentState, ExtractedInfo, LLMResponse
from agent.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from ai import get_rule_based_llm

logger = logging.getLogger(__name__)


class TravelAgent:
    """Main agent that coordinates conversation flow"""
    
    def __init__(self):
        self.state_manager = ConversationStateManager()
        self.conversation_history: list[Dict[str, str]] = []
        # Use rule-based LLM for Phase 1 POC (no model download)
        self.llm = get_rule_based_llm()
        self.use_rule_based = True
    
    def get_initial_greeting(self) -> str:
        """Get the initial greeting to start the conversation"""
        return "Hi, I'm calling from Thrillophilia regarding your travel enquiry. Is this a good time to talk?"
    
    def process_user_input(
        self,
        user_input: str,
        llm_response_func: callable = None
    ) -> LLMResponse:
        """
        Process user input through the agent pipeline
        
        Args:
            user_input: User's text input
            llm_response_func: Function to call LLM (uses internal rule-based LLM if None)
        
        Returns:
            LLMResponse with extracted info and next action
        """
        try:
            # Add user input to conversation history
            self.conversation_history.append({"role": "user", "content": user_input})
            
            # Get current state
            current_state = self.state_manager.get_state()
            state_dict = current_state.model_dump()
            
            # Use rule-based LLM (no external function needed)
            if llm_response_func is None:
                # Pass state and user input separately to rule-based LLM
                user_prompt = USER_PROMPT_TEMPLATE.format(
                    state=json.dumps(state_dict, indent=2),
                    user_input=user_input
                )
                
                # Call rule-based LLM
                llm_result = self.llm.generate_response(SYSTEM_PROMPT, user_prompt, self.conversation_history)
                response_data = json.loads(llm_result)
            else:
                # Use provided function
                user_prompt = USER_PROMPT_TEMPLATE.format(
                    state=json.dumps(state_dict, indent=2),
                    user_input=user_input
                )
                llm_result = llm_response_func(SYSTEM_PROMPT, user_prompt)
                response_data = json.loads(llm_result)
            
            # Extract information from LLM response
            extracted_data = response_data.get("extracted", {})
            extracted_info = ExtractedInfo(
                destination=extracted_data.get("destination"),
                travel_dates=extracted_data.get("travel_dates"),
                travellers=extracted_data.get("travellers"),
                budget=extracted_data.get("budget"),
                trip_type=extracted_data.get("trip_type")
            )
            
            # Update state with extracted information
            if extracted_info.destination and extracted_info.destination != "from":
                self.state_manager.update_field("destination", extracted_info.destination)
            if extracted_info.travel_dates and extracted_info.travel_dates != "from":
                self.state_manager.update_field("travel_dates", extracted_info.travel_dates)
            if extracted_info.travellers:
                self.state_manager.update_field("travellers", extracted_info.travellers)
            if extracted_info.budget and extracted_info.budget != ".":
                self.state_manager.update_field("budget", extracted_info.budget)
            if extracted_info.trip_type:
                self.state_manager.update_field("trip_type", extracted_info.trip_type)
            
            # Get response
            response_text = response_data.get("response", "")
            next_question = response_data.get("next_question", "")
            conversation_complete = response_data.get("conversation_complete", False)
            
            # Handle confirmation
            if conversation_complete and not self.state_manager.state.confirmed:
                # This is the summary request, wait for user confirmation
                conversation_complete = False
            
            # Check if user confirmed
            if self._is_confirmation(user_input) and self.state_manager.is_complete():
                self.state_manager.confirm()
                conversation_complete = True
                response_text = "Perfect! I've captured all your travel requirements. Thank you for your time."
            
            # Add AI response to conversation history
            self.conversation_history.append({"role": "assistant", "content": response_text})
            
            return LLMResponse(
                extracted=extracted_info,
                missing_fields=self.state_manager.get_missing_fields(),
                next_question=next_question,
                response=response_text,
                conversation_complete=conversation_complete
            )
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse rule-based LLM response as JSON: {e}")
            # Fallback response
            return LLMResponse(
                extracted=ExtractedInfo(),
                missing_fields=self.state_manager.get_missing_fields(),
                next_question="",
                response="I apologize, I'm having trouble understanding. Could you please repeat that?",
                conversation_complete=False
            )
        except Exception as e:
            logger.error(f"Error processing user input: {e}")
            return LLMResponse(
                extracted=ExtractedInfo(),
                missing_fields=self.state_manager.get_missing_fields(),
                next_question="",
                response="I apologize, I encountered an error. Let's try again.",
                conversation_complete=False
            )
    
    def _is_confirmation(self, user_input: str) -> bool:
        """Check if user input is a confirmation"""
        confirmation_words = ["yes", "correct", "right", "that's right", "that is correct", "confirmed", "sounds good", "perfect", "ok", "okay"]
        user_input_lower = user_input.lower().strip()
        # Only treat as confirmation if it's a standalone "yes" response
        return any(word == user_input_lower for word in confirmation_words)
    
    def _is_confirmation(self, user_input: str) -> bool:
        """Check if user input is a confirmation"""
        confirmation_words = ["yes", "correct", "right", "that's right", "that is correct", "confirmed", "sounds good", "perfect", "ok", "okay"]
        user_input_lower = user_input.lower().strip()
        # Only treat as confirmation if it's a standalone "yes" response
        return any(word == user_input_lower for word in confirmation_words)
    
    def get_current_state(self) -> AgentState:
        """Get current conversation state"""
        return self.state_manager.get_state()
    
    def is_conversation_complete(self) -> bool:
        """Check if conversation is complete"""
        return self.state_manager.state.conversation_complete
    
    def reset(self) -> None:
        """Reset the agent for a new conversation"""
        self.state_manager.reset()
        self.conversation_history = []
