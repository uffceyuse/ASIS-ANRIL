"""Memory storage system for ASIS:ANRIL."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from config import get_settings


@dataclass
class Memo:
    """A single memory entry."""
    id: str
    timestamp: str
    agent: str  # 'mole' or 'rumer'
    content: str
    mission_id: str
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert memo to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Memo':
        """Create memo from dictionary."""
        return cls(**data)


class MemoStore:
    """Storage and retrieval system for agent memories."""
    
    def __init__(self, mission_id: Optional[str] = None):
        """
        Initialize memo store.
        
        Args:
            mission_id: Optional mission ID. If not provided, a new one is generated.
        """
        self.settings = get_settings()
        self.mission_id = mission_id or str(uuid.uuid4())
        self.storage_path = self.settings.memory.memo_storage_path
        self.mission_file = self.storage_path / f"{self.mission_id}.json"
        self.memos: List[Memo] = []
        
        # Load existing memos if file exists
        if self.mission_file.exists():
            self._load_memos()
    
    def add_memo(
        self,
        agent: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Memo:
        """
        Add a new memo to storage.
        
        Args:
            agent: Agent name ('mole' or 'rumer')
            content: Memo content
            metadata: Optional metadata dictionary
            
        Returns:
            The created Memo object
        """
        memo = Memo(
            id=str(uuid.uuid4()),
            timestamp=datetime.now().isoformat(),
            agent=agent,
            content=content,
            mission_id=self.mission_id,
            metadata=metadata or {}
        )
        
        self.memos.append(memo)
        self._save_memos()
        
        return memo
    
    def get_memos(
        self,
        agent: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Memo]:
        """
        Retrieve memos from storage.
        
        Args:
            agent: Optional filter by agent name
            limit: Optional limit on number of memos to return
            
        Returns:
            List of Memo objects
        """
        memos = self.memos
        
        if agent:
            memos = [m for m in memos if m.agent == agent]
        
        if limit:
            memos = memos[-limit:]
        
        return memos
    
    def get_all_memos_text(self, agent: Optional[str] = None) -> str:
        """
        Get all memos as formatted text.
        
        Args:
            agent: Optional filter by agent name
            
        Returns:
            Formatted string of all memos
        """
        memos = self.get_memos(agent=agent)
        
        if not memos:
            return "No memos stored."
        
        text_parts = []
        for memo in memos:
            text_parts.append(
                f"[{memo.timestamp}] {memo.agent.upper()}: {memo.content}"
            )
        
        return "\n".join(text_parts)
    
    def get_latest_memo(self, agent: Optional[str] = None) -> Optional[Memo]:
        """
        Get the most recent memo.
        
        Args:
            agent: Optional filter by agent name
            
        Returns:
            Latest Memo or None if no memos exist
        """
        memos = self.get_memos(agent=agent)
        return memos[-1] if memos else None
    
    def clear_memos(self):
        """Clear all memos for this mission."""
        self.memos = []
        self._save_memos()
    
    def _save_memos(self):
        """Save memos to disk."""
        data = {
            'mission_id': self.mission_id,
            'created_at': datetime.now().isoformat(),
            'memos': [memo.to_dict() for memo in self.memos]
        }
        
        with open(self.mission_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _load_memos(self):
        """Load memos from disk."""
        try:
            with open(self.mission_file, 'r') as f:
                data = json.load(f)
                self.memos = [Memo.from_dict(m) for m in data.get('memos', [])]
        except Exception as e:
            print(f"Error loading memos: {e}")
            self.memos = []
    
    def export_mission_log(self) -> Dict[str, Any]:
        """
        Export complete mission log.
        
        Returns:
            Dictionary containing mission data
        """
        return {
            'mission_id': self.mission_id,
            'total_memos': len(self.memos),
            'agents': {
                'mole': len([m for m in self.memos if m.agent == 'mole']),
                'rumer': len([m for m in self.memos if m.agent == 'rumer'])
            },
            'memos': [memo.to_dict() for memo in self.memos],
            'exported_at': datetime.now().isoformat()
        }

