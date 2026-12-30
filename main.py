
from dotenv import load_dotenv
from langchain.tools import tool
from typing import Dict, Any
from tavily import TavilyClient
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import HumanMessage
from pprint import pprint
from pydantic import BaseModel, Field

load_dotenv()

tavily_client = TavilyClient()

@tool
def web_search(query: str) -> Dict[str, Any]:
    """Search the web for information."""
    return tavily_client.search(query)

class RecipeSuggestion(BaseModel):
    name: str = Field(description="Name of the recipe")
    description: str = Field(description="Short summary of how to make it")


class RecipeResponse(BaseModel):
    recipes: list[RecipeSuggestion] = Field(
        description="Recipe suggestions based on the user's leftover ingredients"
    )


system_prompt = """
You are a personal chef. The user will give you a list of
ingredients they have left over in their house.

Using the web search tool, search the web for recipes that
can be made with the ingredients they have.

Return recipe suggestions and eventually the recipe
instructions to the user, if requested.
"""

agent = create_agent(
    model="gpt-4.1-mini",
    tools=[web_search],
    system_prompt=system_prompt,
    checkpointer=InMemorySaver(),
    response_format=RecipeResponse
)

config = {"configurable": {"thread_id": "1"}}

response = agent.invoke(
    {
        "messages": [
            HumanMessage(
                content="I have some leftover chicken and rice. What can I make?"
            )
        ]
    },
    config
)

print(response["structured_response"])
