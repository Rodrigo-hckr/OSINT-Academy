import { api } from './apiClient'
import type {
  Module,
  Question,
  QuizAttempt,
  UserProgress,
  LeaderboardEntry,
  PaginatedResponse,
  LabCommandResult,
  LabCommand,
} from '@/types'

export const moduleService = {
  list(): Promise<Module[]> {
    return api.get('/modules')
  },

  get(slug: string): Promise<Module> {
    return api.get(`/modules/${slug}`)
  },

  progress(moduleId: string): Promise<UserProgress> {
    return api.get(`/modules/${moduleId}/progress`)
  },
}

export const quizService = {
  questions(moduleId: string): Promise<Question[]> {
    return api.get(`/quiz/${moduleId}/questions`)
  },

  submit(moduleId: string, attempt: Partial<QuizAttempt>): Promise<QuizAttempt> {
    return api.post(`/quiz/${moduleId}/submit`, attempt)
  },
}

export const labService = {
  runCommand(moduleId: string, cmd: LabCommand): Promise<LabCommandResult> {
    return api.post(`/lab/${moduleId}/command`, cmd)
  },
}

export const leaderboardService = {
  get(page = 1): Promise<PaginatedResponse<LeaderboardEntry>> {
    return api.get(`/leaderboard?page=${page}`)
  },
}
