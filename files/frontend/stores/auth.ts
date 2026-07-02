import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useApi } from '~/composables/useApi'

interface User {
  id: number
  email: string
  username: string
  first_name: string
  last_name: string
  phone?: string
  role: string
  avatar?: string
}

interface AuthState {
  user: User | null
  accessToken: string | null
  refreshToken: string | null
}

export const useAuthStore = defineStore('auth', () => {
  const state = ref<AuthState>({
    user: null,
    accessToken: null,
    refreshToken: null
  })

  const api = useApi()

  const isAuthenticated = computed(() => !!state.value.accessToken)
  const user = computed(() => state.value.user)
  const userRole = computed(() => state.value.user?.role)

  // Load from localStorage on init
  function loadFromStorage() {
    const stored = localStorage.getItem('auth')
    if (stored) {
      try {
        state.value = JSON.parse(stored)
      } catch (e) {
        console.error('Failed to parse auth state from localStorage', e)
      }
    }
  }

  // Save to localStorage
  function saveToStorage() {
    localStorage.setItem('auth', JSON.stringify(state.value))
  }

  // Clear storage
  function clearStorage() {
    localStorage.removeItem('auth')
  }

  // Register
  async function register(data: {
    email: string
    username: string
    first_name: string
    last_name: string
    phone?: string
    password: string
    password_confirm: string
  }) {
    const response = await api.post('/auth/register/', data)
    
    state.value = {
      user: response.user,
      accessToken: response.access,
      refreshToken: response.refresh
    }
    
    saveToStorage()
    return response
  }

  // Login
  async function login(email: string, password: string) {
    const response = await api.post('/auth/login/', { email, password })
    
    state.value = {
      user: response.user,
      accessToken: response.access,
      refreshToken: response.refresh
    }
    
    saveToStorage()
    return response
  }

  // Logout
  function logout() {
    state.value = {
      user: null,
      accessToken: null,
      refreshToken: null
    }
    clearStorage()
  }

  // Refresh token
  async function refreshToken() {
    if (!state.value.refreshToken) {
      throw new Error('No refresh token available')
    }

    const response = await api.post('/auth/token/refresh/', {
      refresh: state.value.refreshToken
    })

    state.value.accessToken = response.access
    if (response.refresh) {
      state.value.refreshToken = response.refresh
    }

    saveToStorage()
  }

  // Get profile
  async function getProfile() {
    const response = await api.get('/auth/profile/')
    state.value.user = response
    saveToStorage()
    return response
  }

  // Update profile
  async function updateProfile(data: Partial<User>) {
    const response = await api.patch('/auth/profile/', data)
    state.value.user = response
    saveToStorage()
    return response
  }

  // Initialize
  loadFromStorage()

  return {
    state,
    isAuthenticated,
    user,
    userRole,
    register,
    login,
    logout,
    refreshToken,
    getProfile,
    updateProfile
  }
})
