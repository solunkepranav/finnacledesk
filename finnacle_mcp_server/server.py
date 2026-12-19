"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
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


class GetMyExpenseClaimsInput(BaseModel):
    """Empty input model: this tool takes no parameters."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. The employee identity comes from the system, not from the AI model.
    
    Returns: a JSON array of expense claim objects, newest first (most recently submitted first).
    Each claim has these fields:
    - claim_id: string, the unique claim identifier (e.g. "EXP-0033")
    - employee_id: string, the employee who made the claim (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format, when the expense occurred
    - vendor: string, the vendor or merchant name
    - category: string, the expense category (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: number, the expense amount in rupees
    - status: string, the claim status (e.g. "pending", "approved")
    - decided_by: string, who approved or rejected (may be empty for pending claims)
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted
    
    Returns an empty array [] if the employee has no claims.
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read and parse the CSV file
    with open("data/expense_claims.csv", "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        all_claims = list(reader)
    
    # Filter claims for this employee only
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort by submitted_on date, newest first (descending)
    my_claims_sorted = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)
    
    # Convert amounts from strings to numbers
    claims_with_numbers = []
    for claim in my_claims_sorted:
        claim_copy = claim.copy()
        claim_copy["amount"] = int(claim["amount"])
        claims_with_numbers.append(claim_copy)
    
    return json.dumps(claims_with_numbers, ensure_ascii=False)
