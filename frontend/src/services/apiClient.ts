import { useAuthStore } from '@/store/authStore'
import type { ApiError } from '@/types'

const BASE = import.meta.env.VITE_API_URL ?? ''

class ApiClient {
  private async request<T>(
    path: string,
    init: RequestInit = {}
  ): Promise<T> {
    const token = useAuthStore.getState().token

    const res = await fetch(`${BASE}/api${path}`, {
      ...init,
      credentials: 'include', // envía refresh cookie httpOnly
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...init.headers,
      },
    })

    if (res.status === 401) {
      useAuthStore.getState().clearAuth()
      window.location.href = '/login'
      throw new Error('Unauthorized')
    }

    if (!res.ok) {
      const err: ApiError = await res.json().catch(() => ({
        detail: 'Error de servidor',
      }))
      throw new Error(err.detail)
    }

    return res.json() as Promise<T>
  }

  get<T>(path: string) {
    return this.request<T>(path)
  }

  post<T>(path: string, body?: unknown) {
    return this.request<T>(path, {
      method: 'POST',
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  put<T>(path: string, body?: unknown) {
    return this.request<T>(path, {
      method: 'PUT',
      body: body ? JSON.stringify(body) : undefined,
    })
  }

  delete<T>(path: string) {
    return this.request<T>(path, { method: 'DELETE' })
  }
}

export const api = new ApiClient()
