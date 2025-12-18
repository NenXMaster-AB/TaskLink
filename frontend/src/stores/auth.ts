import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface User {
  id: number
  auth0_user_id: string
  email: string
  full_name: string
  picture_url?: string
  email_verified: boolean
  is_active: boolean
}

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(null)

  function setUser(newUser: User | null) {
    user.value = newUser
  }

  function setAccessToken(token: string | null) {
    accessToken.value = token
  }

  function clearAuth() {
    user.value = null
    accessToken.value = null
  }

  return { user, accessToken, setUser, setAccessToken, clearAuth }
})
