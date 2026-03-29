import React, { useState, useEffect, useRef } from 'react'
import ChatInput from './components/ChatInput'
import MessageList from './components/MessageList'
import StatusIndicator from './components/StatusIndicator'
import ApiKeyModal from './components/ApiKeyModal'
import { checkKeys, sendMessage, saveKeys } from './api'

function App() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'agent',
      content: `Hi! I'm **WebCopilot** 🤖🐟\n\nI can help you:\n\n🌐 **Research the web** - Browse websites, search for information\n📋 **Save to Notion** - Create pages, add tasks, update databases\n🔄 **Both** - Research something and save results to Notion\n\nWhat would you like me to help you with?`,
      timestamp: new Date()
    }
  ])
  const [isLoading, setIsLoading] = useState(false)
  const [status, setStatus] = useState('ready')  // ready, thinking, browsing, saving
  const [showKeyModal, setShowKeyModal] = useState(false)
  const [hasKeys, setHasKeys] = useState(false)
  const messagesEndRef = useRef(null)

  // Check if keys are configured on load
  useEffect(() => {
    checkKeys().then(hasKeys => {
      setHasKeys(hasKeys)
      if (!hasKeys) {
        setShowKeyModal(true)
      }
    })
  }, [])

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSendMessage = async (content) => {
    // Add user message
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content,
      timestamp: new Date()
    }
    setMessages(prev => [...prev, userMessage])
    setIsLoading(true)
    setStatus('thinking')

    try {
      const response = await sendMessage(content)
      
      // Add agent response
      const agentMessage = {
        id: Date.now() + 1,
        role: 'agent',
        content: response.response,
        timestamp: new Date()
      }
      setMessages(prev => [...prev, agentMessage])
      setStatus('ready')
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        role: 'agent',
        content: `❌ Error: ${error.message}\n\nPlease check your API keys and try again.`,
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
      setStatus('ready')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSaveKeys = async (keys) => {
    const success = await saveKeys(keys)
    if (success) {
      setHasKeys(true)
      setShowKeyModal(false)
    }
    return success
  }

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="header-left">
          <span className="logo">🤖🐟</span>
          <h1>WebCopilot</h1>
        </div>
        <div className="header-right">
          <StatusIndicator status={status} />
          <button 
            className="settings-btn"
            onClick={() => setShowKeyModal(true)}
            title="API Settings"
          >
            ⚙️
          </button>
        </div>
      </header>

      {/* Main Chat Area */}
      <main className="main">
        <MessageList 
          messages={messages} 
          isLoading={isLoading}
          status={status}
        />
        <div ref={messagesEndRef} />
      </main>

      {/* Input Area */}
      <footer className="footer">
        <ChatInput 
          onSend={handleSendMessage}
          disabled={isLoading}
          placeholder={hasKeys 
            ? "Type your request... (e.g., 'Research AI trends and save to Notion')"
            : "Please configure API keys first..."
          }
        />
      </footer>

      {/* API Key Modal */}
      {showKeyModal && (
        <ApiKeyModal
          onClose={() => setShowKeyModal(false)}
          onSave={handleSaveKeys}
        />
      )}
    </div>
  )
}

export default App