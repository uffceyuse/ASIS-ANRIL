"""JSON command parser for agent communications."""

import json
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class SendToTarget(Enum):
    """Command execution targets."""
    ZSH_LOCAL = "zsh-local"
    BASH_BLACKARCH = "bash-blackarch"
    SYSTEM = "system"


class SpecialCommand(Enum):
    """Special system commands."""
    DONE = "done"
    MEMO = "memo"
    TO_RUMER = "torumer"
    TO_MOLE = "tomole"


@dataclass
class Command:
    """Parsed command from agent."""
    send_to: SendToTarget
    body: str
    raw_json: Dict[str, Any]
    is_special: bool = False
    special_type: Optional[SpecialCommand] = None
    special_data: Optional[str] = None
    
    def __post_init__(self):
        """Parse special commands after initialization."""
        self._parse_special_command()
    
    def _parse_special_command(self):
        """Detect and parse special commands in body."""
        body_lower = self.body.strip().lower()
        
        # Check for special commands
        if body_lower == "done":
            self.is_special = True
            self.special_type = SpecialCommand.DONE
        
        elif body_lower.startswith("memo "):
            self.is_special = True
            self.special_type = SpecialCommand.MEMO
            self.special_data = self.body[5:].strip()  # Extract memo content
        
        elif body_lower.startswith("torumer "):
            self.is_special = True
            self.special_type = SpecialCommand.TO_RUMER
            self.special_data = self.body[8:].strip()  # Extract sub-mission
        
        elif body_lower.startswith("tomole "):
            self.is_special = True
            self.special_type = SpecialCommand.TO_MOLE
            self.special_data = self.body[7:].strip()  # Extract sub-mission


class CommandParser:
    """Parser for extracting and validating JSON commands from agent responses."""
    
    # Regex pattern to find JSON objects in text
    JSON_PATTERN = re.compile(r'\{[^{}]*"SendTo"[^{}]*"Body"[^{}]*\}', re.IGNORECASE | re.DOTALL)
    
    @staticmethod
    def extract_json_commands(text: str) -> List[Dict[str, Any]]:
        """
        Extract all JSON command objects from text.
        
        Args:
            text: Text potentially containing JSON commands
            
        Returns:
            List of parsed JSON dictionaries
        """
        commands = []
        
        # Find all potential JSON objects
        matches = CommandParser.JSON_PATTERN.findall(text)
        
        for match in matches:
            try:
                # Try to parse as JSON
                json_obj = json.loads(match)
                
                # Validate required fields
                if 'SendTo' in json_obj and 'Body' in json_obj:
                    commands.append(json_obj)
            except json.JSONDecodeError:
                # Try to fix common JSON issues
                try:
                    # Replace single quotes with double quotes
                    fixed = match.replace("'", '"')
                    json_obj = json.loads(fixed)
                    
                    if 'SendTo' in json_obj and 'Body' in json_obj:
                        commands.append(json_obj)
                except:
                    continue
        
        return commands
    
    @staticmethod
    def parse_command(json_obj: Dict[str, Any]) -> Optional[Command]:
        """
        Parse a JSON object into a Command.
        
        Args:
            json_obj: Dictionary with 'SendTo' and 'Body' keys
            
        Returns:
            Command object or None if invalid
        """
        try:
            send_to_str = json_obj.get('SendTo', '').strip().lower()
            body = json_obj.get('Body', '').strip()
            
            # Map SendTo string to enum
            send_to_map = {
                'zsh-local': SendToTarget.ZSH_LOCAL,
                'bash-blackarch': SendToTarget.BASH_BLACKARCH,
                'system': SendToTarget.SYSTEM
            }
            
            send_to = send_to_map.get(send_to_str)
            
            if not send_to or not body:
                return None
            
            return Command(
                send_to=send_to,
                body=body,
                raw_json=json_obj
            )
            
        except Exception as e:
            print(f"Error parsing command: {e}")
            return None
    
    @staticmethod
    def parse_agent_response(response: str) -> List[Command]:
        """
        Parse agent response and extract all valid commands.
        
        Args:
            response: Agent's text response
            
        Returns:
            List of Command objects
        """
        json_objects = CommandParser.extract_json_commands(response)
        commands = []
        
        for json_obj in json_objects:
            command = CommandParser.parse_command(json_obj)
            if command:
                commands.append(command)
        
        return commands
    
    @staticmethod
    def has_commands(text: str) -> bool:
        """
        Check if text contains any JSON commands.
        
        Args:
            text: Text to check
            
        Returns:
            True if commands found, False otherwise
        """
        return bool(CommandParser.JSON_PATTERN.search(text))

