import { useEffect, useState, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { quizService } from '@/services/moduleService'
import { useAuthStore } from '@/store/authStore'
import type { Question, AttemptAnswer } from '@/types'
import styles from './QuizPage.module.css'

export function QuizPage() {
  const { moduleId } = useParams<{ moduleId: string }>()
  const navigate = useNavigate()
  const { updateXP, user } = useAuthStore()

  const [questions, setQuestions] = useState<Question[]>([])
  const [current, setCurrent]     = useState(0)
  const [answers, setAnswers]     = useState<AttemptAnswer[]>([])
  const [selected, setSelected]   = useState<string | null>(null)
  const [revealed, setRevealed]   = useState(false)
  const [timeLeft, setTimeLeft]   = useState(90)
  const [loading, setLoading]     = useState(true)
  const [finished, setFinished]   = useState(false)
  const [totalXP, setTotalXP]     = useState(0)

  useEffect(() => {
    if (!moduleId) return
    quizService.questions(moduleId).then((qs) => {
      setQuestions(qs)
      setLoading(false)
    })
  }, [moduleId])

  // Countdown timer
  useEffect(() => {
    if (loading || revealed || finished) return
    if (timeLeft <= 0) { handleTimeout(); return }
    const t = setTimeout(() => setTimeLeft((v) => v - 1), 1000)
    return () => clearTimeout(t)
  }, [timeLeft, loading, revealed, finished])

  const handleTimeout = useCallback(() => {
    if (revealed) return
    const q = questions[current]
    const correctOpt = q.options.find((o) => o.isCorrect)!
    recordAnswer(correctOpt.id, false, 90)
    setRevealed(true)
  }, [questions, current, revealed])

  function recordAnswer(optionId: string, isCorrect: boolean, timeSpent: number) {
    setAnswers((prev) => [
      ...prev,
      {
        questionId: questions[current].id,
        selectedOptionId: optionId,
        isCorrect,
        timeSpentSeconds: timeSpent,
      },
    ])
  }

  function selectAnswer(optionId: string, isCorrect: boolean) {
    if (revealed) return
    setSelected(optionId)
    setRevealed(true)
    const spent = 90 - timeLeft
    recordAnswer(optionId, isCorrect, spent)

    if (isCorrect) {
      const xp = Math.max(5, Math.floor(timeLeft / 3) + questions[current].xpReward)
      setTotalXP((v) => v + xp)
    }
  }

  async function next() {
    if (current + 1 >= questions.length) {
      // Enviar al backend
      if (moduleId) {
        const attempt = await quizService.submit(moduleId, { answers })
        updateXP((user?.xp ?? 0) + attempt.xpEarned)
        setTotalXP(attempt.xpEarned)
      }
      setFinished(true)
      return
    }
    setCurrent((v) => v + 1)
    setSelected(null)
    setRevealed(false)
    setTimeLeft(90)
  }

  if (loading) return <div className={styles.loading}>Cargando preguntas...</div>
  if (finished) return <FinishedScreen xp={totalXP} onBack={() => navigate('/')} />

  const q = questions[current]
  const letters = ['A', 'B', 'C', 'D']

  return (
    <div className={styles.page}>
      <header className={styles.quizHeader}>
        <span className={styles.counter}>Pregunta {current + 1} / {questions.length}</span>
        <span className={`${styles.timer} ${timeLeft <= 15 ? styles.timerWarning : ''}`}>
          {String(Math.floor(timeLeft / 60)).padStart(2, '0')}:{String(timeLeft % 60).padStart(2, '0')}
        </span>
      </header>

      <div className={styles.progressBar}>
        <div
          className={styles.progressFill}
          style={{ width: `${((current + 1) / questions.length) * 100}%` }}
        />
      </div>

      <div className={styles.questionCard}>
        <span className={styles.category}>{q.category}</span>
        <p className={styles.questionText}>{q.text}</p>

        {q.codeSnippet && (
          <pre className={styles.codeBlock}>{q.codeSnippet}</pre>
        )}

        <div className={styles.options}>
          {q.options.map((opt, i) => {
            let cls = styles.option
            if (revealed) {
              if (opt.isCorrect) cls += ` ${styles.correct}`
              else if (opt.id === selected && !opt.isCorrect) cls += ` ${styles.incorrect}`
            }
            return (
              <button
                key={opt.id}
                className={cls}
                onClick={() => selectAnswer(opt.id, opt.isCorrect)}
                disabled={revealed}
              >
                <span className={styles.optLetter}>{letters[i]}</span>
                <span className={styles.optText}>{opt.text}</span>
              </button>
            )
          })}
        </div>

        {revealed && (
          <div className={`${styles.feedback} ${selected && q.options.find(o=>o.id===selected)?.isCorrect ? styles.feedbackOk : styles.feedbackErr}`}>
            <strong>{selected && q.options.find(o=>o.id===selected)?.isCorrect ? 'Correcto' : 'Incorrecto'}</strong>
            <p>{q.options.find((o) => o.isCorrect)?.explanation}</p>
          </div>
        )}
      </div>

      <div className={styles.actions}>
        <span className={styles.xpEarned}>{totalXP > 0 ? `+${totalXP} XP` : ''}</span>
        <button className={styles.btnNext} onClick={next} disabled={!revealed}>
          {current + 1 >= questions.length ? 'Finalizar' : 'Siguiente →'}
        </button>
      </div>
    </div>
  )
}

function FinishedScreen({ xp, onBack }: { xp: number; onBack: () => void }) {
  return (
    <div className={styles.finished}>
      <span className={styles.finishedIcon}>◈</span>
      <h2>Quiz completado</h2>
      <p className={styles.finishedXP}>+{xp} XP ganados</p>
      <button className={styles.btnNext} onClick={onBack}>Volver al dashboard</button>
    </div>
  )
}
