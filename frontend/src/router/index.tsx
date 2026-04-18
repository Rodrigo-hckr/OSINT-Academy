import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import { AuthGuard } from '@/components/AuthGuard'
import { AppLayout } from '@/components/layout/AppLayout'
import { LoginPage }     from '@/pages/LoginPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { QuizPage }      from '@/pages/QuizPage'
import { LabPage }       from '@/pages/LabPage'
import { RankingPage }   from '@/pages/RankingPage'
import { ModulesPage, AdminPage, NotFoundPage, ForbiddenPage } from '@/pages/misc'

const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  { path: '/403',   element: <ForbiddenPage /> },
  { path: '*',      element: <NotFoundPage /> },
  {
    element: <AuthGuard />,
    children: [{ element: <AppLayout />, children: [
      { path: '/',        element: <DashboardPage /> },
      { path: '/modules', element: <ModulesPage /> },
      { path: '/ranking', element: <RankingPage /> },
    ]}],
  },
  {
    element: <AuthGuard requiredRole="student" />,
    children: [{ element: <AppLayout />, children: [
      { path: '/quiz/:moduleId', element: <QuizPage /> },
      { path: '/lab/:moduleId',  element: <LabPage /> },
    ]}],
  },
  {
    element: <AuthGuard requiredRole="admin" />,
    children: [{ element: <AppLayout />, children: [
      { path: '/admin', element: <AdminPage /> },
    ]}],
  },
])

export function AppRouter() {
  return <RouterProvider router={router} />
}
