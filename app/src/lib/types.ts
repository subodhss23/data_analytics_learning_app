export type Route = 'sql' | 'pandas';
export type Difficulty = 'foundation' | 'working' | 'stretch';

export interface ExpectedResult {
  columns: string[];
  rows: unknown[][];
  ordered: boolean;
  numericTolerance: number;
}

export interface CheckDefinition {
  id: 'runs' | 'columns' | 'row_count' | 'values' | 'order';
  label: string;
  required: boolean;
}

export interface Lesson {
  id: string;
  slug: string;
  moduleId: string;
  route: Route;
  title: string;
  estimatedMinutes: number;
  objectives: string[];
  contentMd: string;
  codeExample: string;
  checkpoint: string;
  relatedProblemSlug: string;
}

export interface Problem {
  id: string;
  slug: string;
  moduleId: string;
  number: number;
  title: string;
  datasetId: string;
  difficulty: Difficulty;
  estimatedMinutes: number;
  briefMd: string;
  questionMd: string;
  deliverableMd: string;
  constraints: string[];
  tablesUsed: string[];
  starter: Record<Route, string>;
  hints: string[];
  explanation: string;
  readoutPrompt: string;
  readoutRubric: string[];
  chartHint: string;
  skills: string[];
  ordered: boolean;
  solution: Record<Route, string> & { explanation: string };
  checks: CheckDefinition[];
  expected: ExpectedResult;
}

export interface Module {
  id: string;
  slug: string;
  number: number;
  title: string;
  domain: string;
  datasetId: string;
  summary: string;
  outcomes: string[];
  lessons: Lesson[];
  problems: Problem[];
}

export interface ProjectTask {
  id: string;
  title: string;
  promptMd: string;
}

export interface Project {
  id: string;
  slug: string;
  title: string;
  datasetId: string;
  estimatedMinutes: number;
  briefMd: string;
  tasks: ProjectTask[];
  rubric: string[];
}

export interface DatasetTableMeta {
  rows: number;
  columns: string[];
}

export interface DatasetMeta {
  id: string;
  title: string;
  description: string;
  tables: Record<string, DatasetTableMeta>;
}

export interface Curriculum {
  contentVersion: string;
  modules: Module[];
  projects: Project[];
  datasets: Record<string, DatasetMeta>;
}

export interface QueryResult {
  columns: string[];
  rows: Record<string, unknown>[];
  rowCount: number;
  durationMs: number;
}

export type EngineStatus =
  | 'idle'
  | 'booting'
  | 'loading'
  | 'ready'
  | 'running'
  | 'error';

export interface CheckResult {
  id: string;
  label: string;
  passed: boolean;
  message: string;
  required: boolean;
}

export interface GradeReport {
  passed: boolean;
  checks: CheckResult[];
  normalizedRows: Record<string, unknown>[];
  rowCount: number;
}

export interface ResultSnapshot {
  columns: string[];
  rows: Record<string, unknown>[];
  rowCount: number;
  durationMs: number;
  capturedAt: string;
  truncated: boolean;
  checks: CheckResult[];
}

export interface ProblemRouteState {
  status: 'not_started' | 'in_progress' | 'solved' | 'solved_with_support';
  attempts: number;
  hintsUsed: number;
  code: string;
  readout: string;
  readoutRubric: boolean[];
  chart: ChartSpec | null;
  lastResult: ResultSnapshot | null;
  solutionViewed: boolean;
  completedAt: string | null;
}

export interface ChartSpec {
  type: 'bar' | 'line' | 'scatter';
  x: string;
  y: string;
}

export interface ProblemProgress {
  lastRoute: Route;
  sql: ProblemRouteState;
  pandas: ProblemRouteState;
}

export interface ActivityDay {
  date: string;
  minutes: number;
  problemsSolved: number;
  lessonsCompleted: number;
}

export interface ProgressState {
  version: 1;
  lessons: Record<string, { completedAt: string; route: Route }>;
  problems: Record<string, ProblemProgress>;
  projects: Record<string, { completedAt: string; notes: string }>;
  streak: {
    current: number;
    longest: number;
    lastActiveDate: string | null;
    repairAvailableUntil: string | null;
  };
  activity: ActivityDay[];
  totalMinutes: number;
}

export interface Profile {
  version: 1;
  name: string;
  goal: 'first_role' | 'promotion' | 'interview' | 'confidence';
  experienceLevel: 'rusty' | 'working' | 'confident';
  dailyMinutes: 10 | 20 | 30 | 45 | 60;
  preferredRoute: Route;
  createdAt: string;
  onboardingCompletedAt: string;
  demo?: boolean;
}

export interface DatasetCopy {
  tagline: string;
  description: string;
  tables: Record<
    string,
    {
      description: string;
      grain: string;
      columns?: Record<string, string>;
    }
  >;
}
