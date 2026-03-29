import React, { useState, useEffect } from 'react'

function ApiKeyModal({ onClose, onSave }) {
  const [keys, setKeys] = useState({
    google_key: localStorage.getItem('google_key') || '',
    notion_key: localStorage.getItem('notion_key') || '',
    notion_database_id: localStorage.getItem('notion_database_id') || '',
    tinyfish_key: localStorage.getItem('tinyfish_key') || ''
  })
  const [isSaving, setIsSaving] = useState(false)

  const handleChange = (e) => {
    setKeys({
      ...keys,
      [e.target.name]: e.target.value
    })
  }

  const handleSave = async () => {
    setIsSaving(true)
    
    // Save to localStorage
    localStorage.setItem('google_key', keys.google_key)
    localStorage.setItem('notion_key', keys.notion_key)
    localStorage.setItem('notion_database_id', keys.notion_database_id)
    localStorage.setItem('tinyfish_key', keys.tinyfish_key)
    
    const success = await onSave(keys)
    setIsSaving(false)
    
    if (success) {
      onClose()
    }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>⚙️ API Settings</h2>
        <p>Configure your API keys to enable WebCopilot's features.</p>

        <div className="form-group">
          <label>Google Gemini API Key *</label>
          <input
            type="password"
            name="google_key"
            value={keys.google_key}
            onChange={handleChange}
            placeholder="Enter your Gemini API key"
          />
          <div className="form-hint">
            Get it from <a href="https://aistudio.google.com/app/apikey" target="_blank" rel="noopener noreferrer">Google AI Studio</a>
          </div>
        </div>

        <div className="form-group">
          <label>Notion API Key</label>
          <input
            type="password"
            name="notion_key"
            value={keys.notion_key}
            onChange={handleChange}
            placeholder="secret_xxx... (Internal Integration Secret)"
          />
          <div className="form-hint">
            Get it from <a href="https://www.notion.so/my-integrations" target="_blank" rel="noopener noreferrer">Notion Integrations</a><br/>
            <strong>Note:</strong> You can also use MCP with automatic OAuth (coming soon!)
          </div>
        </div>

        <div className="form-group">
          <label>Notion Database ID</label>
          <input
            type="text"
            name="notion_database_id"
            value={keys.notion_database_id}
            onChange={handleChange}
            placeholder="Enter database ID for tasks"
          />
        </div>

        <div className="form-group">
          <label>TinyFish API Key</label>
          <input
            type="password"
            name="tinyfish_key"
            value={keys.tinyfish_key}
            onChange={handleChange}
            placeholder="Enter your TinyFish API key"
          />
          <div className="form-hint">
            Get it from <a href="https://tinyfish.ai" target="_blank" rel="noopener noreferrer">TinyFish Dashboard</a>
          </div>
        </div>

        <div className="modal-actions">
          <button className="modal-btn secondary" onClick={onClose}>
            Cancel
          </button>
          <button 
            className="modal-btn primary" 
            onClick={handleSave}
            disabled={isSaving || !keys.google_key}
          >
            {isSaving ? 'Saving...' : 'Save Keys'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default ApiKeyModal