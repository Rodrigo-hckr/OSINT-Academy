import { useState, type FormEvent } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import DOMPurify from 'dompurify'
import { authService } from '@/services/authService'
import { useAuthStore } from '@/store/authStore'
import styles from './LoginPage.module.css'

export function LoginPage() {
  const [email, setEmail]       = useState('')
  const [password, setPassword] = useState('')
  const [error, setError]       = useState('')
  const [loading, setLoading]   = useState(false)
  const { setAuth } = useAuthStore()
  const navigate = useNavigate()
  const location = useLocation()
  const from = (location.state as { from?: string })?.from ?? '/'

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError('')

    // Sanitizar con DOMPurify antes de enviar
    const cleanEmail    = DOMPurify.sanitize(email.trim().toLowerCase())
    const cleanPassword = DOMPurify.sanitize(password)

    if (!cleanEmail || !cleanPassword) {
      setError('Completa todos los campos')
      return
    }

    setLoading(true)
    try {
      const result = await authService.login({
        email: cleanEmail,
        password: cleanPassword,
      })
      setAuth(result.user, result.accessToken)
      navigate(from, { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Credenciales incorrectas')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.page}>
      <div className={styles.card}>
        <div className={styles.header}>
          <span className={styles.icon}>&gt;_</span>
          <h1 className={styles.title}>OSINT Academy</h1>
          <p className={styles.sub}>Plataforma educativa de ciberseguridad</p>
        </div>

        <form onSubmit={handleSubmit} className={styles.form} noValidate>
          <div className={styles.field}>
            <label htmlFor="email" className={styles.label}>Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="analyst@osint.dev"
              autoComplete="email"
              maxLength={254}
              required
              className={styles.input}
            />
          </div>

          <div className={styles.field}>
            <label htmlFor="password" className={styles.label}>Contraseña</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              autoComplete="current-password"
              maxLength={128}
              required
              className={styles.input}
            />
          </div>

          {error && <p className={styles.error}>{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className={styles.submit}
          >
            {loading ? 'Autenticando...' : 'Iniciar sesión →'}
          </button>
        </form>

        <p className={styles.hint}>
          Entorno seguro · JWT · HTTPS · Rate limited
        </p>
      </div>
    </div>
  )
}
