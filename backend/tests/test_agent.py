import pytest
import json
from backend.agent import TravelAgent, ExtractedInfo, LLMResponse


class MockLLMResponse:
    """Mock LLM response for testing"""
    
    @staticmethod
    def mock_llm_func(system_prompt: str, user_prompt: str) -> str:
        """Mock LLM function that returns structured JSON"""
        # This would be replaced with actual mock responses based on test cases
        return json.dumps({
            "extracted": {
                "destination": "Kashmir",
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": ["travel_dates", "travellers", "budget", "trip_type"],
            "next_question": "When are you planning to travel?",
            "response": "Great! When are you planning to travel?",
            "conversation_complete": False
        })


@pytest.fixture
def agent():
    """Create a fresh agent instance for each test"""
    return TravelAgent()


def test_initial_greeting(agent):
    """Test that agent provides initial greeting"""
    greeting = agent.get_initial_greeting()
    assert "Thrillophilia" in greeting
    assert "travel enquiry" in greeting.lower()


def test_extract_destination(agent):
    """Test 1: Extract destination from user input"""
    user_input = "I want to go to Kashmir."
    
    # Mock LLM response
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": "Kashmir",
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": ["travel_dates", "travellers", "budget", "trip_type"],
            "next_question": "When are you planning to travel?",
            "response": "Great! When are you planning to travel?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input(user_input, mock_llm)
    
    assert response.extracted.destination == "Kashmir"
    assert agent.get_current_state().destination == "Kashmir"


def test_extract_multiple_fields(agent):
    """Test 2: Extract destination, travellers, and dates from single sentence"""
    user_input = "We are four people going to Goa in December."
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": "Goa",
                "travel_dates": "December",
                "travellers": 4,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": ["budget", "trip_type"],
            "next_question": "What's your approximate budget?",
            "response": "Got it. What's your approximate budget for the trip?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input(user_input, mock_llm)
    
    assert response.extracted.destination == "Goa"
    assert response.extracted.travel_dates == "December"
    assert response.extracted.travellers == 4
    assert agent.get_current_state().destination == "Goa"
    assert agent.get_current_state().travel_dates == "December"
    assert agent.get_current_state().travellers == 4


def test_extract_budget(agent):
    """Test 3: Extract budget from user input"""
    user_input = "Our budget is around 70 thousand."
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": None,
                "travel_dates": None,
                "travellers": None,
                "budget": "70 thousand",
                "trip_type": None
            },
            "missing_fields": ["destination", "travel_dates", "travellers", "trip_type"],
            "next_question": "Where are you planning to travel?",
            "response": "Understood. Where are you planning to travel?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input(user_input, mock_llm)
    
    assert response.extracted.budget == "70 thousand"
    assert agent.get_current_state().budget == "70 thousand"


def test_extract_trip_type(agent):
    """Test 4: Extract trip type from user input"""
    user_input = "We want a honeymoon trip."
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": None,
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": "honeymoon"
            },
            "missing_fields": ["destination", "travel_dates", "travellers", "budget"],
            "next_question": "Where are you planning to travel?",
            "response": "Nice! Where are you planning to travel?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input(user_input, mock_llm)
    
    assert response.extracted.trip_type == "honeymoon"
    assert agent.get_current_state().trip_type == "honeymoon"


def test_ambiguous_dates(agent):
    """Test 5: Handle ambiguous dates - should ask for clarification"""
    user_input = "I don't know the exact dates."
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": None,
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": ["destination", "travel_dates", "travellers", "budget", "trip_type"],
            "next_question": "Could you provide an approximate month or time period?",
            "response": "No problem. Could you provide an approximate month or time period you're considering?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input(user_input, mock_llm)
    
    # Should not invent a date
    assert response.extracted.travel_dates is None
    # Should ask for clarification
    assert "approximate" in response.response.lower() or "month" in response.response.lower()


