import { useTokenRefresh } from '@/hooks/useTokenRefresh'
import { AppRouter } from '@/router'

function AppInit() {
  // Inicializa la sesión desde la cookie httpOnly al montar
  useTokenRefresh()
  return <AppRouter />
}

export default function App() {
  return <AppInit />
}
