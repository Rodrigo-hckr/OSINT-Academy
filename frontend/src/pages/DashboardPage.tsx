import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'
import { moduleService } from '@/services/moduleService'
import type { Module, UserProgress } from '@/types'
import styles from './DashboardPage.module.css'

export function DashboardPage() {
  const { user } = useAuthStore()
  const navigate = useNavigate()
  const [modules, setModules]   = useState<Module[]>([])
  const [progress, setProgress] = useState<Record<string, UserProgress>>({})
  const [loading, setLoading]   = useState(true)

  useEffect(() => {
    async function load() {
      try {
        const mods = await moduleService.list()
        setModules(mods)
        const progMap: Record<string, UserProgress> = {}
        await Promise.all(
          mods.map(async (m) => {
            const p = await moduleService.progress(m.id)
            progMap[m.id] = p
          })
        )
        setProgress(progMap)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const completedCount = Object.values(progress).filter(
    (p) => p.percentComplete === 100
  ).length

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div>
          <h1 className={styles.title}>
            Bienvenido, {user?.username}
          </h1>
          <p className={styles.subtitle}>// osint_recon_framework :: {getRank(user?.xp ?? 0)}</p>
        </div>
      </header>

      <div className={styles.statsGrid}>
        <StatCard label="XP total"     value={String(user?.xp ?? 0)} sub="experiencia acumulada" />
        <StatCard label="Módulos"      value={`${completedCount}/${modules.length}`} sub="completados" />
        <StatCard label="Racha"        value={String(user?.streak ?? 0)} sub="días consecutivos" />
        <StatCard label="Rango"        value={getRank(user?.xp ?? 0)} sub="nivel actual" />
      </div>

      <section>
        <h2 className={styles.sectionTitle}>Módulos disponibles</h2>
        {loading ? (
          <p className={styles.loading}>Cargando módulos...</p>
        ) : (
          <div className={styles.modulesGrid}>
            {modules.map((m) => (
              <ModuleCard
                key={m.id}
                module={m}
                progress={progress[m.id]}
                onStart={() => navigate(`/quiz/${m.id}`)}
                onLab={() => navigate(`/lab/${m.id}`)}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

function StatCard({ label, value, sub }: { label: string; value: string; sub: string }) {
  return (
    <div className={styles.statCard}>
      <span className={styles.statLabel}>{label}</span>
      <span className={styles.statValue}>{value}</span>
      <span className={styles.statSub}>{sub}</span>
    </div>
  )
}

function ModuleCard({
  module: m,
  progress: p,
  onStart,
  onLab,
}: {
  module: Module
  progress: UserProgress | undefined
  onStart: () => void
  onLab: () => void
}) {
  const pct = p?.percentComplete ?? 0
  const status = pct === 100 ? 'completed' : pct > 0 ? 'in-progress' : 'available'
  const statusLabel = { completed: 'COMPLETADO', 'in-progress': 'EN CURSO', available: 'DISPONIBLE' }[status]

  return (
    <div className={`${styles.moduleCard} ${styles[status]}`}>
      <div className={styles.moduleHeader}>
        <span className={styles.moduleSlug}>{m.slug}</span>
        <span className={`${styles.statusBadge} ${styles[status]}`}>{statusLabel}</span>
      </div>
      <h3 className={styles.moduleName}>{m.title}</h3>
      <p className={styles.moduleDesc}>{m.description}</p>
      <div className={styles.moduleFooter}>
        <span className={styles.difficulty}>{m.difficulty}</span>
        <span className={styles.xpReward}>+{m.xpReward} XP</span>
      </div>
      <div className={styles.progressBar}>
        <div className={styles.progressFill} style={{ width: `${pct}%` }} />
      </div>
      <div className={styles.moduleActions}>
        <button className={styles.btnQuiz} onClick={onStart}>Quiz</button>
        <button className={styles.btnLab}  onClick={onLab}>Laboratorio</button>
      </div>
    </div>
  )
}

function getRank(xp: number): string {
  if (xp >= 4000) return 'MASTER'
  if (xp >= 2000) return 'EXPERT'
  if (xp >= 1000) return 'SENIOR'
  if (xp >= 300)  return 'ANALYST'
  return 'RECRUIT'
}
