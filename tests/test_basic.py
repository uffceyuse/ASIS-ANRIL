"""Basic tests for ASIS:ANRIL components."""

import pytest
import asyncio
from core.command_parser import CommandParser, SendToTarget, SpecialCommand
from memory.memo_store import MemoStore, Memo


class TestCommandParser:
    """Test command parser functionality."""
    
    def test_extract_simple_command(self):
        """Test extracting a simple JSON command."""
        text = '''
        I will scan the target.
        {
          "SendTo": "bash-blackarch",
          "Body": "nmap -sV example.com"
        }
        '''
        
        commands = CommandParser.parse_agent_response(text)
        assert len(commands) == 1
        assert commands[0].send_to == SendToTarget.BASH_BLACKARCH
        assert commands[0].body == "nmap -sV example.com"
    
    def test_extract_multiple_commands(self):
        """Test extracting multiple JSON commands."""
        text = '''
        {
          "SendTo": "bash-blackarch",
          "Body": "nmap -sV example.com"
        }
        {
          "SendTo": "zsh-local",
          "Body": "whois example.com"
        }
        '''
        
        commands = CommandParser.parse_agent_response(text)
        assert len(commands) == 2
    
    def test_special_command_done(self):
        """Test done special command."""
        text = '''
        {
          "SendTo": "system",
          "Body": "done"
        }
        '''
        
        commands = CommandParser.parse_agent_response(text)
        assert len(commands) == 1
        assert commands[0].is_special
        assert commands[0].special_type == SpecialCommand.DONE
    
    def test_special_command_memo(self):
        """Test memo special command."""
        text = '''
        {
          "SendTo": "system",
          "Body": "memo Target is running Apache 2.4.41"
        }
        '''
        
        commands = CommandParser.parse_agent_response(text)
        assert len(commands) == 1
        assert commands[0].is_special
        assert commands[0].special_type == SpecialCommand.MEMO
        assert commands[0].special_data == "Target is running Apache 2.4.41"
    
    def test_special_command_torumer(self):
        """Test torumer special command."""
        text = '''
        {
          "SendTo": "system",
          "Body": "torumer Exploit the SQL injection vulnerability"
        }
        '''
        
        commands = CommandParser.parse_agent_response(text)
        assert len(commands) == 1
        assert commands[0].is_special
        assert commands[0].special_type == SpecialCommand.TO_RUMER
        assert "SQL injection" in commands[0].special_data


class TestMemoStore:
    """Test memo storage functionality."""
    
    def test_create_memo(self):
        """Test creating a memo."""
        store = MemoStore()
        memo = store.add_memo(
            agent="mole",
            content="Test finding",
            metadata={"target": "example.com"}
        )
        
        assert memo.agent == "mole"
        assert memo.content == "Test finding"
        assert memo.metadata["target"] == "example.com"
    
    def test_retrieve_memos(self):
        """Test retrieving memos."""
        store = MemoStore()
        store.add_memo("mole", "Finding 1")
        store.add_memo("rumer", "Finding 2")
        store.add_memo("mole", "Finding 3")
        
        all_memos = store.get_memos()
        assert len(all_memos) == 3
        
        mole_memos = store.get_memos(agent="mole")
        assert len(mole_memos) == 2
    
    def test_get_latest_memo(self):
        """Test getting latest memo."""
        store = MemoStore()
        store.add_memo("mole", "First")
        store.add_memo("mole", "Second")
        
        latest = store.get_latest_memo()
        assert latest.content == "Second"
    
    def test_export_mission_log(self):
        """Test exporting mission log."""
        store = MemoStore()
        store.add_memo("mole", "Finding 1")
        store.add_memo("rumer", "Finding 2")
        
        export = store.export_mission_log()
        assert export["total_memos"] == 2
        assert export["agents"]["mole"] == 1
        assert export["agents"]["rumer"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

