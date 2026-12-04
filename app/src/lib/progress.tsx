import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import { getProblem } from './content';
import { suggestChart } from './chart';
import {
  daysBetween,
  emptyProgress,
  loadProfile,
  loadProgress,
  loadRoute,
  saveProfile,
  saveProgress,
  saveRoute,
  todayLocal,
  clearAll,
} from './storage';
import type {
  ChartSpec,
  ProblemProgress,
  ProblemRouteState,
  QueryResult,
  GradeReport,
  Profile,
  ProgressState,
  Route,
} from './types';

function emptyRouteState(code = ''): ProblemRouteState {
  return {
    status: 'not_started',
    attempts: 0,
    hintsUsed: 0,
    code,
    readout: '',
    readoutRubric: [false, false, false, false],
    chart: null,
    lastResult: null,
    solutionViewed: false,
    completedAt: null,
  };
}

function ensureProblem(
  progress: ProgressState,
  problemId: string,
  route: Route,
): ProblemProgress {
  const existing = progress.problems[problemId];
  if (existing) {
    return {
      ...existing,
      sql: { ...emptyRouteState(), ...(existing.sql ?? {}) },
      pandas: { ...emptyRouteState(), ...(existing.pandas ?? {}) },
    };
  }
  return {
    lastRoute: route,
    sql: emptyRouteState(),
    pandas: emptyRouteState(),
  };
}

function nextStreak(progress: ProgressState, date: string) {
  const streak = progress.streak;
  if (!streak.lastActiveDate) {
    return { ...streak, current: 1, longest: Math.max(1, streak.longest), lastActiveDate: date };
  }
  if (streak.lastActiveDate === date) return streak;
  const gap = daysBetween(streak.lastActiveDate, date);
  const current = gap === 1 ? streak.current + 1 : 1;
  return {
    ...streak,
    current,
    longest: Math.max(streak.longest, current),
    lastActiveDate: date,
  };
}

function addActivity(
  progress: ProgressState,
  date: string,
  minutes: number,
  problemsSolved: number,
  lessonsCompleted: number,
): ProgressState {
  const activity = [...progress.activity];
  const index = activity.findIndex((day) => day.date === date);
  if (index >= 0) {
    activity[index] = {
      ...activity[index],
      minutes: activity[index].minutes + minutes,
      problemsSolved: activity[index].problemsSolved + problemsSolved,
      lessonsCompleted: activity[index].lessonsCompleted + lessonsCompleted,
    };
  } else {
    activity.push({ date, minutes, problemsSolved, lessonsCompleted });
  }
  activity.sort((a, b) => a.date.localeCompare(b.date));
  return {
    ...progress,
    activity: activity.slice(-60),
    totalMinutes: progress.totalMinutes + minutes,
    streak: nextStreak(progress, date),
  };
}

interface RecordRunOptions {
  code: string;
  solved: boolean;
  hintsUsed: number;
  solutionViewed: boolean;
  minutes: number;
  result?: QueryResult;
  report?: GradeReport;
}

interface ProgressContextValue {
  profile: Profile | null;
  route: Route;
  progress: ProgressState;
  setRoute: (route: Route) => void;
  completeOnboarding: (profile: Profile) => void;
  updateProfile: (patch: Partial<Profile>) => void;
  completeLesson: (lessonId: string, route: Route, minutes: number) => void;
  recordRun: (problemId: string, route: Route, options: RecordRunOptions) => void;
  saveCode: (problemId: string, route: Route, code: string) => void;
  saveSupport: (problemId: string, route: Route, hintsUsed: number, solutionViewed: boolean) => void;
  saveReadout: (
    problemId: string,
    route: Route,
    readout: string,
    rubric: boolean[],
  ) => void;
  saveChart: (problemId: string, route: Route, chart: ChartSpec) => void;
  revealSolution: (problemId: string, route: Route) => void;
  saveProject: (projectId: string, notes: string) => void;
  seedDemo: () => void;
  resetAll: () => void;
  getProblemState: (problemId: string, route: Route) => ProblemRouteState;
  isProblemSolved: (problemId: string, route: Route) => boolean;
  isDualProof: (problemId: string) => boolean;
  solvedCount: (route: Route) => number;
  lessonCount: (route: Route) => number;
  dualProofCount: number;
}

const ProgressContext = createContext<ProgressContextValue | null>(null);

