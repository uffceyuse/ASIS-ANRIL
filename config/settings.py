"""Configuration management for ASIS:ANRIL system."""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class XAIConfig(BaseModel):
    """XAI API configuration."""
    api_key: str = Field(default_factory=lambda: os.getenv('XAI_API_KEY', ''))
    model: str = Field(default_factory=lambda: os.getenv('XAI_MODEL', 'grok-beta'))
    api_base: str = Field(default_factory=lambda: os.getenv('XAI_API_BASE', 'https://api.x.ai/v1'))


class DockerConfig(BaseModel):
    """Docker configuration."""
    container_name: str = Field(default_factory=lambda: os.getenv('BLACKARCH_CONTAINER_NAME', 'blackarch-full'))
    image: str = Field(default_factory=lambda: os.getenv('BLACKARCH_IMAGE', 'blackarch/blackarch:latest'))


class SystemConfig(BaseModel):
    """System configuration."""
    local_shell: str = Field(default_factory=lambda: os.getenv('LOCAL_SHELL', 'zsh'))
    max_parallel_terminals: int = Field(default_factory=lambda: int(os.getenv('MAX_PARALLEL_TERMINALS', '10')))
    terminal_timeout: int = Field(default_factory=lambda: int(os.getenv('TERMINAL_TIMEOUT', '300')))


class MemoryConfig(BaseModel):
    """Memory and storage configuration."""
    memo_storage_path: Path = Field(default_factory=lambda: Path(os.getenv('MEMO_STORAGE_PATH', './data/memos')))
    mission_log_path: Path = Field(default_factory=lambda: Path(os.getenv('MISSION_LOG_PATH', './data/missions')))


class AgentConfig(BaseModel):
    """Agent configuration."""
    mole_temperature: float = Field(default_factory=lambda: float(os.getenv('MOLE_TEMPERATURE', '0.7')))
    rumer_temperature: float = Field(default_factory=lambda: float(os.getenv('RUMER_TEMPERATURE', '0.8')))
    max_tokens: int = Field(default_factory=lambda: int(os.getenv('MAX_TOKENS', '4096')))


class Settings(BaseModel):
    """Main settings class."""
    xai: XAIConfig = Field(default_factory=XAIConfig)
    docker: DockerConfig = Field(default_factory=DockerConfig)
    system: SystemConfig = Field(default_factory=SystemConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    
    def __init__(self, **data):
        super().__init__(**data)
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure required directories exist."""
        self.memory.memo_storage_path.mkdir(parents=True, exist_ok=True)
        self.memory.mission_log_path.mkdir(parents=True, exist_ok=True)


# Singleton instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings singleton."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

