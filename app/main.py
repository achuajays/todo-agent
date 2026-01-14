"""FastAPI main application for the To-Do Agent."""

import os
import uvicorn
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List

from app.config import settings
from app.database.models import Todo, init_db, get_db
from app.schemas.todo import ChatInput, ChatResponse, TodoResponse
from app.agent.todo_agent import process_todo_request

# Get the project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="An AI-powered to-do application using Agno and Groq",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()


# Mount static files directory
static_path = os.path.join(PROJECT_ROOT, "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")


@app.get("/")
async def root():
    """Redirect to the static HTML page."""
    return RedirectResponse(url="/static/index.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": settings.app_name}


@app.post("/agent/chat", response_model=ChatResponse)
async def agent_chat(chat_input: ChatInput):
    """
    Create a to-do item via the AI agent.
    
    Accepts two inputs:
    - title: The title or subject of the task
    - details: Details including time, description, etc.
    
    The agent will parse the natural language input and create a to-do item.
    """
    try:
        response = process_todo_request(chat_input.title, chat_input.details)
        return ChatResponse(message=response, todo=None)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")


@app.get("/todos", response_model=List[TodoResponse])
async def list_all_todos(db: Session = Depends(get_db)):
    """
    List all to-do items from the database.
    
    Returns a list of all todos with their details.
    """
    todos = db.query(Todo).all()
    return todos


@app.get("/todos/{todo_id}", response_model=TodoResponse)
async def get_todo(todo_id: int, db: Session = Depends(get_db)):
    """
    Get a specific to-do item by ID.
    """
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
    return todo


@app.delete("/todos/{todo_id}")
async def delete_todo_endpoint(todo_id: int, db: Session = Depends(get_db)):
    """
    Delete a to-do item by ID.
    """
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found")
    
    db.delete(todo)
    db.commit()
    return {"message": f"Todo '{todo.title}' deleted successfully"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
