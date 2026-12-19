"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


import csv
from pathlib import Path


def _read_expense_claims() -> list[dict]:
    """Read all expense claims from the CSV file.
    
    Returns a list of dictionaries, one per claim, with all 9 fields from the CSV.
    Raises FileNotFoundError if the file doesn't exist, or an error if it can't be read.
    """
    claims_file = Path("data/expense_claims.csv")
    if not claims_file.exists():
        raise FileNotFoundError(f"Expense claims file not found: {claims_file}")
    
    try:
        with claims_file.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    except Exception as e:
        raise RuntimeError(f"Cannot read expense claims file: {e}") from e


class GetMyExpenseClaimsInput(BaseModel):
    """No inputs: the model cannot choose the employee."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the asker's expense claims, newest first.
    Each claim has these fields:
    - claim_id: the claim's ID, like "EXP-0033"
    - employee_id: the employee's ID, like "E017"
    - expense_date: the date of the expense, in YYYY-MM-DD format
    - vendor: the vendor name
    - category: the expense category (meal, local_conveyance, client_entertainment, etc.)
    - amount: the amount in rupees, as an integer
    - status: the claim status (pending, approved, etc.)
    - decided_by: who approved or rejected the claim (may be empty for pending claims)
    - submitted_on: when the claim was submitted, in YYYY-MM-DD format
    
    Claims are sorted by submitted_on date, newest first.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    all_claims = _read_expense_claims()
    
    # Filter to only the asker's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort by submitted_on date, newest first
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Convert amount from string to integer
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    return json.dumps(my_claims, ensure_ascii=False)

