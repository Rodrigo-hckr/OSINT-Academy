import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import type { Role } from '@/types'

const ROLE_RANK: Record<Role, number> = {
  guest: 0,
  student: 1,
  admin: 2,
}

interface AuthGuardProps {
  requiredRole?: Role
}

export function AuthGuard({ requiredRole }: AuthGuardProps) {
  const { user, token, isLoading, isInitialized } = useAuthStore()
  const location = useLocation()

  // Esperar a que el token refresh inicial termine
  if (!isInitialized || isLoading) {
    return (
      <div className="auth-loading">
        <div className="spinner" />
        <span>Verificando sesión...</span>
      </div>
    )
  }

  // No autenticado → /login guardando ruta de retorno
  if (!token || !user) {
    return (
      <Navigate
        to="/login"
        state={{ from: location.pathname }}
        replace
      />
    )
  }

  // Autenticado pero sin el rol mínimo → 403
  if (requiredRole && ROLE_RANK[user.role] < ROLE_RANK[requiredRole]) {
    return <Navigate to="/403" replace />
  }

  return <Outlet />
}
