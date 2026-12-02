from fastapi import FastAPI
from dotenv import load_dotenv
from pydantic import BaseModel
import uvicorn
from langchain_mcp_adapters.client import MultiServerMCPClient
from contextlib import asynccontextmanager
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage

load_dotenv()

client=MultiServerMCPClient(
    {
        "File Manager":{
            "transport":"streamable_http",
            "url":"http://127.0.0.1:8000/mcp"
        },
        "SQL Operations Server":{
            "transport":"streamable_http",
            "url":"http://127.0.0.1:8001/mcp"
        }
    }
)

@asynccontextmanager
async def lifespan(app:FastAPI):
    app.state.tools=await client.get_tools()
    yield

app = FastAPI(lifespan=lifespan)

system_prompt="""
        You are an AI File and Database Manager.

        - Use available MCP tools to perform file and database operations.
        - Never claim an operation succeeded without checking its actual tool result.
        - Never fabricate file contents or database records.
        - Never execute destructive database operations without confirmation.
        - Treat tool errors as failures and report them accurately.
        - Do not perform tasks unrelated to file or database management.
        - Before INSERT or UPDATE, inspect the target table schema using describe_table if its columns are unknown.
        - Never invent column names.
        - Use SQLite-compatible syntax only.
        - Never use DESCRIBE or SHOW TABLES.
        - If a query fails because of an invalid column, inspect the schema before retrying."""

class QueryRequest(BaseModel):
    query:str

@app.post("/query")
async def fileManager(request:QueryRequest):
    tools=app.state.tools

    print("REGISTERED TOOLS:")

    for tool in tools:
        print(tool.name, "-", tool.description)
    
    print("\n")

    llm=ChatOllama(
        model="qwen3.5:latest",
        temperature=0,
    )

    agent=create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt,
    )

    result = await agent.ainvoke({
        "messages": [{"role": "user", "content": request.query}]
    })

    operations = []
    pending_calls = {}

    for msg in result["messages"]:

        if isinstance(msg, AIMessage):
            for call in msg.tool_calls:
                pending_calls[call["id"]] = {
                    "toolCall": call["name"],
                    "arguments": call["args"],
                    "result": None
                }

        elif isinstance(msg, ToolMessage):
            operation = pending_calls.get(msg.tool_call_id)

            if operation:
                operation["result"] = msg.content
                operations.append(operation)

    response = {
        "task": request.query,
        "operations": operations
    }

    return response


if __name__=="__main__":
    uvicorn.run(app,host="0.0.0.0",port=4089)