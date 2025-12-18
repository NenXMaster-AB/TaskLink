<template>
  <div class="profile">
    <h1>My Profile</h1>

    <div v-if="user" class="profile-card">
      <img v-if="user.picture" :src="user.picture" alt="Profile" class="avatar-large" />

      <div class="profile-info">
        <div class="field">
          <label>Name:</label>
          <span>{{ user.name }}</span>
        </div>
        <div class="field">
          <label>Email:</label>
          <span>{{ user.email }}</span>
        </div>
        <div class="field">
          <label>Email Verified:</label>
          <span>{{ user.email_verified ? 'Yes' : 'No' }}</span>
        </div>
      </div>

      <button @click="logout" class="btn-danger">Logout</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAuth0 } from '@auth0/auth0-vue'
import { useAuthStore } from '../stores/auth'

const { user, logout: auth0Logout } = useAuth0()
const authStore = useAuthStore()

const logout = () => {
  authStore.clearAuth()
  auth0Logout({ logoutParams: { returnTo: window.location.origin } })
}
</script>

<style scoped>
.profile {
  max-width: 600px;
  margin: 2rem auto;
}

.profile-card {
  background: #f5f5f5;
  padding: 2rem;
  border-radius: 8px;
  text-align: center;
}

.avatar-large {
  width: 128px;
  height: 128px;
  border-radius: 50%;
  margin-bottom: 1.5rem;
}

.profile-info {
  text-align: left;
  margin: 2rem 0;
}

.field {
  display: flex;
  justify-content: space-between;
  padding: 0.75rem 0;
  border-bottom: 1px solid #ddd;
}

.field label {
  font-weight: 600;
}

.btn-danger {
  background: #f44336;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  margin-top: 1rem;
}

.btn-danger:hover {
  background: #da190b;
}
</style>
