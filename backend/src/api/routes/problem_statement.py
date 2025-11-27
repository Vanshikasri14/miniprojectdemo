"""API routes for problem statement operations."""

import uuid
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.agents.problem_statement import ProblemStatementAgent
from src.api.dependencies import get_db, get_problem_statement_agent
from src.models.schemas import PSParseRequest, PSParseResponse, PSGenerateRequest, PSGenerateResponse

router = APIRouter(prefix="/ps", tags=["Problem Statement"])


@router.post("/parse", response_model=PSParseResponse)
async def parse_problem_statement(
    request: PSParseRequest,
    agent: ProblemStatementAgent = Depends(get_problem_statement_agent),
    db: AsyncSession = Depends(get_db),
) -> PSParseResponse:
    """
    Parse a user-provided problem statement.

    Args:
        request: Problem statement parse request
        agent: Problem Statement Agent instance
        db: Database session

    Returns:
        PSParseResponse: Parsed problem statement information
    """
    try:
        # Create initial state
        state = {
            "run_id": str(request.run_id),
            "mode": "ps_provided",
            "problem_statement": request.text,
            "preferences": request.preferences,
            "metadata": {}
        }

        # Parse problem statement
        updated_state = await agent.parse(state)

        # Return parsed information
        return PSParseResponse(
            task_type=updated_state["task_type"],
            domain=updated_state["domain"],
            target=updated_state["metadata"].get("target", ""),
            entities=updated_state["metadata"].get("entities", []),
            keywords=updated_state["metadata"].get("keywords", []),
            constraints=updated_state["metadata"].get("constraints", {}),
            plan=updated_state["metadata"].get("plan", {})
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse problem statement: {str(e)}")


@router.post("/generate", response_model=PSGenerateResponse)
async def generate_problem_statements(
    request: PSGenerateRequest,
    agent: ProblemStatementAgent = Depends(get_problem_statement_agent),
    db: AsyncSession = Depends(get_db),
) -> PSGenerateResponse:
    """
    Generate problem statement options for the user.

    Args:
        request: Problem statement generation request
        agent: Problem Statement Agent instance
        db: Database session

    Returns:
        PSGenerateResponse: Generated problem statement options
    """
    try:
        # Create initial state
        state = {
            "run_id": str(request.run_id),
            "mode": "ps_generate",
            "domain": request.domain,
            "goal": request.goal,
            "constraints": request.constraints,
            "metadata": {}
        }

        # Generate problem statements
        updated_state = await agent.generate(state)

        # Return generated options
        from src.models.schemas import PSOption
        
        options = [
            PSOption(**option)
            for option in updated_state["metadata"].get("ps_options", [])
        ]

        return PSGenerateResponse(options=options)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate problem statements: {str(e)}")


@router.post("/validate")
async def validate_problem_statement(
    problem_statement: str,
    agent: ProblemStatementAgent = Depends(get_problem_statement_agent),
) -> Dict[str, Any]:
    """
    Validate if a problem statement is suitable for AutoML.

    Args:
        problem_statement: Problem statement to validate
        agent: Problem Statement Agent instance

    Returns:
        Dict: Validation result
    """
    try:
        result = await agent.validate_problem_statement(problem_statement)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@router.post("/refine")
async def refine_problem_statement(
    problem_statement: str,
    feedback: str,
    agent: ProblemStatementAgent = Depends(get_problem_statement_agent),
) -> Dict[str, str]:
    """
    Refine a problem statement based on feedback.

    Args:
        problem_statement: Original problem statement
        feedback: Feedback for refinement
        agent: Problem Statement Agent instance

    Returns:
        Dict: Refined problem statement
    """
    try:
        refined = await agent.refine_problem_statement(problem_statement, feedback)
        return {"refined_statement": refined}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Refinement failed: {str(e)}")
