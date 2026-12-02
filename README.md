# Local MCP – MultiServerMCPClient AI Agent

An AI agent built with **LangChain, Ollama and Model Context Protocol (MCP)** that connects to multiple independent MCP servers using `MultiServerMCPClient`.

The project demonstrates how a single AI agent can access different tools across multiple MCP servers, allowing it to perform file management and database operations through natural language instructions.

## Architecture

The application uses two independent MCP servers connected to a single LangChain agent.

```text
                  User Request
                       |
                       v
               FastAPI Application
                       |
                       v
                LangChain Agent
                 (Ollama Qwen)
                       |
                       v
              MultiServerMCPClient
                 /           \
                /             \
               v               v
        File Manager       SQL Operations
          MCP Server        MCP Server
          Port 8000         Port 8001
               |               |
               v               v
          File System       SQLite Database
```

## Features

### File Manager MCP Server

Provides tools for managing files inside the configured workspace.

| Tool | Description |
|---|---|
| `create_file` | Create a new empty file |
| `write_file` | Write content to a file |
| `read_file` | Read existing file contents |
| `delete_file` | Delete an existing file |

### SQL Operations MCP Server

Provides tools for interacting with an SQLite database.

| Tool | Description |
|---|---|
| `list_tables` | List available database tables |
| `describe_table` | Inspect table columns and structure |
| `execute_query` | Execute SQL queries against the database |

### MultiServerMCPClient

- Connects to multiple independent MCP servers.
- Retrieves tools exposed by each server.
- Makes tools from different servers available to one LangChain agent.
- Allows the agent to coordinate operations across multiple services.

## Technologies Used

- Python
- LangChain
- LangChain MCP Adapters
- Model Context Protocol (MCP)
- MultiServerMCPClient
- Ollama
- Qwen 3.5
- FastAPI
- SQLite
- Pydantic

## Configuration

The application connects to both MCP servers using Streamable HTTP transport.

| MCP Server | Endpoint |
|---|---|
| File Manager | `http://127.0.0.1:8000/mcp` |
| SQL Operations | `http://127.0.0.1:8001/mcp` |

The FastAPI application exposes the agent through an API endpoint, with interactive documentation available through Swagger UI.

## Example Requests

The agent accepts natural language requests such as:

**File Operations**
- Create a file named `demo.txt`.
- Write content into `demo.txt`.
- Read the contents of `demo.txt`.
- Delete `demo.txt`.

**Database Operations**
- List all available tables.
- Describe the structure of the users table.
- Retrieve records from the users table.
- Insert a new user into the database.

**Combined Operations**

- Retrieve records from the database and save them into a text file.
- Use database results as input for file operations.

## Execution Flow

1. The user submits a request through the FastAPI application.
2. The LangChain agent interprets the request.
3. The agent selects the appropriate MCP tools.
4. MultiServerMCPClient provides access to tools from both servers.
5. The selected MCP server executes the requested operation.
6. Tool results are returned to the agent.
7. The application returns the final response along with individual tool calls and their results.

## Getting Started

### Prerequisites

- Python 3.13
- Ollama installed and running.
- Qwen 3.5 model available through Ollama.
- Required Python packages installed.

### Running the Application

Start the two MCP servers independently, then start the FastAPI application.

Make sure both MCP server endpoints are accessible before sending requests to the agent.

Open the FastAPI Swagger documentation to interact with the application.

## Project Goals

This project explores building extensible AI agents using Model Context Protocol.

By separating tools into independent MCP servers, additional capabilities can be integrated without putting every operation into a single server.

**One AI Agent. Multiple MCP Servers. One Unified Toolset.**
