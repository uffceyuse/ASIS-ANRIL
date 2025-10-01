"""Base agent class for ASIS:ANRIL agents."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from utils import GrokClient
from config import get_settings


class BaseAgent(ABC):
    """Base class for all ASIS:ANRIL agents."""
    
    def __init__(self, name: str, temperature: float):
        """
        Initialize base agent.
        
        Args:
            name: Agent name
            temperature: Sampling temperature for LLM
        """
        self.name = name
        self.temperature = temperature
        self.grok_client = GrokClient()
        self.conversation_history: List[Dict[str, str]] = []
        self.settings = get_settings()
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Get the system prompt for this agent.
        
        Returns:
            System prompt string
        """
        pass
    
    async def process_mission(
        self,
        mission: str,
        context: Optional[str] = None,
        memo_data: Optional[str] = None
    ) -> str:
        """
        Process a mission and generate response.
        
        Args:
            mission: Mission description
            context: Optional additional context
            memo_data: Optional memo data from previous agent
            
        Returns:
            Agent's response
        """
        # Build user message
        message_parts = [f"MISSION: {mission}"]
        
        if context:
            message_parts.append(f"\nCONTEXT: {context}")
        
        if memo_data:
            message_parts.append(f"\nMEMO DATA FROM PREVIOUS AGENT:\n{memo_data}")
        
        user_message = "\n".join(message_parts)
        
        # Get response from Grok
        response = await self.grok_client.chat_completion_with_system(
            system_prompt=self.get_system_prompt(),
            user_message=user_message,
            conversation_history=self.conversation_history,
            temperature=self.temperature
        )
        
        # Update conversation history
        self.conversation_history.append(
            self.grok_client.create_message("user", user_message)
        )
        self.conversation_history.append(
            self.grok_client.create_message("assistant", response)
        )
        
        return response
    
    async def process_feedback(
        self,
        feedback: str,
        command_results: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        Process feedback from command execution.
        
        Args:
            feedback: Feedback message
            command_results: Optional list of command execution results
            
        Returns:
            Agent's response
        """
        message_parts = [feedback]
        
        if command_results:
            message_parts.append("\nCOMMAND EXECUTION RESULTS:")
            for i, result in enumerate(command_results, 1):
                message_parts.append(f"\n--- Result {i} ---")
                message_parts.append(f"Command: {result.get('command', 'N/A')}")
                message_parts.append(f"Success: {result.get('success', False)}")
                message_parts.append(f"Output:\n{result.get('stdout', '')}")
                if result.get('stderr'):
                    message_parts.append(f"Errors:\n{result.get('stderr', '')}")
        
        feedback_message = "\n".join(message_parts)
        
        # Get response
        response = await self.grok_client.chat_completion(
            messages=self.conversation_history + [
                self.grok_client.create_message("user", feedback_message)
            ],
            temperature=self.temperature
        )
        
        # Update history
        self.conversation_history.append(
            self.grok_client.create_message("user", feedback_message)
        )
        self.conversation_history.append(
            self.grok_client.create_message("assistant", response)
        )
        
        return response
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.conversation_history.copy()

