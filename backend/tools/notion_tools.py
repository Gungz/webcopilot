"""
Notion Tools for WebCopilot
Provides functions to interact with Notion API
"""
from typing import Optional, List, Dict, Any
import os

# This will be initialized with the actual Notion client when keys are available
_notion_client = None

def init_notion(api_key: str):
    """Initialize Notion client with API key"""
    global _notion_client
    try:
        from notion_client import Client
        _notion_client = Client(auth=api_key)
        return True
    except Exception as e:
        print(f"Failed to initialize Notion client: {e}")
        return False

def is_ready() -> bool:
    """Check if Notion client is initialized"""
    return _notion_client is not None

def create_page(title: str, content: str = "", database_id: Optional[str] = None) -> Dict[str, Any]:
    """Create a new page in Notion"""
    if not _notion_client:
        return {"error": "Notion client not initialized"}
    
    try:
        if database_id:
            # Create page in database
            page = _notion_client.pages.create(
                parent={"database_id": database_id},
                properties={
                    "Name": {
                        "title": [
                            {"text": {"content": title}}
                        ]
                    }
                },
                children=[
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [{"text": {"content": content}}]
                        }
                    }
                ]
            )
        else:
            # Create standalone page
            page = _notion_client.pages.create(
                parent={"page_id": os.getenv("NOTION_PARENT_PAGE_ID", "root")},
                properties={
                    "title": {
                        "title": [
                            {"text": {"content": title}}
                        ]
                    }
                },
                children=[
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [{"text": {"content": content}}]
                        }
                    }
                ]
            )
        
        return {"success": True, "page_id": page["id"], "url": page["url"]}
    except Exception as e:
        return {"error": str(e)}

def create_task(title: str, description: str = "", database_id: Optional[str] = None) -> Dict[str, Any]:
    """Create a task in Notion database"""
    if not _notion_client:
        return {"error": "Notion client not initialized"}
    
    if not database_id:
        database_id = os.getenv("NOTION_DATABASE_ID")
    
    if not database_id:
        return {"error": "No database ID provided"}
    
    try:
        task = _notion_client.pages.create(
            parent={"database_id": database_id},
            properties={
                "Name": {
                    "title": [
                        {"text": {"content": title}}
                    ]
                },
                "Status": {
                    "status": {"name": "Not started"}
                }
            },
            children=[
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"text": {"content": description}}]
                    }
                }
            ]
        )
        
        return {"success": True, "task_id": task["id"], "url": task["url"]}
    except Exception as e:
        return {"error": str(e)}

def search(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """Search for pages in Notion"""
    if not _notion_client:
        return [{"error": "Notion client not initialized"}]
    
    try:
        results = _notion_client.search(
            query=query,
            filter={"value": "page", "property": "object"},
            max_results=max_results
        )
        
        return [
            {
                "id": r["id"],
                "title": r["properties"].get("Name", {}).get("title", [{}])[0].get("text", {}).get("content", "Untitled"),
                "url": r["url"]
            }
            for r in results.get("results", [])
        ]
    except Exception as e:
        return [{"error": str(e)}]

def get_database_items(database_id: str) -> List[Dict[str, Any]]:
    """Get all items from a Notion database"""
    if not _notion_client:
        return [{"error": "Notion client not initialized"}]
    
    try:
        results = _notion_client.databases.query(database_id=database_id)
        
        items = []
        for r in results.get("results", []):
            title = r["properties"].get("Name", {}).get("title", [{}])
            items.append({
                "id": r["id"],
                "title": title[0].get("text", {}).get("content", "Untitled") if title else "Untitled",
                "url": r["url"]
            })
        
        return items
    except Exception as e:
        return [{"error": str(e)}]

def add_to_database(database_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Add a new entry to a Notion database"""
    if not _notion_client:
        return {"error": "Notion client not initialized"}
    
    try:
        # Build properties based on what's provided
        properties = {}
        
        if "title" in data:
            properties["Name"] = {
                "title": [{"text": {"content": data["title"]}}]
            }
        
        if "status" in data:
            properties["Status"] = {
                "status": {"name": data["status"]}
            }
        
        if "tags" in data:
            properties["Tags"] = {
                "multi_select": [{"name": tag} for tag in data["tags"]]
            }
        
        # Add any custom properties
        for key, value in data.items():
            if key not in ["title", "status", "tags"] and key not in properties:
                if isinstance(value, str):
                    properties[key] = {
                        "rich_text": [{"text": {"content": value}}]
                    }
        
        page = _notion_client.pages.create(
            parent={"database_id": database_id},
            properties=properties
        )
        
        return {"success": True, "page_id": page["id"], "url": page["url"]}
    except Exception as e:
        return {"error": str(e)}