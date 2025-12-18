<template>
  <div class="home">
    <h1>Welcome to TaskLink</h1>
    <p>Delegate tasks from mobile to your desktop seamlessly.</p>

    <div v-if="!isAuthenticated" class="auth-section">
      <button @click="login" class="btn-primary">Login with Auth0</button>
    </div>

    <div v-else class="user-section">
      <p>Welcome back, {{ user?.name }}!</p>
      <router-link to="/dashboard" class="btn-primary">Go to Dashboard</router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAuth0 } from '@auth0/auth0-vue'

const { isAuthenticated, user, loginWithRedirect } = useAuth0()

const login = () => {
  loginWithRedirect()
}
</script>

<style scoped>
.home {
  max-width: 600px;
  margin: 2rem auto;
  text-align: center;
}

.auth-section, .user-section {
  margin-top: 2rem;
}

.btn-primary {
  background: #4CAF50;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  text-decoration: none;
  display: inline-block;
}

.btn-primary:hover {
  background: #45a049;
}
</style>
