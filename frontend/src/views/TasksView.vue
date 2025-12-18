<template>
  <div class="tasks">
    <h1>My Tasks</h1>

    <div class="create-task">
      <h2>Create New Task</h2>
      <textarea
        v-model="newTaskDescription"
        placeholder="Describe your task..."
        rows="4"
      ></textarea>
      <button @click="createTask" class="btn-primary" :disabled="!newTaskDescription.trim()">
        Create Task
      </button>
    </div>

    <div class="tasks-list">
      <h2>Task List</h2>
      <p v-if="tasks.length === 0" class="empty-state">No tasks yet. Create one above!</p>
      <div v-for="task in tasks" :key="task.id" class="task-card">
        <div class="task-header">
          <span class="task-status" :class="task.status">{{ task.status }}</span>
          <span class="task-date">{{ formatDate(task.created_at) }}</span>
        </div>
        <p class="task-description">{{ task.description }}</p>
        <p v-if="task.result" class="task-result">Result: {{ task.result }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { tasksApi } from '../services/api'

const newTaskDescription = ref('')
const tasks = ref<any[]>([])

const loadTasks = async () => {
  try {
    const response = await tasksApi.getTasks()
    tasks.value = response.tasks || []
  } catch (error) {
    console.error('Failed to load tasks:', error)
  }
}

const createTask = async () => {
  try {
    await tasksApi.createTask(newTaskDescription.value, 1) // deviceId hardcoded for now
    newTaskDescription.value = ''
    await loadTasks()
  } catch (error) {
    console.error('Failed to create task:', error)
  }
}

const formatDate = (date: string) => {
  return new Date(date).toLocaleString()
}

onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.tasks {
  max-width: 800px;
  margin: 2rem auto;
}

.create-task {
  background: #f5f5f5;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 2rem;
}

.create-task textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-family: inherit;
  margin-bottom: 1rem;
}

.btn-primary {
  background: #4CAF50;
  color: white;
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
}

.btn-primary:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.task-card {
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1rem;
}

.task-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.task-status {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.875rem;
  font-weight: 500;
}

.task-status.pending {
  background: #FFF3CD;
  color: #856404;
}

.task-status.running {
  background: #D1ECF1;
  color: #0C5460;
}

.task-status.completed {
  background: #D4EDDA;
  color: #155724;
}

.task-status.failed {
  background: #F8D7DA;
  color: #721C24;
}

.empty-state {
  text-align: center;
  color: #666;
  padding: 2rem;
}
</style>
