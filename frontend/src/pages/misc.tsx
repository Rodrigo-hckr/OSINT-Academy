import { useNavigate } from 'react-router-dom'

const errorStyle: React.CSSProperties = {
  minHeight: '100vh', display: 'flex', flexDirection: 'column',
  alignItems: 'center', justifyContent: 'center',
  gap: '1rem', fontFamily: 'var(--mono)', background: 'var(--bg)',
}

export function ForbiddenPage() {
  const navigate = useNavigate()
  return (
    <div style={errorStyle}>
      <span style={{ fontSize: 48, color: 'var(--red)' }}>⊘</span>
      <h1 style={{ color: 'var(--text)', fontSize: 20 }}>403 — Acceso denegado</h1>
      <p style={{ color: 'var(--text2)', fontSize: 13 }}>No tienes permisos para esta sección.</p>
      <button
        onClick={() => navigate('/')}
        style={{ marginTop: '1rem', padding: '8px 20px', background: 'var(--bg3)', border: '0.5px solid var(--border2)', borderRadius: 8, color: 'var(--text)', fontSize: 13, cursor: 'pointer', fontFamily: 'var(--mono)' }}
      >← Volver</button>
    </div>
  )
}

export function NotFoundPage() {
  const navigate = useNavigate()
  return (
    <div style={errorStyle}>
      <span style={{ fontSize: 48, color: 'var(--text3)' }}>◻</span>
      <h1 style={{ color: 'var(--text)', fontSize: 20 }}>404 — Ruta no encontrada</h1>
      <p style={{ color: 'var(--text2)', fontSize: 13 }}>La página que buscas no existe.</p>
      <button
        onClick={() => navigate('/')}
        style={{ marginTop: '1rem', padding: '8px 20px', background: 'var(--bg3)', border: '0.5px solid var(--border2)', borderRadius: 8, color: 'var(--text)', fontSize: 13, cursor: 'pointer', fontFamily: 'var(--mono)' }}
      >← Inicio</button>
    </div>
  )
}

export function ModulesPage() {
  const navigate = useNavigate()
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <h1 style={{ fontSize: 20, fontWeight: 700, color: 'var(--text)' }}>Todos los módulos</h1>
      <p style={{ fontSize: 13, color: 'var(--text2)', fontFamily: 'var(--mono)' }}>
        Explora el temario completo. Selecciona un módulo desde el Dashboard para iniciar.
      </p>
      <button onClick={() => navigate('/')} style={{ width: 'fit-content', padding: '8px 16px', background: 'var(--accent-dim)', border: '0.5px solid var(--accent)', borderRadius: 8, color: 'var(--accent)', fontSize: 13, cursor: 'pointer', fontFamily: 'var(--mono)' }}>
        ← Ir al Dashboard
      </button>
    </div>
  )
}

export function AdminPage() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <h1 style={{ fontSize: 20, fontWeight: 700, color: 'var(--text)' }}>Panel de administración</h1>
      <p style={{ fontSize: 13, color: 'var(--text2)', fontFamily: 'var(--mono)' }}>
        Gestión de usuarios, módulos, preguntas y estadísticas globales.
      </p>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 12 }}>
        {['Usuarios', 'Módulos', 'Preguntas', 'Audit log', 'Estadísticas', 'Badges'].map((s) => (
          <div key={s} style={{ background: 'var(--bg2)', border: '0.5px solid var(--border)', borderRadius: 12, padding: '1rem', fontSize: 14, color: 'var(--text)', fontFamily: 'var(--mono)' }}>
            {s}
          </div>
        ))}
      </div>
    </div>
  )
}
