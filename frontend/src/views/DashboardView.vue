<template>
  <div class="dashboard">
    <h1>Dashboard</h1>
    <div v-if="user" class="user-info">
      <img v-if="user.picture" :src="user.picture" alt="Profile" class="avatar" />
      <div>
        <h2>Welcome, {{ user.name }}!</h2>
        <p>{{ user.email }}</p>
      </div>
    </div>

    <div class="quick-actions">
      <router-link to="/tasks" class="btn-primary">View Tasks</router-link>
      <router-link to="/profile" class="btn-secondary">My Profile</router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAuth0 } from '@auth0/auth0-vue'

const { user } = useAuth0()
</script>

<style scoped>
.dashboard {
  max-width: 800px;
  margin: 2rem auto;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin: 2rem 0;
  padding: 1rem;
  background: #f5f5f5;
  border-radius: 8px;
}

.avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
}

.quick-actions {
  display: flex;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-primary, .btn-secondary {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  text-decoration: none;
  display: inline-block;
}

.btn-primary {
  background: #4CAF50;
  color: white;
}

.btn-secondary {
  background: #2196F3;
  color: white;
}
</style>
