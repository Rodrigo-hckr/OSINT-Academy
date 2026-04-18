import { useEffect, useRef } from 'react'
import { useAuthStore } from '@/store/authStore'
import { authService } from '@/services/authService'

const ACCESS_TOKEN_MS = 14 * 60 * 1000 // renovar 1 min antes del vencimiento (15 min)

export function useTokenRefresh() {
  const { setAuth, clearAuth, setLoading } = useAuthStore()
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  useEffect(() => {
    let mounted = true

    async function init() {
      setLoading(true)
      const result = await authService.refresh()

      if (!mounted) return

      if (result) {
        setAuth(result.user, result.accessToken)
        scheduleRefresh()
      } else {
        clearAuth()
      }
    }

    function scheduleRefresh() {
      if (intervalRef.current) clearInterval(intervalRef.current)
      intervalRef.current = setInterval(async () => {
        const result = await authService.refresh()
        if (result && mounted) {
          setAuth(result.user, result.accessToken)
        } else {
          clearAuth()
          if (intervalRef.current) clearInterval(intervalRef.current)
        }
      }, ACCESS_TOKEN_MS)
    }

    init()

    return () => {
      mounted = false
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [])
}
