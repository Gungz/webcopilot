import React from 'react'

function StatusIndicator({ status }) {
  const getStatusInfo = () => {
    switch (status) {
      case 'ready':
        return { text: 'Ready', className: 'ready' }
      case 'thinking':
        return { text: 'Thinking', className: 'thinking' }
      case 'browsing':
        return { text: 'Browsing', className: 'browsing' }
      case 'saving':
        return { text: 'Saving', className: 'saving' }
      default:
        return { text: 'Ready', className: 'ready' }
    }
  }

  const { text, className } = getStatusInfo()

  return (
    <div className={`status-indicator ${className}`}>
      <span className="status-dot"></span>
      <span className="status-text">{text}</span>
    </div>
  )
}

export default StatusIndicator