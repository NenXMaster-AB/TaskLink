<template>
  <div class="login">
    <h1>Login to TaskLink</h1>
    <button @click="login" class="btn-primary">Sign In with Auth0</button>
  </div>
</template>

<script setup lang="ts">
import { useAuth0 } from '@auth0/auth0-vue'

const { loginWithRedirect } = useAuth0()

const login = () => {
  loginWithRedirect()
}
</script>

<style scoped>
.login {
  max-width: 400px;
  margin: 4rem auto;
  text-align: center;
}

.btn-primary {
  background: #4CAF50;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  margin-top: 1rem;
}

.btn-primary:hover {
  background: #45a049;
}
</style>
