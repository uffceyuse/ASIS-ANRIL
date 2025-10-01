"""Grok-4 API client for agent communication."""

import asyncio
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from config import get_settings


class GrokClient:
    """Client for interacting with Grok-4 via XAI API."""
    
    def __init__(self):
        """Initialize Grok client."""
        settings = get_settings()
        self.client = AsyncOpenAI(
            api_key=settings.xai.api_key,
            base_url=settings.xai.api_base
        )
        self.model = settings.xai.model
        self.max_tokens = settings.agent.max_tokens
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        stream: bool = False
    ) -> str:
        """
        Send a chat completion request to Grok.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (0.0 to 1.0)
            stream: Whether to stream the response
            
        Returns:
            The assistant's response content
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=self.max_tokens,
                stream=stream
            )
            
            if stream:
                # Handle streaming response
                full_response = ""
                async for chunk in response:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                return full_response
            else:
                return response.choices[0].message.content
                
        except Exception as e:
            raise Exception(f"Grok API error: {str(e)}")
    
    async def chat_completion_with_system(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.7
    ) -> str:
        """
        Send a chat completion with system prompt and user message.
        
        Args:
            system_prompt: System instruction for the agent
            user_message: User's message
            conversation_history: Optional previous conversation messages
            temperature: Sampling temperature
            
        Returns:
            The assistant's response
        """
        messages = [{"role": "system", "content": system_prompt}]
        
        if conversation_history:
            messages.extend(conversation_history)
        
        messages.append({"role": "user", "content": user_message})
        
        return await self.chat_completion(messages, temperature=temperature)
    
    def create_message(self, role: str, content: str) -> Dict[str, str]:
        """
        Create a message dictionary.
        
        Args:
            role: Message role ('system', 'user', or 'assistant')
            content: Message content
            
        Returns:
            Message dictionary
        """
        return {"role": role, "content": content}

