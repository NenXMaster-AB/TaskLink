<template>
  <div id="app">
    <header class="app-header">
      <div class="container">
        <router-link to="/" class="logo">TaskLink</router-link>

        <nav v-if="isAuthenticated" class="nav">
          <router-link to="/dashboard">Dashboard</router-link>
          <router-link to="/tasks">Tasks</router-link>
          <router-link to="/profile">Profile</router-link>
        </nav>

        <div class="auth-section">
          <span v-if="isLoading">Loading...</span>
          <button v-else-if="!isAuthenticated" @click="login" class="btn-login">
            Login
          </button>
          <span v-else class="user-name">{{ user?.name }}</span>
        </div>
      </div>
    </header>

    <main class="app-main">
      <router-view />
    </main>

    <footer class="app-footer">
      <p>&copy; 2025 TaskLink. Built with Vue 3 + Auth0</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { useAuth0 } from '@auth0/auth0-vue'

const { isAuthenticated, isLoading, user, loginWithRedirect } = useAuth0()

const login = () => {
  loginWithRedirect()
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: #f9f9f9;
  color: #333;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.app-header {
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 1rem 0;
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  font-size: 1.5rem;
  font-weight: 700;
  color: #4CAF50;
  text-decoration: none;
}

.nav {
  display: flex;
  gap: 1.5rem;
}

.nav a {
  text-decoration: none;
  color: #666;
  font-weight: 500;
  transition: color 0.2s;
}

.nav a:hover,
.nav a.router-link-active {
  color: #4CAF50;
}

.auth-section {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.btn-login {
  background: #4CAF50;
  color: white;
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.btn-login:hover {
  background: #45a049;
}

.user-name {
  font-weight: 500;
  color: #333;
}

.app-main {
  flex: 1;
  padding: 2rem 0;
}

.app-footer {
  background: white;
  border-top: 1px solid #eee;
  padding: 1.5rem 0;
  text-align: center;
  color: #666;
  font-size: 0.875rem;
}
</style>
