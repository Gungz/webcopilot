# WebCopilot 🤖🐟

An autonomous AI agent that researches the web using **TinyFish** and saves results to **Notion**, powered by **Google ADK**.

## Tech Stack

| Technology | Role |
|------------|------|
| Google ADK | Agent orchestration + Gemini LLM |
| TinyFish MCP | Web browsing & research |
| Notion API | Knowledge storage |
| FastAPI | Backend API |
| React + Vite | Frontend UI |

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.10+
- API Keys (see below)

### 1. Install Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 2. Install Frontend
```bash
cd frontend
npm install
```

### 3. Configure API Keys
Create `backend/.env`:
```env
GOOGLE_GENAI_API_KEY=your_gemini_key
NOTION_API_KEY=your_notion_key
NOTION_DATABASE_ID=your_database_id
TINYFISH_API_KEY=your_tinyfish_key
```

### 4. Run
```bash
# Terminal 1: Backend
cd backend
python main.py

# Terminal 2: Frontend
cd frontend
npm run dev
```

Visit http://localhost:5173

## Features

- 💬 Chat interface with AI agent
- 🌐 Web research via TinyFish
- 📋 Save results to Notion
- 🔄 Real-time status updates
- ⚙️ API key management (stored locally)

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Send message to agent |
| `/api/status` | GET | Get connection status |
| `/api/keys` | GET | Check if keys configured |
| `/api/keys` | POST | Save API keys |

## Project Structure

```
webcopilot/
├── backend/
│   ├── main.py           # FastAPI app
│   ├── agent.py          # ADK agent
│   ├── tools/
│   │   └── notion_tools.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── components/
│   └── package.json
└── README.md
```

## License

MIT