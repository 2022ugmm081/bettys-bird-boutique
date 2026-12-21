import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from toolbox_core import ToolboxSyncClient

from .datastore import search_store_documents
from .search_agent import bird_search_tool

# Load environment variables from project/.env
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Configure short-term in-memory session storage for multi-turn conversations
session_service = InMemorySessionService()

# Connect to MCP Toolbox server to load the MySQL product pricing tool
TOOLBOX_URL = os.environ.get("TOOLBOX_URL", "http://127.0.0.1:5000").rstrip("/")
db_client = ToolboxSyncClient(TOOLBOX_URL)
get_product_price_tool = db_client.load_tool("get-product-price")

# Load root agent instructions
PROMPT_PATH = Path(__file__).parent / "agent-prompt.txt"
ROOT_INSTRUCTION = PROMPT_PATH.read_text(encoding="utf-8")

# Model selection justification:
# Selected gemini-3.5-flash for fast response latency, strong multi-turn context
# retention, and accurate tool routing across SQL, Vertex AI Search, and Google Search.
root_agent = Agent(
    name="bettys_bird_boutique_agent",
    model="gemini-3.5-flash",
    description="Customer service agent for Betty's Bird Boutique that answers questions about store details, bird care, and product pricing without taking online orders.",
    instruction=ROOT_INSTRUCTION,
    tools=[
        get_product_price_tool,
        search_store_documents,
        bird_search_tool,
    ],
)
