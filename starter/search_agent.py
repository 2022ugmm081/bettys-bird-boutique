from pathlib import Path
from google.adk.agents import Agent
from google.adk.tools import google_search
from google.adk.tools.agent_tool import AgentTool

PROMPT_PATH = Path(__file__).parent / "search-prompt.txt"
SEARCH_PROMPT = PROMPT_PATH.read_text(encoding="utf-8")

# Selected gemini-3.5-flash for low-latency grounded web search with reliable
# tool invocation and source attribution.
bird_search_agent = Agent(
    name="bird_web_search_agent",
    model="gemini-3.5-flash",
    description="Searches the web using Grounding with Google Search to answer general questions about bird species, care, and diets.",
    instruction=SEARCH_PROMPT,
    tools=[google_search],
)

bird_search_tool = AgentTool(agent=bird_search_agent)
