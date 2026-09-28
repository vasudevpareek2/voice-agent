import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.schemas import AgentState, ExtractedInfo


class ConversationStateManager:
    """Manages the conversation state for the travel agent"""
    
    def __init__(self):
        self.state = AgentState()
    
    def get_state(self) -> AgentState:
        """Get current state"""
        return self.state
    
    def update_state(self, extracted: ExtractedInfo) -> AgentState:
        """Update state with extracted information"""
        if extracted.destination is not None:
            self.state.destination = extracted.destination
        if extracted.travel_dates is not None:
            self.state.travel_dates = extracted.travel_dates
        if extracted.travellers is not None:
            self.state.travellers = extracted.travellers
        if extracted.budget is not None:
            self.state.budget = extracted.budget
        if extracted.trip_type is not None:
            self.state.trip_type = extracted.trip_type
        
        return self.state
    
    def update_field(self, field: str, value: any) -> None:
        """Update a single field in the state"""
        if field == "destination":
            self.state.destination = value
        elif field == "travel_dates":
            self.state.travel_dates = value
        elif field == "travellers":
            self.state.travellers = value
        elif field == "budget":
            self.state.budget = value
        elif field == "trip_type":
            self.state.trip_type = value
    
    def get_missing_fields(self) -> list[str]:
        """Get list of fields that still need to be collected"""
        missing = []
        if self.state.destination is None:
            missing.append("destination")
        if self.state.travel_dates is None:
            missing.append("travel_dates")
        if self.state.travellers is None:
            missing.append("travellers")
        if self.state.budget is None:
            missing.append("budget")
        if self.state.trip_type is None:
            missing.append("trip_type")
        return missing
    
    def is_complete(self) -> bool:
        """Check if all required fields have been collected"""
        return all([
            self.state.destination is not None,
            self.state.travel_dates is not None,
            self.state.travellers is not None,
            self.state.budget is not None,
            self.state.trip_type is not None
        ])
    
    def confirm(self) -> None:
        """Mark conversation as confirmed"""
        self.state.confirmed = True
        self.state.conversation_complete = True
    
    def reset(self) -> None:
        """Reset to initial state"""
        self.state = AgentState()
    
    def get_state_dict(self) -> dict:
        """Get state as dictionary for serialization"""
        return self.state.model_dump()
