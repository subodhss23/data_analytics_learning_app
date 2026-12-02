import type { Profile, ProgressState, Route } from './types';

const PREFIX = 'qf:v1';

export const STORAGE_KEYS = {
  profile: `${PREFIX}:profile`,
  route: `${PREFIX}:route`,
  progress: `${PREFIX}:progress`,
  settings: `${PREFIX}:settings`,
};

export function readJSON<T>(key: string, fallback: T): T {
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return fallback;
    return JSON.parse(raw) as T;
  } catch {
    return fallback;
  }
}

export function writeJSON(key: string, value: unknown): void {
  try {
    window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // localStorage can be unavailable or full. The app still works in memory.
  }
}

export function removeKey(key: string): void {
  try {
    window.localStorage.removeItem(key);
  } catch {
    // Ignore.
  }
}

export function loadProfile(): Profile | null {
  const profile = readJSON<Profile | null>(STORAGE_KEYS.profile, null);
  if (!profile || profile.version !== 1) return null;
  return profile;
}

export function saveProfile(profile: Profile): void {
  writeJSON(STORAGE_KEYS.profile, profile);
}

export function loadRoute(fallback: Route = 'sql'): Route {
  const route = readJSON<Route>(STORAGE_KEYS.route, fallback);
  return route === 'pandas' ? 'pandas' : 'sql';
}

export function saveRoute(route: Route): void {
  writeJSON(STORAGE_KEYS.route, route);
}

export function todayLocal(): string {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

export function daysBetween(a: string, b: string): number {
  const one = new Date(`${a}T00:00:00`);
  const two = new Date(`${b}T00:00:00`);
  return Math.round((two.getTime() - one.getTime()) / 86_400_000);
}

export function emptyProgress(): ProgressState {
  return {
    version: 1,
    lessons: {},
    problems: {},
    projects: {},
    streak: {
      current: 0,
      longest: 0,
      lastActiveDate: null,
      repairAvailableUntil: null,
    },
    activity: [],
    totalMinutes: 0,
  };
}

export function loadProgress(): ProgressState {
  const progress = readJSON<ProgressState | null>(STORAGE_KEYS.progress, null);
  if (!progress || progress.version !== 1) return emptyProgress();
  return {
    ...emptyProgress(),
    ...progress,
    lessons: progress.lessons ?? {},
    problems: progress.problems ?? {},
    projects: progress.projects ?? {},
    streak: { ...emptyProgress().streak, ...(progress.streak ?? {}) },
    activity: progress.activity ?? [],
  };
}

export function saveProgress(progress: ProgressState): void {
  writeJSON(STORAGE_KEYS.progress, progress);
}

export function clearAll(): void {
  Object.values(STORAGE_KEYS).forEach(removeKey);
  try {
    Object.keys(window.localStorage)
      .filter((key) => key.startsWith(`${PREFIX}:code:`))
      .forEach(removeKey);
  } catch {
    // Ignore.
  }
}
