"""Custom tools for the To-Do Agent."""

from datetime import datetime
from typing import Optional
from agno.tools import tool

from app.database.models import Todo, Priority, Status, SessionLocal


@tool(description="Create a new to-do item in the database")
def create_todo(
    title: str,
    description: Optional[str] = None,
    due_date: Optional[str] = None,
    priority: str = "medium",
    status: str = "pending"
) -> dict:
    """
    Create a new to-do item in the database.
    
    Args:
        title: The title of the to-do item (required)
        description: A detailed description of the task
        due_date: The due date in ISO format (e.g., '2026-01-15T15:00:00')
        priority: Priority level - 'low', 'medium', or 'high'
        status: Status - 'pending', 'in_progress', or 'completed'
    
    Returns:
        A dictionary with the created to-do item details
    """
    db = SessionLocal()
    try:
        # Parse due date if provided
        parsed_due_date = None
        if due_date:
            try:
                parsed_due_date = datetime.fromisoformat(due_date.replace("Z", "+00:00"))
            except ValueError:
                # Try parsing common formats
                for fmt in ["%Y-%m-%d %H:%M", "%Y-%m-%d", "%d/%m/%Y %H:%M", "%d/%m/%Y"]:
                    try:
                        parsed_due_date = datetime.strptime(due_date, fmt)
                        break
                    except ValueError:
                        continue
        
        # Map priority and status strings to enums
        priority_map = {"low": Priority.LOW, "medium": Priority.MEDIUM, "high": Priority.HIGH}
        status_map = {"pending": Status.PENDING, "in_progress": Status.IN_PROGRESS, "completed": Status.COMPLETED}
        
        todo = Todo(
            title=title,
            description=description,
            due_date=parsed_due_date,
            priority=priority_map.get(priority.lower(), Priority.MEDIUM),
            status=status_map.get(status.lower(), Status.PENDING)
        )
        
        db.add(todo)
        db.commit()
        db.refresh(todo)
        
        return {
            "success": True,
            "message": f"Successfully created to-do: {title}",
            "todo": todo.to_dict()
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"Error creating to-do: {str(e)}"}
    finally:
        db.close()


@tool(description="List all to-do items from the database")
def list_todos() -> dict:
    """
    List all to-do items from the database.
    
    Returns:
        A dictionary with a list of all to-do items
    """
    db = SessionLocal()
    try:
        todos = db.query(Todo).all()
        return {
            "success": True,
            "count": len(todos),
            "todos": [todo.to_dict() for todo in todos]
        }
    except Exception as e:
        return {"success": False, "message": f"Error listing todos: {str(e)}"}
    finally:
        db.close()


@tool(description="Update a to-do item's status or details")
def update_todo(
    todo_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    due_date: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None
) -> dict:
    """
    Update an existing to-do item.
    
    Args:
        todo_id: The ID of the to-do to update (required)
        title: New title (optional)
        description: New description (optional)
        due_date: New due date in ISO format (optional)
        priority: New priority - 'low', 'medium', or 'high' (optional)
        status: New status - 'pending', 'in_progress', or 'completed' (optional)
    
    Returns:
        A dictionary with the updated to-do item details
    """
    db = SessionLocal()
    try:
        todo = db.query(Todo).filter(Todo.id == todo_id).first()
        if not todo:
            return {"success": False, "message": f"To-do with ID {todo_id} not found"}
        
        if title:
            todo.title = title
        if description:
            todo.description = description
        if due_date:
            try:
                todo.due_date = datetime.fromisoformat(due_date.replace("Z", "+00:00"))
            except ValueError:
                pass
        if priority:
            priority_map = {"low": Priority.LOW, "medium": Priority.MEDIUM, "high": Priority.HIGH}
            todo.priority = priority_map.get(priority.lower(), todo.priority)
        if status:
            status_map = {"pending": Status.PENDING, "in_progress": Status.IN_PROGRESS, "completed": Status.COMPLETED}
            todo.status = status_map.get(status.lower(), todo.status)
        
        db.commit()
        db.refresh(todo)
        
        return {
            "success": True,
            "message": f"Successfully updated to-do: {todo.title}",
            "todo": todo.to_dict()
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"Error updating to-do: {str(e)}"}
    finally:
        db.close()


@tool(description="Delete a to-do item from the database by ID")
def delete_todo(todo_id: int) -> dict:
    """
    Delete a to-do item from the database.
    
    Args:
        todo_id: The ID of the to-do to delete (required)
    
    Returns:
        A dictionary indicating success or failure
    """
    db = SessionLocal()
    try:
        todo = db.query(Todo).filter(Todo.id == todo_id).first()
        if not todo:
            return {"success": False, "message": f"To-do with ID {todo_id} not found"}
        
        title = todo.title
        db.delete(todo)
        db.commit()
        
        return {"success": True, "message": f"Successfully deleted to-do: {title}"}
    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"Error deleting to-do: {str(e)}"}
    finally:
        db.close()


@tool(description="Delete a to-do item by searching for its name/title")
def delete_todo_by_name(name: str) -> dict:
    """
    Delete a to-do item by searching for its name/title.
    
    Args:
        name: The name or title of the to-do to delete (can be partial match)
    
    Returns:
        A dictionary indicating success or failure
    """
    db = SessionLocal()
    try:
        # Search for todos that match the name (case-insensitive partial match)
        todos = db.query(Todo).filter(Todo.title.ilike(f"%{name}%")).all()
        
        if not todos:
            return {"success": False, "message": f"No to-do found matching '{name}'"}
        
        if len(todos) > 1:
            # Multiple matches - return them for user to choose
            matches = [{"id": t.id, "title": t.title} for t in todos]
            return {
                "success": False, 
                "message": f"Found {len(todos)} matching todos. Please be more specific.",
                "matches": matches
            }
        
        # Single match - delete it
        todo = todos[0]
        title = todo.title
        db.delete(todo)
        db.commit()
        
        return {"success": True, "message": f"Successfully deleted to-do: {title}"}
    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"Error deleting to-do: {str(e)}"}
    finally:
        db.close()

