import { useState, useRef, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { labService } from '@/services/moduleService'
import { useAuthStore } from '@/store/authStore'
import styles from './LabPage.module.css'

interface TerminalLine {
  type: 'prompt' | 'output' | 'success' | 'error' | 'info' | 'highlight'
  text: string
}

const WELCOME: TerminalLine[] = [
  { type: 'success',   text: 'OSINT Academy Lab v2.4.1' },
  { type: 'info',      text: 'Entorno seguro y aislado — sin tráfico real' },
  { type: 'output',    text: '────────────────────────────────────────' },
  { type: 'highlight', text: 'Escribe "help" para ver los comandos disponibles.' },
  { type: 'output',    text: '' },
]

export function LabPage() {
  const { moduleId }      = useParams<{ moduleId: string }>()
  const { updateXP, user }= useAuthStore()
  const [lines, setLines] = useState<TerminalLine[]>(WELCOME)
  const [input, setInput] = useState('')
  const [history, setHistory] = useState<string[]>([])
  const [histIdx, setHistIdx] = useState(-1)
  const [objectives, setObjectives] = useState<Record<string, boolean>>({
    dork: false, whois: false, dns: false, shodan: false, meta: false,
  })
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef  = useRef<HTMLInputElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [lines])

  function addLines(newLines: TerminalLine[]) {
    setLines((prev) => [...prev, ...newLines, { type: 'output', text: '' }])
  }

  async function runCommand(raw: string) {
    const trimmed = raw.trim()
    if (!trimmed) return

    // Agregar al historial
    setHistory((h) => [trimmed, ...h].slice(0, 50))
    setHistIdx(-1)

    // Mostrar prompt
    addLines([{ type: 'prompt', text: `analyst@osint-lab:~$ ${trimmed}` }])

    const parts   = trimmed.split(/\s+/)
    const cmd     = parts[0].toLowerCase()
    const args    = parts.slice(1)

    // Sanitizar args — sin caracteres peligrosos
    const safeArgs = args.map((a) =>
      a.replace(/[;&|`$<>]/g, '').slice(0, 128)
    )

    try {
      // Enviar al backend sandbox (no ejecuta nada real)
      if (moduleId) {
        const result = await labService.runCommand(moduleId, {
          command: cmd,
          args: safeArgs,
          timestamp: new Date().toISOString(),
        })

        addLines(
          result.output.map((text) => ({
            type: result.isError ? 'error' : 'output',
            text,
          }) as TerminalLine)
        )

        if (result.xpEarned > 0) {
          updateXP((user?.xp ?? 0) + result.xpEarned)
        }

        if (result.objectivesCompleted.length > 0) {
          setObjectives((prev) => {
            const next = { ...prev }
            result.objectivesCompleted.forEach((o) => { next[o] = true })
            return next
          })
        }
      }
    } catch {
      addLines([{ type: 'error', text: `Error: comando no reconocido — "${cmd}". Escribe "help".` }])
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Enter') {
      runCommand(input)
      setInput('')
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      const idx = Math.min(histIdx + 1, history.length - 1)
      setHistIdx(idx)
      setInput(history[idx] ?? '')
    } else if (e.key === 'ArrowDown') {
      e.preventDefault()
      const idx = Math.max(histIdx - 1, -1)
      setHistIdx(idx)
      setInput(idx === -1 ? '' : history[idx])
    }
  }

  const completedCount = Object.values(objectives).filter(Boolean).length
  const totalObj = Object.keys(objectives).length

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div>
          <h1 className={styles.title}>Laboratorio Interactivo</h1>
          <p className={styles.subtitle}>// Simulador OSINT — entorno aislado</p>
        </div>
        <span className={styles.objBadge}>{completedCount}/{totalObj} objetivos</span>
      </header>

      <div className={styles.layout}>
        {/* Terminal */}
        <div className={styles.terminal} onClick={() => inputRef.current?.focus()}>
          <div className={styles.terminalBar}>
            <span className={styles.dot} style={{ background: '#ff5f57' }} />
            <span className={styles.dot} style={{ background: '#febc2e' }} />
            <span className={styles.dot} style={{ background: '#28c840' }} />
            <span className={styles.termTitle}>osint-lab :: sandbox</span>
          </div>

          <div className={styles.termBody}>
            {lines.map((line, i) => (
              <div key={i} className={`${styles.termLine} ${styles[line.type]}`}>
                {line.text}
              </div>
            ))}
            <div ref={bottomRef} />
          </div>

          <div className={styles.termInput}>
            <span className={styles.promptStatic}>analyst@osint-lab:~$</span>
            <input
              ref={inputRef}
              className={styles.inputField}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="escribe un comando..."
              autoComplete="off"
              spellCheck={false}
              maxLength={200}
            />
          </div>
        </div>

        {/* Sidebar */}
        <aside className={styles.sidebar}>
          <div className={styles.sideCard}>
            <h3 className={styles.sideTitle}>// Objetivos</h3>
            {Object.entries(objectives).map(([key, done]) => (
              <div key={key} className={styles.objective}>
                <span className={`${styles.check} ${done ? styles.done : ''}`}>
                  {done ? '✓' : ''}
                </span>
                <span className={styles.objLabel}>{OBJECTIVE_LABELS[key]}</span>
              </div>
            ))}
          </div>

          <div className={styles.sideCard}>
            <h3 className={styles.sideTitle}>// Herramientas Python</h3>
            <div className={styles.tags}>
              {['requests', 'BeautifulSoup', 'shodan', 'dnspython', 'python-whois', 'exifread'].map((t) => (
                <span key={t} className={styles.tag}>{t}</span>
              ))}
            </div>
          </div>

          <div className={styles.sideCard}>
            <h3 className={styles.sideTitle}>// OPSEC</h3>
            <p className={styles.opsecNote}>
              Usa VPN y VMs aisladas en investigaciones reales. Verifica el marco legal de tu jurisdicción antes de recopilar información.
            </p>
          </div>
        </aside>
      </div>
    </div>
  )
}

const OBJECTIVE_LABELS: Record<string, string> = {
  dork:   'Construir un Google Dork válido',
  whois:  'Realizar whois de un dominio',
  dns:    'Enumerar registros DNS',
  shodan: 'Consultar Shodan (simulado)',
  meta:   'Extraer metadatos de imagen',
}
