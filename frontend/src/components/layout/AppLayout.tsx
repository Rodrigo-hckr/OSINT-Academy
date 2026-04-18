import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { authService } from '@/services/authService'
import styles from './AppLayout.module.css'

export function AppLayout() {
  const { user } = useAuthStore()
  const navigate = useNavigate()

  async function handleLogout() {
    await authService.logout()
    navigate('/login')
  }

  const xpPct = Math.min(100, Math.floor(((user?.xp ?? 0) % 500) / 5))
  const rank = getRank(user?.xp ?? 0)

  return (
    <div className={styles.layout}>
      <aside className={styles.sidebar}>
        <div className={styles.logo}>
          <span className={styles.logoIcon}>&gt;_</span>
          <span className={styles.logoText}>OSINT Academy</span>
          <span className={styles.logoBadge}>v2.4</span>
        </div>

        <div className={styles.userCard}>
          <div className={styles.userAvatar}>
            {user?.username?.[0]?.toUpperCase() ?? '?'}
          </div>
          <div className={styles.userInfo}>
            <span className={styles.userName}>{user?.username}</span>
            <span className={styles.userRole}>{rank}</span>
          </div>
        </div>

        <div className={styles.xpSection}>
          <div className={styles.xpBar}>
            <div className={styles.xpFill} style={{ width: `${xpPct}%` }} />
          </div>
          <span className={styles.xpLabel}>{user?.xp ?? 0} XP</span>
        </div>

        <nav className={styles.nav}>
          <span className={styles.navLabel}>Navegación</span>
          <NavLink to="/"        className={navClass} end>◈ Dashboard</NavLink>
          <NavLink to="/modules" className={navClass}>◻ Módulos</NavLink>
          <NavLink to="/ranking" className={navClass}>◆ Ranking</NavLink>
          {user?.role === 'admin' && (
            <NavLink to="/admin" className={navClass}>⬡ Admin</NavLink>
          )}
        </nav>

        <button className={styles.logoutBtn} onClick={handleLogout}>
          ← Cerrar sesión
        </button>
      </aside>

      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  )
}

const navClass = ({ isActive }: { isActive: boolean }) =>
  isActive ? `${styles.navItem} ${styles.active}` : styles.navItem

function getRank(xp: number): string {
  if (xp >= 4000) return 'MASTER'
  if (xp >= 2000) return 'EXPERT'
  if (xp >= 1000) return 'SENIOR'
  if (xp >= 300)  return 'ANALYST'
  return 'RECRUIT'
}
