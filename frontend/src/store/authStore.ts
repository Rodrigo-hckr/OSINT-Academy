import { create } from 'zustand'
import type { Role, User } from '@/types'

interface AuthState {
  user: User | null
  // Token vive SOLO en memoria — nunca localStorage ni sessionStorage
  token: string | null
  isLoading: boolean
  isInitialized: boolean

  setAuth: (user: User, token: string) => void
  clearAuth: () => void
  setLoading: (v: boolean) => void
  updateXP: (xp: number) => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isLoading: false,
  isInitialized: false,

  setAuth: (user, token) =>
    set({ user, token, isLoading: false, isInitialized: true }),

  clearAuth: () =>
    set({ user: null, token: null, isLoading: false, isInitialized: true }),

  setLoading: (v) => set({ isLoading: v }),

  updateXP: (xp) =>
    set((s) => ({ user: s.user ? { ...s.user, xp } : null })),
}))

// Selector helpers
export const selectUser = (s: AuthState) => s.user
export const selectToken = (s: AuthState) => s.token
export const selectRole = (s: AuthState): Role | null => s.user?.role ?? null
export const selectIsAdmin = (s: AuthState) => s.user?.role === 'admin'
