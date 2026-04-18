import { api } from './apiClient'
import { useAuthStore } from '@/store/authStore'
import type { AuthTokens, User } from '@/types'

interface LoginPayload {
  email: string
  password: string
}

interface LoginResponse extends AuthTokens {
  user: User
}

export const authService = {
  async login(payload: LoginPayload): Promise<LoginResponse> {
    // Sanitizar inputs antes de enviar
    const sanitized = {
      email: payload.email.trim().toLowerCase().slice(0, 254),
      password: payload.password.slice(0, 128),
    }
    return api.post<LoginResponse>('/auth/login', sanitized)
  },

  async logout(): Promise<void> {
    try {
      await api.post('/auth/logout')
    } finally {
      useAuthStore.getState().clearAuth()
    }
  },

  // Renueva el access token usando la cookie httpOnly de refresh
  async refresh(): Promise<LoginResponse | null> {
    try {
      return await api.post<LoginResponse>('/auth/refresh')
    } catch {
      return null
    }
  },

  async me(): Promise<User> {
    return api.get<User>('/auth/me')
  },
}
