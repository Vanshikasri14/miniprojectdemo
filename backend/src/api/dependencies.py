"""FastAPI dependencies."""

from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.agents.problem_statement import ProblemStatementAgent
from src.models.connection import get_async_db
from src.services.llm import llm_service
from src.services.storage import storage


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session dependency."""
    async for session in get_async_db():
        yield session


def get_problem_statement_agent() -> ProblemStatementAgent:
    """Get Problem Statement Agent dependency."""
    return ProblemStatementAgent(llm_service)


def get_storage_service():
    """Get storage service dependency."""
    return storage
