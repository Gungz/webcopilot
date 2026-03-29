"""
WebCopilot Backend - FastAPI Server
Using Notion MCP for Notion integration (no custom integration needed!)
"""
import os
import asyncio
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="WebCopilot API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ DATA MODELS ============

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    status: str

class KeysRequest(BaseModel):
    google_key: Optional[str] = None
    notion_key: Optional[str] = None
    notion_database_id: Optional[str] = None
    tinyfish_key: Optional[str] = None

class KeysResponse(BaseModel):
    has_keys: bool

# ============ AGENT STATE ============

class AgentState:
    def __init__(self):
        self.keys = {
            "google_key": None,
            "notion_key": None,
            "notion_database_id": None,
            "tinyfish_key": None
        }
        self.is_ready = False

    def load_keys(self):
        self.keys["google_key"] = os.getenv("GOOGLE_GENAI_API_KEY")
        self.keys["notion_key"] = os.getenv("NOTION_API_KEY")
        self.keys["notion_database_id"] = os.getenv("NOTION_DATABASE_ID")
        self.keys["tinyfish_key"] = os.getenv("TINYFISH_API_KEY")
        self.is_ready = bool(self.keys.get("google_key"))
        return self.is_ready

    def save_keys(self, keys: dict):
        for key, value in keys.items():
            if value:
                self.keys[key] = value
                env_key = {
                    "google_key": "GOOGLE_GENAI_API_KEY",
                    "notion_key": "NOTION_API_KEY",
                    "notion_database_id": "NOTION_DATABASE_ID",
                    "tinyfish_key": "TINYFISH_API_KEY"
                }.get(key, key)
                
                env_path = Path(__file__).parent / ".env"
                existing = ""
                if env_path.exists():
                    existing = env_path.read_text()
                
                lines = existing.split("\n") if existing else []
                new_lines = []
                found = False
                for line in lines:
                    if line.startswith(f"{env_key}="):
                        new_lines.append(f"{env_key}={value}")
                        found = True
                    elif line.strip():
                        new_lines.append(line)
                if not found:
                    new_lines.append(f"{env_key}={value}")
                
                env_path.write_text("\n".join(new_lines))
        
        self.is_ready = bool(self.keys.get("google_key"))

agent_state = AgentState()
agent_state.load_keys()

# ============ NOTION MCP CONNECTION ============

async def get_notion_mcp_tools():
    """
    Connect to Notion MCP server and get tools.
    
    The Notion MCP server handles OAuth automatically:
    - URL: https://mcp.notion.com/mcp
    - User authenticates directly with their Notion account
    - No integration registration needed!
    """
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        
        # Notion MCP server parameters
        # This connects to Notion's hosted MCP server
        server_params = StdioServerParameters(
            command="npx",
            args=["-y", "@notionhq/notion-mcp"],
            env={
                # MCP server will handle OAuth via NOTION_TOKEN
                # For development, we can use a token or let it handle OAuth
                "NOTION_TOKEN": os.getenv("NOTION_API_KEY", "")
            }
        )
        
        async with stdio_client(server_params) as (read, write):
            session = ClientSession(read, write)
            await session.initialize()
            
            # Get available tools from Notion MCP
            tools = await session.list_tools()
            return tools.tools
    except Exception as e:
        print(f"Error connecting to Notion MCP: {e}")
        return []

# ============ ROUTES ============

@app.get("/")
async def root():
    return {"message": "WebCopilot API", "version": "1.0.0"}

@app.get("/api/status")
async def get_status():
    return {
        "ready": agent_state.is_ready,
        "has_google": bool(agent_state.keys.get("google_key")),
        "notion_connected": bool(agent_state.keys.get("notion_key")),
        "has_tinyfish": bool(agent_state.keys.get("tinyfish_key")),
    }

@app.get("/api/keys", response_model=KeysResponse)
async def get_keys_status():
    return KeysResponse(has_keys=agent_state.is_ready)

@app.post("/api/keys")
async def save_keys(keys: KeysRequest):
    agent_state.save_keys(keys.model_dump(exclude_none=True))
    return {"success": True, "ready": agent_state.is_ready}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - processes user message through ADK agent
    """
    if not agent_state.is_ready:
        raise HTTPException(
            status_code=400,
            detail="Google API key not configured. Please set your keys first."
        )
    
    user_message = request.message.strip()
    message_lower = user_message.lower()
    
    # Handle Notion commands
    if "notion" in message_lower:
        if not agent_state.keys.get("notion_key"):
            return ChatResponse(
                response="📋 To use Notion, you need to set your Notion API key.\n\n"
                        "**Option 1: API Key (Quick)**\n"
                        "1. Go to https://www.notion.so/my-integrations\n"
                        "2. Create a new integration\n"
                        "3. Copy the Internal Integration Secret\n"
                        "4. Paste it in Settings → Notion API Key\n\n"
                        "**Option 2: MCP (Recommended)**\n"
                        "Use the Notion MCP server: `https://mcp.notion.com/mcp`\n"
                        "(Coming soon - automatic OAuth!)",
                status="success"
            )
        
        # Notion is configured - show what would happen with MCP
        if "create" in message_lower and "page" in message_lower:
            return ChatResponse(
                response="✅ Notion API key found!\n\n"
                        "I can create a page in Notion using the MCP tool.\n"
                        "**This feature is coming soon!**\n\n"
                        "The MCP connection will handle OAuth automatically.",
                status="success"
            )
        
        if "help" in message_lower:
            return ChatResponse(
                response="🤖 **Notion Commands**\n\n"
                        "• 'Create a page in Notion' - Create a new page\n"
                        "• 'Search Notion for [query]' - Search your workspace\n"
                        "• 'List databases' - Show all databases\n\n"
                        "⚠️ MCP integration coming soon!",
                status="success"
            )
    
    # Handle TinyFish commands
    if any(word in message_lower for word in ["research", "search", "browse"]):
        if not agent_state.keys.get("tinyfish_key"):
            return ChatResponse(
                response="🌐 Web research with TinyFish is not yet configured.\n\n"
                        "Add your TinyFish API key in settings to enable web research!",
                status="success"
            )
        
        return ChatResponse(
            response=f"🌐 **Research Mode**\n\n"
                    f"Searching the web for: \"{user_message}\"\n\n"
                    f"*TinyFish MCP integration coming soon!*",
            status="success"
        )
    
    # Help command
    if "help" in message_lower:
        return ChatResponse(
            response="""🤖 **WebCopilot Commands**

**🌐 Web Research**
- "Research [topic]"
- "Search for [something]"

**📋 Notion Integration**
- "Create a page in Notion"
- "Search Notion for [query]"
- "List my databases"

**🔧 Settings**
- Click ⚙️ to configure API keys

What would you like me to do?""",
            status="success"
        )
    
    # Default response
    return ChatResponse(
        response=f"📝 I received: \"{user_message}\"\n\n"
                f"I can help you with:\n"
                f"- 🌐 **Web research** using TinyFish\n"
                f"- 📋 **Notion** pages and databases\n"
                f"- 🔄 **Combined tasks**\n\n"
                f"What would you like me to do?",
        status="success"
    )

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)