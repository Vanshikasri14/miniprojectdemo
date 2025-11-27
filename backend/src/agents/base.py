"""Base agent class for all AutoML agents."""

from abc import ABC, abstractmethod
from typing import Any, Dict

from src.services.llm import OllamaLLMService


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    def __init__(self, llm_service: OllamaLLMService) -> None:
        """
        Initialize base agent.

        Args:
            llm_service: LLM service instance
        """
        self.llm = llm_service

    @abstractmethod
    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute agent logic.

        Args:
            state: Current workflow state

        Returns:
            Dict: Updated workflow state
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Agent name."""
        pass

    async def log(self, run_id: str, level: str, message: str, metadata: Dict[str, Any] = None) -> None:
        """
        Log agent activity.

        Args:
            run_id: Run identifier
            level: Log level (INFO, WARNING, ERROR)
            message: Log message
            metadata: Additional metadata
        """
        # Print to console for debugging (with flush to ensure it appears immediately)
        import sys
        print(f"[{self.name}] [{level}] {message}", file=sys.stderr, flush=True)
        
        # Save to database using asyncpg directly to avoid session issues
        try:
            import uuid
            from uuid import UUID
            from datetime import datetime
            import asyncpg
            from src.config import settings
            
            # Parse database URL
            db_url = settings.DATABASE_URL
            # Convert postgresql:// to postgresql+asyncpg:// if needed
            if db_url.startswith("postgresql://"):
                db_url = db_url.replace("postgresql://", "")
            
            # Extract connection params
            # Format: user:password@host:port/database
            parts = db_url.split("@")
            user_pass = parts[0].split(":")
            host_db = parts[1].split("/")
            host_port = host_db[0].split(":")
            
            # Connect and insert
            conn = await asyncpg.connect(
                user=user_pass[0],
                password=user_pass[1],
                host=host_port[0],
                port=int(host_port[1]) if len(host_port) > 1 else 5432,
                database=host_db[1]
            )
            
            try:
                await conn.execute(
                    """
                    INSERT INTO agent_logs (log_id, run_id, agent_name, log_level, message, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    """,
                    uuid.uuid4(),
                    UUID(run_id),
                    self.name,
                    level,
                    message,
                    datetime.utcnow()
                )
            finally:
                await conn.close()
                
        except Exception as e:
            print(f"[{self.name}] Logging error: {e}", file=sys.stderr, flush=True)
