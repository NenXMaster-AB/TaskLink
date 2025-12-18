import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add auth token to requests
export function setAuthToken(token: string | null) {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common['Authorization']
  }
}

// User API
export const userApi = {
  async getCurrentUser() {
    const response = await api.get('/api/users/me')
    return response.data
  },

  async updateProfile(data: { full_name?: string }) {
    const response = await api.patch('/api/users/me', data)
    return response.data
  }
}

// Tasks API
export const tasksApi = {
  async getTasks() {
    const response = await api.get('/api/users/me/tasks')
    return response.data
  },

  async createTask(description: string, deviceId: number) {
    const response = await api.post('/api/tasks', {
      description,
      device_id: deviceId
    })
    return response.data
  }
}
