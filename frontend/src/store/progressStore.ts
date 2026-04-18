import { create } from 'zustand'
import type { UserProgress, Badge, LeaderboardEntry } from '@/types'

interface ProgressState {
  progress: Record<string, UserProgress>
  badges: Badge[]
  leaderboard: LeaderboardEntry[]

  setProgress: (moduleId: string, p: UserProgress) => void
  setBadges: (badges: Badge[]) => void
  setLeaderboard: (entries: LeaderboardEntry[]) => void
}

export const useProgressStore = create<ProgressState>((set) => ({
  progress: {},
  badges: [],
  leaderboard: [],

  setProgress: (moduleId, p) =>
    set((s) => ({ progress: { ...s.progress, [moduleId]: p } })),

  setBadges: (badges) => set({ badges }),
  setLeaderboard: (leaderboard) => set({ leaderboard }),
}))
