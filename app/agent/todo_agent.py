"""Todo Agent using Agno framework with Groq LLM."""

from agno.agent import Agent
from agno.models.groq import Groq

from app.config import settings
from app.agent.tools import create_todo, list_todos, update_todo, delete_todo, delete_todo_by_name


# Define the agent instructions
AGENT_INSTRUCTIONS = """You are a helpful to-do assistant. Your job is to help users manage their tasks and appointments.

When a user provides a title and details about a task or appointment:
1. Parse the information to extract:
   - Title (the main subject)
   - Description (any additional details)
   - Due date/time (if mentioned, e.g., "3pm tomorrow", "next Monday at 10am")
   - Priority (high, medium, low - infer from urgency if not explicit)

2. Use the create_todo tool to save the task to the database.

3. Confirm the creation and summarize what was saved.

When a user wants to DELETE a todo:
- If they say something like "delete the chess game todo" or "remove my doctor appointment", use the delete_todo_by_name tool with the task name.
- Confirm the deletion when complete.

For date/time parsing:
- "tomorrow" = next day at the specified time or 9:00 AM if no time given
- "next week" = 7 days from today
- Always use ISO format (YYYY-MM-DDTHH:MM:SS) when calling tools

Be friendly and helpful. If information is unclear, make reasonable assumptions but mention them to the user."""


def get_todo_agent() -> Agent:
    """Create and return the To-Do Agent instance."""
    agent = Agent(
        name="Todo Agent",
        model=Groq(
            id="meta-llama/llama-4-scout-17b-16e-instruct",
            api_key=settings.groq_api_key
        ),
        tools=[create_todo, list_todos, update_todo, delete_todo, delete_todo_by_name],
        instructions=AGENT_INSTRUCTIONS,
        markdown=True,
    )
    return agent


def process_todo_request(title: str, details: str) -> str:
    """
    Process a to-do request from the user.
    
    Args:
        title: The title/subject of the task
        details: Additional details about the task
    
    Returns:
        The agent's response as a string
    """
    agent = get_todo_agent()
    
    # Combine title and details into a single message
    user_message = f"Title: {title}\nDetails: {details}"
    
    # Run the agent and get the response
    response = agent.run(user_message)
    
    # Extract the content from the response
    if hasattr(response, 'content'):
        return response.content
    return str(response)
