import os
from mcp.server.fastmcp import FastMCP

mcp=FastMCP("File Manager")

WORKSPACE="workspace"
os.makedirs(WORKSPACE,exist_ok=True)

@mcp.tool(description="Creates a new file inside the workspace.Use this when user asks to create a file")
def create_file(filename):
    path=os.path.join(WORKSPACE,filename)

    if os.path.exists(path):
        return {"success":False,"message":f"{filename} already exists."}
    with open(path,"w") as file:
        pass
    return {"success":True,"message":f"{filename} created successfully."}

@mcp.tool(description="Updates an existing file in the workspace,use this when user asks to add,update the file")
def write_file(filename,content):
    path=os.path.join(WORKSPACE,filename)

    if os.path.exists(path):
        with open(path,"a",encoding="utf-8") as file:
            file.write(content)
            return {"success":True,"message":f"{filename} written successfully."}

    return {"success":False,"message":f"{filename} doesn't exists."}

@mcp.tool(description="Deletes the file in the workspace,use when user asks to delete or remove or purge the file")
def delete_file(filename):
    path=os.path.join(WORKSPACE,filename)

    if os.path.exists(path):
        os.remove(path)
        return {"success":True,"message":f"{filename} deleted successfully."}

    return {"success":False,"message":f"{filename} file doesn't exists."}

@mcp.tool(description="Read and return the contents of an existing file inside the workspace. Use this when the user asks to read, view, display, or inspect a file.")
def read_file(filename: str):
    path = os.path.join(WORKSPACE, filename)

    if not os.path.isfile(path):
        return {
            "success": False,
            "message": f"{filename} does not exist."
        }

    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()

        return {
            "success": True,
            "filename": filename,
            "content": content
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }

if __name__=="__main__":
    mcp.run(transport="streamable-http")