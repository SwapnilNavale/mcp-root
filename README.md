uv init

uv add fastmcp uvicorn

uv run server.py



# New Terminal semantic kernel client
uv add semantic-kernel python-dotenv

# New terminal langchain client
uv add langchain-mcp-adapters langgraph langchain-openai python-dotenv

# New terminal agent framework client
uv add autogen-agentchat autogen-ext[mcp] python-dotenv

# New terminal mcp client
uv add "mcp[cli]" httpx asyncio



# 2. Run the Inspector on a CUSTOM port to avoid the conflict entirely
PORT=7000 DANGEROUSLY_OMIT_AUTH=true 
npx @modelcontextprotocol/inspector uv run server.py

# python fastapi creation
# dependencies
 uv add fastapi

# run command
 uvicorn main:app --reload

 http://127.0.0.1:8000/?investment=1000&returns=1500

 python main.py