def test_unrelated_question(agent):
    """Test 6: Handle unrelated questions - should redirect"""
    user_input = "Can you tell me today's stock price?"
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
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
            "response": "I'm here to help with your travel requirements. Let's focus on your trip - where are you planning to travel?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input(user_input, mock_llm)
    
    # Should redirect back to travel
    assert "travel" in response.response.lower()
    # Should not answer the stock question
    assert "stock" not in response.response.lower()


def test_state_persistence(agent):
    """Test that state persists across multiple interactions"""
    # First interaction
    def mock_llm_1(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": "Kashmir",
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": ["travel_dates", "travellers", "budget", "trip_type"],
            "next_question": "When are you planning to travel?",
            "response": "Great! When are you planning to travel?",
            "conversation_complete": False
        })
    
    agent.process_user_input("I want to go to Kashmir", mock_llm_1)
    
    # Second interaction
    def mock_llm_2(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": None,
                "travel_dates": "November",
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": ["travellers", "budget", "trip_type"],
            "next_question": "How many people will be travelling?",
            "response": "Got it. How many people will be travelling?",
            "conversation_complete": False
        })
    
    agent.process_user_input("First week of November", mock_llm_2)
    
    # Check that both pieces of information are preserved
    state = agent.get_current_state()
    assert state.destination == "Kashmir"
    assert state.travel_dates == "November"


def test_conversation_completion(agent):
    """Test that conversation completes after all fields collected"""
    # Set up complete state
    agent.state_manager.state.destination = "Kashmir"
    agent.state_manager.state.travel_dates = "November"
    agent.state_manager.state.travellers = 4
    agent.state_manager.state.budget = "80 thousand"
    agent.state_manager.state.trip_type = "family"
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": None,
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": [],
            "next_question": "",
            "response": "Perfect. So I have Kashmir, first week of November, four travellers, an approximate budget of ₹80,000, and a family trip. Is that correct?",
            "conversation_complete": False
        })
    
    response = agent.process_user_input("That sounds good", mock_llm)
    
    # Should summarize
    assert "Kashmir" in response.response
    assert "confirm" in response.response.lower() or "correct" in response.response.lower()


def test_confirmation_handling(agent):
    """Test that confirmation marks conversation as complete"""
    # Set up complete state
    agent.state_manager.state.destination = "Kashmir"
    agent.state_manager.state.travel_dates = "November"
    agent.state_manager.state.travellers = 4
    agent.state_manager.state.budget = "80 thousand"
    agent.state_manager.state.trip_type = "family"
    
    def mock_llm(system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "extracted": {
                "destination": None,
                "travel_dates": None,
                "travellers": None,
                "budget": None,
                "trip_type": None
            },
            "missing_fields": [],
            "next_question": "",
            "response": "Perfect. So I have Kashmir, first week of November, four travellers, an approximate budget of ₹80,000, and a family trip. Is that correct?",
            "conversation_complete": False
        })
    
    # User confirms
    response = agent.process_user_input("Yes, that's correct", mock_llm)
    
    # Should be marked complete
    assert agent.is_conversation_complete()
    assert agent.get_current_state().confirmed


def test_agent_reset(agent):
    """Test that agent can be reset for new conversation"""
    # Set up some state
    agent.state_manager.state.destination = "Kashmir"
    agent.state_manager.state.travel_dates = "November"
    
    # Reset
    agent.reset()
    
    # Check state is cleared
    state = agent.get_current_state()
    assert state.destination is None
    assert state.travel_dates is None
    assert state.confirmed is False
    assert state.conversation_complete is False


def test_missing_fields_detection(agent):
    """Test that missing fields are correctly identified"""
    # Set partial state
    agent.state_manager.state.destination = "Kashmir"
    agent.state_manager.state.travel_dates = "November"
    
    missing = agent.state_manager.get_missing_fields()
    
    assert "destination" not in missing
    assert "travel_dates" not in missing
    assert "travellers" in missing
    assert "budget" in missing
    assert "trip_type" in missing


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
