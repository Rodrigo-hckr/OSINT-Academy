// RankingPage.tsx
import { useEffect, useState } from 'react'
import { leaderboardService } from '@/services/moduleService'
import { useAuthStore } from '@/store/authStore'
import type { LeaderboardEntry } from '@/types'

export function RankingPage() {
  const { user } = useAuthStore()
  const [entries, setEntries] = useState<LeaderboardEntry[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    leaderboardService.get().then((r) => {
      setEntries(r.items)
      setLoading(false)
    })
  }, [])

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div>
        <h1 style={{ fontSize: 20, fontWeight: 700, color: 'var(--text)', letterSpacing: '-0.02em' }}>
          Ranking Global
        </h1>
        <p style={{ fontSize: 11, fontFamily: 'var(--mono)', color: 'var(--text3)', marginTop: 2 }}>
          // clasificación por XP acumulado
        </p>
      </div>

      <div style={{
        background: 'var(--bg2)', border: '0.5px solid var(--border)',
        borderRadius: 'var(--radius-lg)', overflow: 'hidden',
      }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '0.5px solid var(--border)' }}>
              {['#', 'Operador', 'Rango', 'XP'].map((h) => (
                <th key={h} style={{
                  textAlign: 'left', padding: '0.625rem 1rem',
                  fontSize: 10, fontFamily: 'var(--mono)',
                  color: 'var(--text3)', letterSpacing: '0.05em',
                  textTransform: 'uppercase',
                }}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={4} style={{ padding: '1rem', fontFamily: 'var(--mono)', fontSize: 12, color: 'var(--text2)' }}>Cargando...</td></tr>
            ) : entries.map((e) => {
              const isMe = e.userId === user?.id
              const rankColor = e.rank === 1 ? '#f59e0b' : e.rank === 2 ? '#94a3b8' : e.rank === 3 ? '#cd7c3e' : 'var(--text2)'
              return (
                <tr key={e.userId} style={{
                  borderBottom: '0.5px solid var(--border)',
                  background: isMe ? 'var(--accent-dim)' : 'transparent',
                }}>
                  <td style={{ padding: '0.625rem 1rem', fontFamily: 'var(--mono)', fontWeight: 600, color: rankColor }}>
                    {String(e.rank).padStart(2, '0')}
                  </td>
                  <td style={{ padding: '0.625rem 1rem', fontSize: 13, color: isMe ? 'var(--accent)' : 'var(--text)', fontWeight: isMe ? 600 : 400 }}>
                    {e.username} {isMe ? '← tú' : ''}
                  </td>
                  <td style={{ padding: '0.625rem 1rem', fontSize: 10, fontFamily: 'var(--mono)', color: 'var(--text3)' }}>
                    {e.role.toUpperCase()}
                  </td>
                  <td style={{ padding: '0.625rem 1rem', fontFamily: 'var(--mono)', color: 'var(--accent)', fontWeight: 500 }}>
                    {e.xp.toLocaleString()}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
