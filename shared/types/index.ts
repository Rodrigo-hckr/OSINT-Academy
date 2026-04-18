// Tipos compartidos entre frontend y backend

export type Role = 'admin' | 'student' | 'guest'

export interface User {
  id: string
  email: string
  username: string
  role: Role
  xp: number
  streak: number
  createdAt: string
}

export interface AuthTokens {
  accessToken: string
  tokenType: 'bearer'
}

export interface Module {
  id: string
  slug: string
  title: string
  description: string
  difficulty: 'beginner' | 'intermediate' | 'advanced'
  xpReward: number
  requiredRole: Role
  order: number
  isPublished: boolean
}

export interface Question {
  id: string
  moduleId: string
  text: string
  category: string
  codeSnippet?: string
  options: QuestionOption[]
  difficulty: 'easy' | 'medium' | 'hard'
  xpReward: number
}

export interface QuestionOption {
  id: string
  text: string
  isCorrect: boolean
  explanation: string
}

export interface QuizAttempt {
  id: string
  userId: string
  moduleId: string
  score: number
  xpEarned: number
  completedAt: string
  answers: AttemptAnswer[]
}

export interface AttemptAnswer {
  questionId: string
  selectedOptionId: string
  isCorrect: boolean
  timeSpentSeconds: number
}

export interface UserProgress {
  userId: string
  moduleId: string
  percentComplete: number
  lastAttemptAt: string | null
  bestScore: number
  attempts: number
}

export interface Badge {
  id: string
  slug: string
  title: string
  description: string
  xpRequired: number
  moduleRequired?: string
}

export interface LeaderboardEntry {
  rank: number
  userId: string
  username: string
  xp: number
  role: Role
  badgeCount: number
}

export interface ApiError {
  detail: string
  code?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

// Lab simulation types
export interface LabCommand {
  command: string
  args: string[]
  timestamp: string
}

export interface LabCommandResult {
  output: string[]
  xpEarned: number
  objectivesCompleted: string[]
  isError: boolean
}