export function ProgressProvider({ children }: { children: ReactNode }) {
  const [profile, setProfile] = useState<Profile | null>(() => loadProfile());
  const [route, setRouteState] = useState<Route>(() => {
    const saved = loadRoute();
    const current = loadProfile();
    return current?.preferredRoute ?? saved;
  });
  const [progress, setProgress] = useState<ProgressState>(() => loadProgress());

  useEffect(() => {
    saveProgress(progress);
  }, [progress]);

  const setRoute = useCallback((nextRoute: Route) => {
    setRouteState(nextRoute);
    saveRoute(nextRoute);
    setProfile((current) => {
      if (!current) return current;
      const updated = { ...current, preferredRoute: nextRoute };
      saveProfile(updated);
      return updated;
    });
  }, []);

  const completeOnboarding = useCallback((nextProfile: Profile) => {
    const fresh = emptyProgress();
    setProfile(nextProfile);
    setRouteState(nextProfile.preferredRoute);
    setProgress(fresh);
    saveProfile(nextProfile);
    saveRoute(nextProfile.preferredRoute);
    saveProgress(fresh);
  }, []);

  const updateProfile = useCallback((patch: Partial<Profile>) => {
    setProfile((current) => {
      if (!current) return current;
      const next = { ...current, ...patch, version: 1 as const };
      saveProfile(next);
      return next;
    });
  }, []);

  const completeLesson = useCallback(
    (lessonId: string, lessonRoute: Route, minutes: number) => {
      setProgress((current) => {
        if (current.lessons[lessonId]) return current;
        const date = todayLocal();
        const next = {
          ...current,
          lessons: {
            ...current.lessons,
            [lessonId]: { completedAt: new Date().toISOString(), route: lessonRoute },
          },
        };
        return addActivity(next, date, minutes, 0, 1);
      });
    },
    [],
  );

  const recordRun = useCallback(
    (problemId: string, runRoute: Route, options: RecordRunOptions) => {
      setProgress((current) => {
        const date = todayLocal();
        const problem = ensureProblem(current, problemId, runRoute);
        const state = problem[runRoute];
        const wasSolved = state.status === 'solved' || state.status === 'solved_with_support';
        const newlySolved = options.solved && !wasSolved;
        const status: ProblemRouteState['status'] = options.solved
          ? options.hintsUsed > 0 || options.solutionViewed
            ? 'solved_with_support'
            : 'solved'
          : 'in_progress';
        const MAX_SNAPSHOT_ROWS = 80;
        const snapshotRows = options.result?.rows.slice(0, MAX_SNAPSHOT_ROWS) ?? [];
        const lastResult =
          options.solved && options.result
            ? {
                columns: options.result.columns,
                rows: snapshotRows,
                rowCount: options.result.rowCount,
                durationMs: options.result.durationMs,
                capturedAt: new Date().toISOString(),
                truncated: snapshotRows.length < options.result.rowCount,
                checks: options.report?.checks ?? [],
              }
            : state.lastResult;
        const nextState: ProblemRouteState = {
          ...state,
          status,
          attempts: state.attempts + 1,
          hintsUsed: Math.max(state.hintsUsed, options.hintsUsed),
          code: options.code,
          solutionViewed: state.solutionViewed || options.solutionViewed,
          lastResult,
          completedAt: options.solved
            ? state.completedAt ?? new Date().toISOString()
            : state.completedAt,
        };
        const next: ProgressState = {
          ...current,
          problems: {
            ...current.problems,
            [problemId]: { ...problem, lastRoute: runRoute, [runRoute]: nextState },
          },
        };
        return addActivity(
          next,
          date,
          options.minutes,
          newlySolved ? 1 : 0,
          0,
        );
      });
    },
    [],
  );

  const saveCode = useCallback(
    (problemId: string, codeRoute: Route, code: string) => {
      setProgress((current) => {
        const problem = ensureProblem(current, problemId, codeRoute);
        const state = problem[codeRoute];
        if (state.code === code) return current;
        return {
          ...current,
          problems: {
            ...current.problems,
            [problemId]: {
              ...problem,
              lastRoute: codeRoute,
              [codeRoute]: { ...state, code },
            },
          },
        };
      });
    },
    [],
  );

  const saveSupport = useCallback(
    (problemId: string, supportRoute: Route, hintsUsed: number, solutionViewed: boolean) => {
      setProgress((current) => {
        const problem = ensureProblem(current, problemId, supportRoute);
        const state = problem[supportRoute];
        return {
          ...current,
          problems: {
            ...current.problems,
            [problemId]: {
              ...problem,
              lastRoute: supportRoute,
              [supportRoute]: {
                ...state,
                hintsUsed: Math.max(state.hintsUsed, hintsUsed),
                solutionViewed: state.solutionViewed || solutionViewed,
              },
            },
          },
        };
      });
    },
    [],
  );

  const saveReadout = useCallback(
    (problemId: string, readoutRoute: Route, readout: string, rubric: boolean[]) => {
      setProgress((current) => {
        const problem = ensureProblem(current, problemId, readoutRoute);
        const state = problem[readoutRoute];
        return {
          ...current,
          problems: {
            ...current.problems,
            [problemId]: {
              ...problem,
              lastRoute: readoutRoute,
              [readoutRoute]: {
                ...state,
                readout,
                readoutRubric: rubric,
                code: state.code,
              },
            },
          },
        };
      });
    },
    [],
  );

  const saveChart = useCallback(
    (problemId: string, chartRoute: Route, chart: ChartSpec) => {
      setProgress((current) => {
        const problem = ensureProblem(current, problemId, chartRoute);
        const state = problem[chartRoute];
        return {
          ...current,
          problems: {
            ...current.problems,
            [problemId]: {
              ...problem,
              lastRoute: chartRoute,
              [chartRoute]: { ...state, chart },
            },
          },
        };
      });
    },
    [],
  );

  const revealSolution = useCallback(
    (problemId: string, revealRoute: Route) => {
      setProgress((current) => {
        const problem = ensureProblem(current, problemId, revealRoute);
        const state = problem[revealRoute];
        return {
          ...current,
          problems: {
            ...current.problems,
            [problemId]: {
              ...problem,
              lastRoute: revealRoute,
              [revealRoute]: {
                ...state,
                solutionViewed: true,
                status: state.status === 'solved' ? state.status : 'in_progress',
              },
            },
          },
        };
      });
    },
    [],
  );

  const saveProject = useCallback((projectId: string, notes: string) => {
    setProgress((current) => ({
      ...current,
      projects: {
        ...current.projects,
        [projectId]: {
          completedAt: current.projects[projectId]?.completedAt ?? new Date().toISOString(),
          notes,
        },
      },
    }));
  }, []);

  const seedDemo = useCallback(() => {
    const now = new Date();
    const iso = (offsetDays: number) => {
      const d = new Date(now);
      d.setDate(d.getDate() - offsetDays);
      return d.toISOString();
    };
    const day = (offsetDays: number) => {
      const d = new Date(now);
      d.setDate(d.getDate() - offsetDays);
      return d.toISOString().slice(0, 10);
    };
    const demoProfile: Profile = {
      version: 1,
      name: 'Avery Chen',
      goal: 'first_role',
      experienceLevel: 'working',
      dailyMinutes: 30,
      preferredRoute: 'sql',
      createdAt: iso(6),
      onboardingCompletedAt: iso(6),
      demo: true,
    };
    const base = emptyProgress();
    const solve = (
      slug: string,
      routeKey: Route,
      readout: string,
      daysAgo: number,
    ) => {
      const problem = getProblem(slug);
      if (!problem) return;
      const state = ensureProblem(base, problem.id, routeKey);
      const completedAt = iso(daysAgo);
      const snapshotRows = problem.expected.rows
        .slice(0, 80)
        .map((row) =>
          Object.fromEntries(problem.expected.columns.map((column, index) => [column, row[index]])),
        );
      base.problems[problem.id] = {
        ...state,
        lastRoute: routeKey,
        [routeKey]: {
          ...state[routeKey],
          status: 'solved',
          attempts: 2,
          hintsUsed: 0,
          code: problem.solution[routeKey],
          readout,
          readoutRubric: [true, true, true, true],
          solutionViewed: false,
          chart: suggestChart(problem.expected.columns, snapshotRows),
          lastResult: {
            columns: problem.expected.columns,
            rows: snapshotRows,
            rowCount: problem.expected.rows.length,
            durationMs: 0,
            capturedAt: completedAt,
            truncated: problem.expected.rows.length > 80,
            checks: problem.checks.map((check) => ({
              id: check.id,
              label: check.label,
              passed: true,
              message: 'Verified in the seeded demo.',
              required: check.required,
            })),
          },
          completedAt,
        },
      };
    };

    solve(
      'active-base',
      'sql',
      'The active base was 262 accounts on March 31, led by Starter at 99 and Growth at 84. I would confirm the 10 internal sandboxes stayed excluded before sending this to the CFO; the limitation is that paid coverage on March 31, not current status, defines the base.',
      3,
    );
    solve(
      'active-base',
      'pandas',
      'The pandas route returns the same 262 active accounts. I would use SQL for the board query and pandas for the follow-up segmentation; the limitation is that both routes rely on the same paid-coverage definition.',
      2,
    );
    solve(
      'trial-conversion',
      'sql',
      'Referral and partner trials converted above 52%, while paid search converted at 35.5% and outbound at 31.8%. Paid acquisition is not uniformly weak; the source mix matters.',
      1,
    );
    solve(
      'revenue-by-category',
      'sql',
      'Electronics led 2025 revenue at $801K, followed by Home at $637K. The ranking is before returns and marketing cost, so it is not a margin conclusion.',
      0,
    );
    solve(
      'monthly-revenue',
      'sql',
      'Revenue peaked in December at $236K, with a soft February. December includes holiday seasonality; the monthly line alone does not isolate campaign effects.',
      0,
    );

    base.lessons = {
      'm1-sql-shape': { completedAt: iso(5), route: 'sql' },
      'm1-sql-filter': { completedAt: iso(5), route: 'sql' },
      'm2-sql-group': { completedAt: iso(2), route: 'sql' },
      'm2-sql-having': { completedAt: iso(1), route: 'sql' },
    };
    base.streak = {
      current: 4,
      longest: 6,
      lastActiveDate: day(0),
      repairAvailableUntil: null,
    };
    base.activity = [
      { date: day(3), minutes: 28, problemsSolved: 1, lessonsCompleted: 0 },
      { date: day(2), minutes: 24, problemsSolved: 1, lessonsCompleted: 0 },
      { date: day(1), minutes: 31, problemsSolved: 1, lessonsCompleted: 1 },
      { date: day(0), minutes: 26, problemsSolved: 2, lessonsCompleted: 0 },
    ];
    base.totalMinutes = 109;
    base.projects = {};

    setProfile(demoProfile);
    setRouteState('sql');
    setProgress(base);
    saveProfile(demoProfile);
    saveRoute('sql');
    saveProgress(base);
  }, []);

  const resetAll = useCallback(() => {
    clearAll();
    setProfile(null);
    setRouteState('sql');
    setProgress(emptyProgress());
  }, []);

  const getProblemState = useCallback(
    (problemId: string, requestedRoute: Route) => {
      const problem = progress.problems[problemId];
      return problem?.[requestedRoute] ?? emptyRouteState();
    },
    [progress.problems],
  );

  const isProblemSolved = useCallback(
    (problemId: string, requestedRoute: Route) => {
      const status = progress.problems[problemId]?.[requestedRoute]?.status;
      return status === 'solved' || status === 'solved_with_support';
    },
    [progress.problems],
  );

  const isDualProof = useCallback(
    (problemId: string) => {
      const problem = progress.problems[problemId];
      if (!problem) return false;
      const solved = (state: ProblemRouteState) =>
        state.status === 'solved' || state.status === 'solved_with_support';
      return solved(problem.sql) && solved(problem.pandas);
    },
    [progress.problems],
  );

  const solvedCount = useCallback(
    (countRoute: Route) =>
      Object.entries(progress.problems).filter(([, problem]) => {
        const status = problem[countRoute]?.status;
        return status === 'solved' || status === 'solved_with_support';
      }).length,
    [progress.problems],
  );

  const lessonCount = useCallback(
    (countRoute: Route) =>
      Object.values(progress.lessons).filter((lesson) => lesson.route === countRoute)
        .length,
    [progress.lessons],
  );

  const dualProofCount = useMemo(
    () =>
      Object.entries(progress.problems).filter(([, problem]) => {
        const solved = (state: ProblemRouteState) =>
          state.status === 'solved' || state.status === 'solved_with_support';
        return solved(problem.sql) && solved(problem.pandas);
      }).length,
    [progress.problems],
  );

  const value = useMemo<ProgressContextValue>(
    () => ({
      profile,
      route,
      progress,
      setRoute,
      completeOnboarding,
      updateProfile,
      completeLesson,
      recordRun,
      saveCode,
      saveSupport,
      saveReadout,
      saveChart,
      revealSolution,
      saveProject,
      seedDemo,
      resetAll,
      getProblemState,
      isProblemSolved,
      isDualProof,
      solvedCount,
      lessonCount,
      dualProofCount,
    }),
    [
      profile,
      route,
      progress,
      setRoute,
      completeOnboarding,
      updateProfile,
      completeLesson,
      recordRun,
      saveCode,
      saveSupport,
      saveReadout,
      saveChart,
      revealSolution,
      saveProject,
      seedDemo,
      resetAll,
      getProblemState,
      isProblemSolved,
      isDualProof,
      solvedCount,
      lessonCount,
      dualProofCount,
    ],
  );

  return <ProgressContext.Provider value={value}>{children}</ProgressContext.Provider>;
}

export function useProgress() {
  const context = useContext(ProgressContext);
  if (!context) throw new Error('useProgress must be used inside ProgressProvider');
  return context;
}
