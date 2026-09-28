import logging
import re
import sys
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config

logger = logging.getLogger(__name__)


class RuleBasedLLM:
    """Rule-based LLM replacement for fast, reliable responses without model downloads"""
    
    # Word numbers mapping for various fields
    WORD_NUMBERS = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
    }
    
    def __init__(self):
        self.conversation_history = []
        logger.info("Rule-based LLM initialized (no model download required)")
    
    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        conversation_history: list = None
    ) -> str:
        """
        Generate response using rule-based pattern matching
        
        Args:
            system_prompt: System prompt (ignored in rule-based)
            user_prompt: User prompt containing state and user input
            conversation_history: Conversation history (ignored in rule-based)
        
        Returns:
            JSON-formatted response string
        """
        try:
            # Check if user_prompt is raw text (direct input) or structured prompt
            if "Customer's latest response:" in user_prompt:
                # Parse the user prompt to extract state and user input
                state_info, user_input = self._parse_user_prompt(user_prompt)
            else:
                # Raw text input - treat as user input with empty state
                state_info = {}
                user_input = user_prompt
            
            # Extract travel information from user input
            extracted_info = self._extract_travel_info(user_input)
            # logger.info(f"Extracted info: {extracted_info}")
            # logger.info(f"State info: {state_info}")
            
            # Determine next question based on missing fields
            missing_fields = self._get_missing_fields(state_info, extracted_info)
            # logger.info(f"Missing fields: {missing_fields}")
            
            # Generate appropriate response
            response = self._generate_response(user_input, extracted_info, missing_fields, state_info)
            
            # Format as JSON
            result = {
                "extracted": extracted_info,
                "missing_fields": missing_fields,
                "next_question": self._get_next_question(missing_fields),
                "response": response,
                "conversation_complete": len(missing_fields) == 0 and self._is_complete(state_info, extracted_info)
            }
            
            import json
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Error in rule-based LLM: {e}")
            # Fallback response
            import json
            return json.dumps({
                "extracted": {
                    "destination": None,
                    "travel_dates": None,
                    "travellers": None,
                    "budget": None,
                    "trip_type": None
                },
                "missing_fields": ["destination", "travel_dates", "travellers", "budget", "trip_type"],
                "next_question": "Where are you planning to travel?",
                "response": "I apologize, I'm having trouble understanding. Could you please repeat that?",
                "conversation_complete": False
            })
    
    def _parse_user_prompt(self, user_prompt: str) -> tuple:
        """Parse user prompt to extract state info and actual user input"""
        try:
            import json
            # Split by "Customer's latest response:"
            parts = user_prompt.split("Customer's latest response:")
            if len(parts) == 2:
                state_part = parts[0]
                input_part = parts[1]
                
                # Extract JSON state
                state_match = re.search(r'\{.*\}', state_part, re.DOTALL)
                if state_match:
                    state_info = json.loads(state_match.group())
                else:
                    state_info = {}
                
                # Extract user input (in quotes)
                input_match = re.search(r'"([^"]+)"', input_part)
                if input_match:
                    user_input = input_match.group(1)
                else:
                    user_input = input_part.strip()
                
                return state_info, user_input
            else:
                return {}, user_prompt
        except Exception as e:
            logger.error(f"Error parsing user prompt: {e}")
            return {}, user_prompt
    
    def _extract_travel_info(self, user_input: str) -> Dict[str, Any]:
        """Extract travel information from user input using pattern matching"""
        extracted = {
            "destination": None,
            "travel_dates": None,
            "travellers": None,
            "budget": None,
            "trip_type": None
        }
        
        user_input_lower = user_input.lower()
        
        # Destination patterns
        destinations = [
            'kashmir', 'goa', 'manali', 'delhi', 'mumbai', 'bangalore', 'chennai', 'kerala', 'rajasthan',
            'jaipur', 'udaipur', 'agra', 'varanasi', 'rishikesh', 'haridwar', 'amritsar', 'dharamshala',
            'mcleodganj', 'spiti', 'ladakh', 'sikkim', 'darjeeling', 'gangtok', 'shillong', 'kaziranga',
            'andaman', 'nicobar', 'lakshadweep', 'pondicherry', 'coorg', 'mysore', 'hampi', 'hyderabad',
            'pune', 'nashik', 'aurangabad', 'ajanta', 'ellora', 'mumbai', 'mahabaleshwar', 'lonavala',
            'khandala', 'puri', 'konark', 'bhubaneswar', 'kolkata', 'darjeeling', 'gangtok', 'guwahati',
            'kaziranga', 'shillong', 'cherrapunji', 'tawang', 'ziro', 'mekong', 'kohima', 'imphal', 'aizawl',
            'agartala', 'port blair', 'havelock', 'neil island', 'andaman'
        ]
        
        for dest in destinations:
            if dest in user_input_lower:
                extracted["destination"] = dest.title()
                break
        
        # Destination patterns with "I want to go to", "planning to visit", etc.
        if not extracted["destination"]:
            dest_patterns = [
                r'(?:going to|visiting|travel to|trip to|visit|go to)\s+([a-zA-Z\s]+)',
                r'(?:want to|planning to|planning on)\s+(?:go|visit|travel)\s+(?:to|in)?\s*([a-zA-Z\s]+)'
            ]
            for pattern in dest_patterns:
                match = re.search(pattern, user_input_lower)
                if match:
                    potential_dest = match.group(1).strip()
                    if len(potential_dest) > 2:  # Minimum 3 characters
                        extracted["destination"] = potential_dest.title()
                        break
        
        # Travel dates patterns
        date_patterns = [
            r'(?:in|on|for|during)\s+(?:the\s+)?(?:month of\s+)?([a-zA-Z]+)',
            r'(?:week|month|year)\s+(?:of\s+)?([a-zA-Z]+)',
            r'(?:first|second|third|last)\s+(?:week|month)\s+(?:of\s+)?([a-zA-Z]+)',
            r'(\d{1,2}(?:st|nd|rd|th)?\s+(?:of\s+)?[a-zA-Z]+)',
            r'([a-zA-Z]+\s+\d{1,4})',
            r'(?:january|february|march|april|may|june|july|august|september|october|november|december)',
            r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, user_input_lower)
            if match:
                if match.groups():
                    extracted["travel_dates"] = match.group(1).strip()
                    break
                else:
                    extracted["travel_dates"] = match.group(0).strip()
                    break
        
        # Number of travellers patterns
        traveller_patterns = [
            r'(\d+)\s*(?:people|person|travellers|travelers|members|us|we|friends|family)',
            r'(?:for|with|group of)\s+(\d+)',
            r'(?:we are|we\'re|i am|i\'m|there are)\s+(\d+)',
            r'(?:a\s+)?group\s+of\s+(\d+)',
            r'(\d+)\s*(?:of us)',
            r'^(\d+)$',  # Just a number
            r'(\d+)\s*$'  # Number at end
        ]
        
        for pattern in traveller_patterns:
            match = re.search(pattern, user_input_lower)
            if match:
                try:
                    extracted["travellers"] = int(match.group(1))
                    break
                except ValueError:
                    pass
        
        # Handle word-based numbers
        if not extracted["travellers"]:
            for word, num in self.WORD_NUMBERS.items():
                if word in user_input_lower:
                    extracted["travellers"] = num
                    break
        
        # Handle common traveller phrases
        if not extracted["travellers"]:
            if 'just me' in user_input_lower or 'alone' in user_input_lower or 'solo' in user_input_lower:
                extracted["travellers"] = 1
            elif 'two of us' in user_input_lower or 'couple' in user_input_lower:
                extracted["travellers"] = 2
            elif 'family' in user_input_lower:
                # Default family size if not specified
                extracted["travellers"] = 4
        
        # Budget patterns
        budget_patterns = [
            r'(?:budget|cost|price|spend|afford)\s*(?:of|:|is|around|about)?\s*₹?\s*([0-9.,]+)\s*(?:thousand|k|lakh|lac|crore|rs|rupees)?',
            r'₹?\s*([0-9.,]+)\s*(?:thousand|k|lakh|lac|crore|rs|rupees)?\s*(?:budget|cost|price)',
            r'([0-9.,]+)\s*(?:thousand|k|lakh|lac|crore)',
            r'^([0-9.,]+)$',  # Just a number (possibly with commas)
            r'([0-9.,]+)\s*$'  # Number at end
        ]
        
        for pattern in budget_patterns:
            match = re.search(pattern, user_input_lower)
            if match:
                budget_str = match.group(1)
                # Clean up the budget string - remove commas and dots
                budget_str = budget_str.replace(',', '').replace('.', '')
                try:
                    budget_num = int(budget_str)
                    # Format nicely for display
                    if budget_num >= 100000:
                        # Convert to lakhs for Indian context
                        lakhs = budget_num / 100000
                        extracted["budget"] = f"{int(lakhs)} lakhs"
                    else:
                        extracted["budget"] = f"{budget_num}"
                    break
                except ValueError:
                    extracted["budget"] = match.group(0)
                    break
        
        # Handle word-based budget (e.g., "two lakhs", "four lakhs")
        if not extracted["budget"]:
            for word, num in self.WORD_NUMBERS.items():
                if f"{word} lakh" in user_input_lower or f"{word} lakhs" in user_input_lower:
                    extracted["budget"] = f"{num} lakhs"
                    break
        
        # Handle "lakh" with no number prefix (assume 2-3 lakhs as default)
        if not extracted["budget"] and ('lakh' in user_input_lower or 'lakhs' in user_input_lower):
            extracted["budget"] = "2-3 lakhs"
        
        # Trip type patterns
        trip_types = {
            'family': 'family',
            'honeymoon': 'honeymoon',
            'adventure': 'adventure',
            'friends': 'friends',
            'solo': 'solo',
            'couple': 'couple',
            'group': 'group',
            'business': 'business',
            'corporate': 'corporate',
            'school': 'school',
            'educational': 'educational',
            'pilgrimage': 'pilgrimage',
            'spiritual': 'spiritual',
            'wellness': 'wellness',
            'luxury': 'luxury',
            'budget': 'budget',
            'backpacking': 'backpacking'
        }
        
        for trip_type, standard_name in trip_types.items():
            if trip_type in user_input_lower:
                extracted["trip_type"] = standard_name
                break
        
        return extracted
    
    def _get_missing_fields(self, state_info: dict, extracted_info: dict) -> list:
        """Determine which fields are still missing"""
        missing = []
        
        # Helper to check if a value is valid
        def is_valid(value):
            if value is None:
                return False
            if isinstance(value, str) and value.strip() in ['', '.', 'from', 'pending']:
                return False
            if isinstance(value, int) and value == 0:
                return False
            return True
        
        # Helper to check if budget value is valid (more strict)
        def is_valid_budget(value):
            if not is_valid(value):
                return False
            # Budget should not be just a small number like 2, 4, 8
            if isinstance(value, int) and value < 100:
                return False
            if isinstance(value, str) and value.strip() in ['2', '4', '8']:
                return False
            return True
        
        # Check each field - treat empty/invalid strings as missing
        dest_state = state_info.get("destination")
        dest_extracted = extracted_info.get("destination")
        if not is_valid(dest_state) and not is_valid(dest_extracted):
            missing.append("destination")
        
        dates_state = state_info.get("travel_dates")
        dates_extracted = extracted_info.get("travel_dates")
        if not is_valid(dates_state) and not is_valid(dates_extracted):
            missing.append("travel_dates")
        
        trav_state = state_info.get("travellers")
        trav_extracted = extracted_info.get("travellers")
        if not is_valid(trav_state) and not is_valid(trav_extracted):
            missing.append("travellers")
        
        budget_state = state_info.get("budget")
        budget_extracted = extracted_info.get("budget")
        if not is_valid_budget(budget_state) and not is_valid_budget(budget_extracted):
            missing.append("budget")
        
        trip_state = state_info.get("trip_type")
        trip_extracted = extracted_info.get("trip_type")
        if not is_valid(trip_state) and not is_valid(trip_extracted):
            missing.append("trip_type")
        
        return missing
    
    def _is_complete(self, state_info: dict, extracted_info: dict) -> bool:
        """Check if all fields are collected"""
        return all([
            state_info.get("destination") or extracted_info.get("destination"),
            state_info.get("travel_dates") or extracted_info.get("travel_dates"),
            state_info.get("travellers") or extracted_info.get("travellers"),
            state_info.get("budget") or extracted_info.get("budget"),
            state_info.get("trip_type") or extracted_info.get("trip_type")
        ])
    
    def _get_next_question(self, missing_fields: list) -> str:
        """Get the next question based on missing fields"""
        if not missing_fields:
            return ""
        
        priority_order = ["destination", "travel_dates", "travellers", "budget", "trip_type"]
        
        for field in priority_order:
            if field in missing_fields:
                if field == "destination":
                    return "Where are you planning to travel?"
                elif field == "travel_dates":
                    return "When are you planning to travel?"
                elif field == "travellers":
                    return "How many people will be travelling?"
                elif field == "budget":
                    return "What's your approximate budget for the trip?"
                elif field == "trip_type":
                    return "What kind of trip are you looking for? For example, family, honeymoon, friends, adventure, or something else?"
        
        return "What other information can you share about your travel plans?"
    
    def _generate_response(self, user_input: str, extracted_info: dict, missing_fields: list, state_info: dict) -> str:
        """Generate a natural response based on extracted information"""
        
        # Check for confirmation (only if we have collected all fields)
        if self._is_confirmation(user_input) and len(missing_fields) == 0:
            return "Perfect! I've captured all your travel requirements. Thank you for your time."
        
        # If user says "yes" but no fields collected, treat as positive response and ask first question
        if self._is_confirmation(user_input) and len(missing_fields) > 0:
            return "Great! " + self._get_next_question(missing_fields)
        
        # Check for unrelated questions
        if self._is_unrelated_question(user_input):
            return "I'm here to help with your travel requirements. Let's focus on your trip - " + self._get_next_question(missing_fields)
        
        # Generate response based on what was extracted - only use one acknowledgment
        # First check if all fields are complete - if so, always generate summary
        if len(missing_fields) == 0:
            logger.info(f"All fields complete, generating summary")
            return "Excellent. " + self._generate_summary(state_info, extracted_info)
        
        # Otherwise, respond based on what was extracted
        if extracted_info.get("destination"):
            return "Great choice! " + self._get_next_question(missing_fields)
        elif extracted_info.get("travel_dates"):
            return "Got it. " + self._get_next_question(missing_fields)
        elif extracted_info.get("travellers"):
            return "Perfect. " + self._get_next_question(missing_fields)
        elif extracted_info.get("budget"):
            return "Understood. " + self._get_next_question(missing_fields)
        elif extracted_info.get("trip_type"):
            logger.info(f"Trip type extracted: {extracted_info.get('trip_type')}")
            logger.info(f"Missing fields: {missing_fields}")
            return "Excellent. " + self._get_next_question(missing_fields)
        else:
            # No information extracted, just ask next question
            return self._get_next_question(missing_fields)
    
    def _is_confirmation(self, user_input: str) -> bool:
        """Check if user is confirming"""
        confirmation_words = ["yes", "correct", "right", "that's right", "that is correct", "confirmed", "sounds good", "perfect", "ok", "okay"]
        user_input_lower = user_input.lower().strip()
        # Only treat as confirmation if it's a standalone "yes" response
        # If "yes" is part of a longer sentence, it's not a confirmation
        return any(word == user_input_lower for word in confirmation_words)
    
    def _is_unrelated_question(self, user_input: str) -> bool:
        """Check if question is unrelated to travel"""
        unrelated_keywords = ["stock", "price", "market", "weather", "news", "politics", "sports", "movie", "music", "game"]
        user_input_lower = user_input.lower()
        return any(keyword in user_input_lower for keyword in unrelated_keywords)
    
    def _generate_summary(self, state_info: dict, extracted_info: dict) -> str:
        """Generate summary of collected information"""
        # Helper to check if a value is valid
        def is_valid(value):
            if value is None:
                return False
            if isinstance(value, str) and value.strip() in ['', '.', 'from', 'pending']:
                return False
            return True
        
        # Combine state and extracted info - use state if available, otherwise extracted
        destination = state_info.get("destination") or extracted_info.get("destination")
        travel_dates = state_info.get("travel_dates") or extracted_info.get("travel_dates")
        travellers = state_info.get("travellers") or extracted_info.get("travellers")
        budget = state_info.get("budget") or extracted_info.get("budget")
        trip_type = state_info.get("trip_type") or extracted_info.get("trip_type")
        
        # Build summary string - only include valid fields
        parts = []
        if is_valid(destination):
            parts.append(f"a trip to {destination}")
        if is_valid(travel_dates):
            parts.append(f"in {travel_dates}")
        if is_valid(travellers):
            parts.append(f"for {travellers} travellers")
        if is_valid(budget):
            parts.append(f"with a budget of {budget}")
        if is_valid(trip_type):
            parts.append(f"as a {trip_type} trip")
        
        if parts:
            summary = "So I have " + ", ".join(parts) + ". Is that correct?"
        else:
            summary = "Let me summarize your travel requirements. Is that correct?"
        
        return summary


# Global instance
_rule_based_llm_instance = None


def get_rule_based_llm() -> RuleBasedLLM:
    """Get or create rule-based LLM instance"""
    global _rule_based_llm_instance
    if _rule_based_llm_instance is None:
        _rule_based_llm_instance = RuleBasedLLM()
    return _rule_based_llm_instance
