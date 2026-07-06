// =============================================================================
// frontend/src/services/api.js
// =============================================================================
// Axios client — all HTTP calls to the FastAPI backend go through here.
// =============================================================================

import axios from 'axios'

// ---------------------------------------------------------------------------
// Base client
// ---------------------------------------------------------------------------
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 60_000,   // 60s — LLM calls can be slow on first cache miss
  headers: {
    'Content-Type': 'application/json',
  },
})

// ---------------------------------------------------------------------------
// Response interceptor — normalize errors
// ---------------------------------------------------------------------------
api.interceptors.response.use(
  (response) => response,
  (error) => {
    let message =
      error.response?.data?.detail ||
      error.response?.data?.error ||
      error.message ||
      'An unknown error occurred'

    if (typeof message === 'object') {
      message = JSON.stringify(message)
    }

    const err = new Error(message)
    err.status = error.response?.status
    err.raw = error
    return Promise.reject(err)
  }
)

const API_PREFIX = '/api/v1'

export const executeCode = async (code, language) => {
  const response = await api.post(`${API_PREFIX}/execute`, { code, language })
  return response.data
}

export const analyzeError = async (code, errorText, language) => {
  // Truncate error text to backend-supported maximum to avoid validation errors
  const safeErrorText = (errorText || '').slice(0, 100_000)
  const response = await api.post(`${API_PREFIX}/analyze-error`, {
    code,
    error_text: safeErrorText,
    language,
  })
  return response.data
}

export const getSupportedLanguages = async () => {
  const response = await api.get('/execute/supported-languages')
  return response.data
}

export const getCacheStats = async () => {
  const response = await api.get('/analyze-error/cache/stats')
  return response.data
}

export const healthCheck = async () => {
  const response = await api.get('/health')
  return response.data
}

export default api
