/**
 * API helper functions for WebCopilot frontend
 */

const API_BASE = '/api'

/**
 * Check if API keys are configured
 */
export async function checkKeys() {
  try {
    const response = await fetch(`${API_BASE}/keys`)
    const data = await response.json()
    return data.has_keys
  } catch (error) {
    console.error('Failed to check keys:', error)
    return false
  }
}

/**
 * Get current status
 */
export async function getStatus() {
  try {
    const response = await fetch(`${API_BASE}/status`)
    return await response.json()
  } catch (error) {
    console.error('Failed to get status:', error)
    return { ready: false }
  }
}

/**
 * Save API keys
 */
export async function saveKeys(keys) {
  try {
    const response = await fetch(`${API_BASE}/keys`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(keys)
    })
    return response.ok
  } catch (error) {
    console.error('Failed to save keys:', error)
    return false
  }
}

/**
 * Send a message to the agent
 */
export async function sendMessage(message) {
  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ message })
    })
    
    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.detail || 'Failed to send message')
    }
    
    return await response.json()
  } catch (error) {
    console.error('Failed to send message:', error)
    throw error
  }
}