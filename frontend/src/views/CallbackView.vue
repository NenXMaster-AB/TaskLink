<template>
  <div class="callback">
    <h2>{{ statusMessage }}</h2>
    <p v-if="error" class="error">{{ error }}</p>
    <p v-else>Please wait while we log you in.</p>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth0 } from '@auth0/auth0-vue'
import { useAuthStore } from '../stores/auth'
import { setAuthToken, userApi } from '../services/api'

const router = useRouter()
const { isAuthenticated, getAccessTokenSilently } = useAuth0()
const authStore = useAuthStore()

const statusMessage = ref('Processing authentication...')
const error = ref('')

onMounted(async () => {
  console.log('[Callback] Component mounted')

  // Wait for Auth0 SDK to fully initialize
  await new Promise(resolve => setTimeout(resolve, 500))

  console.log('[Callback] isAuthenticated:', isAuthenticated.value)

  try {
    if (isAuthenticated.value) {
      console.log('[Callback] User is authenticated, fetching token...')
      statusMessage.value = 'Fetching access token...'

      // Get access token from Auth0
      const token = await getAccessTokenSilently()
      console.log('[Callback] Token received:', token ? 'YES' : 'NO')
      console.log('[Callback] Token length:', token?.length)

      authStore.setAccessToken(token)
      setAuthToken(token)
      console.log('[Callback] Token stored in Pinia and API client')

      // Fetch user profile from backend
      console.log('[Callback] Fetching user profile from backend...')
      statusMessage.value = 'Loading your profile...'

      const response = await userApi.getCurrentUser()
      console.log('[Callback] User profile response:', response.data)

      authStore.setUser(response.data)
      console.log('[Callback] User stored in Pinia')

      // Redirect to dashboard
      statusMessage.value = 'Redirecting to dashboard...'
      console.log('[Callback] Redirecting to /dashboard')
      await router.push('/dashboard')
      console.log('[Callback] Navigation complete')
    } else {
      console.log('[Callback] User NOT authenticated, redirecting to home')
      error.value = 'Authentication failed. Redirecting...'
      await new Promise(resolve => setTimeout(resolve, 2000))
      await router.push('/')
    }
  } catch (err: any) {
    console.error('[Callback] Authentication error:', err)
    console.error('[Callback] Error details:', JSON.stringify(err, null, 2))

    error.value = err.message || 'An error occurred during authentication'
    statusMessage.value = 'Authentication Error'

    // Wait 3 seconds before redirecting so user can see error
    await new Promise(resolve => setTimeout(resolve, 3000))
    await router.push('/')
  }
})
</script>

<style scoped>
.callback {
  text-align: center;
  margin-top: 4rem;
}

.error {
  color: #f44336;
  font-weight: 500;
  margin-top: 1rem;
}
</style>
