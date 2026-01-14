# To-Do AI Agent

![To-Do AI Agent Banner](assets/banner.png)

An AI-powered to-do application built with Agno, Groq, FastAPI, and SQLite.

## Features

- 🤖 **AI-Powered**: Uses Groq's `meta-llama/llama-4-scout-17b-16e-instruct` model via Agno framework
- 📝 **Natural Language**: Create and delete todos from natural language descriptions
- 🗄️ **Persistent Storage**: SQLite database for todo items
- 🚀 **FastAPI Backend**: RESTful API endpoints
- 🌐 **Web Interface**: Modern dark-themed HTML frontend

## Architecture

### System Overview

```mermaid
flowchart TB
    subgraph Client["🌐 Client Layer"]
        UI["HTML Frontend"]
        API["REST API Clients"]
    end

    subgraph Server["⚡ FastAPI Server"]
        FE["FastAPI Endpoints"]
        Static["Static Files"]
    end

    subgraph Agent["🤖 AI Agent Layer"]
        Agno["Agno Agent"]
        Tools["Custom Tools"]
        Groq["Groq LLM API"]
    end

    subgraph Data["🗄️ Data Layer"]
        SQLite["SQLite Database"]
    end

    UI --> FE
    API --> FE
    FE --> Static
    FE --> Agno
    Agno --> Groq
    Agno --> Tools
    Tools --> SQLite
    FE --> SQLite
```

### Agent Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as FastAPI
    participant A as Agno Agent
    participant G as Groq LLM
    participant T as Tools
    participant D as SQLite

    U->>F: POST /agent/chat
    F->>A: Process request
    A->>G: Send prompt + tools
    G->>A: Tool call decision
    A->>T: Execute tool
    T->>D: CRUD operation
    D->>T: Result
    T->>A: Tool response
    A->>G: Continue with result
    G->>A: Final response
    A->>F: Return message
    F->>U: JSON response
```

### Project Structure

```
todo-agent/
├── main.py              # Entry point (python main.py)
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── assets/
│   └── banner.png       # Project banner
├── static/
│   └── index.html       # Web interface
└── app/
    ├── main.py          # FastAPI app & endpoints
    ├── config.py        # Settings & env vars
    ├── database/
    │   └── models.py    # SQLAlchemy Todo model
    ├── agent/
    │   ├── tools.py     # CRUD tools for agent
    │   └── todo_agent.py # Agno + Groq agent
    └── schemas/
        └── todo.py      # Pydantic schemas
```

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   copy .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

4. **Open the web interface**: http://localhost:8000

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Redirect to web interface |
| GET | `/health` | Health check |
| POST | `/agent/chat` | Create/delete todo via AI |
| GET | `/todos` | List all todos |
| GET | `/todos/{id}` | Get specific todo |
| DELETE | `/todos/{id}` | Delete a todo |

## Example Usage

### Create a todo via AI:
```bash
curl -X POST http://localhost:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"title": "Doctor Appointment", "details": "I have an appointment at 3pm tomorrow"}'
```

### Delete a todo via AI:
```bash
curl -X POST http://localhost:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"title": "Delete", "details": "the chess game todo"}'
```

### List all todos:
```bash
curl http://localhost:8000/todos
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| AI Framework | [Agno](https://agno.com) |
| LLM Provider | [Groq](https://groq.com) |
| Backend | FastAPI |
| Database | SQLite + SQLAlchemy |
| Frontend | HTML/CSS/JavaScript |
