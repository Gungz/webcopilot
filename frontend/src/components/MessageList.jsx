import React from 'react'

function MessageList({ messages, isLoading, status }) {
  const getStatusText = () => {
    switch (status) {
      case 'thinking':
        return '🤔 Thinking...'
      case 'browsing':
        return '🌐 Browsing the web...'
      case 'saving':
        return '📋 Saving to Notion...'
      default:
        return 'Processing...'
    }
  }

  return (
    <div className="message-list">
      {messages.map((message) => (
        <div 
          key={message.id} 
          className={`message ${message.role}`}
        >
          <div className="message-avatar">
            {message.role === 'agent' ? '🤖' : '👤'}
          </div>
          <div className="message-content">
            {message.content}
          </div>
        </div>
      ))}
      
      {isLoading && (
        <div className="message agent">
          <div className="message-avatar">🤖</div>
          <div className="loading-message">
            <div className="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
            <span>{getStatusText()}</span>
          </div>
        </div>
      )}
    </div>
  )
}

export default MessageList