import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createAuth0 } from '@auth0/auth0-vue'
import './style.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)

// Log Auth0 configuration
console.log('[Main] Auth0 Config:', {
  domain: import.meta.env.VITE_AUTH0_DOMAIN,
  clientId: import.meta.env.VITE_AUTH0_CLIENT_ID,
  redirectUri: import.meta.env.VITE_AUTH0_REDIRECT_URI,
  audience: import.meta.env.VITE_AUTH0_AUDIENCE
})

app.use(createPinia())
app.use(router)
app.use(
  createAuth0({
    domain: import.meta.env.VITE_AUTH0_DOMAIN,
    clientId: import.meta.env.VITE_AUTH0_CLIENT_ID,
    authorizationParams: {
      redirect_uri: import.meta.env.VITE_AUTH0_REDIRECT_URI,
      audience: import.meta.env.VITE_AUTH0_AUDIENCE
    },
    cacheLocation: 'localstorage', // Persist auth state across page refreshes
    useRefreshTokens: true // Enable refresh tokens for better UX
  })
)

console.log('[Main] Auth0 plugin configured with cacheLocation: localstorage, useRefreshTokens: true')

app.mount('#app')
