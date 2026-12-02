import curriculumJson from '../content/curriculum.json';
import type {
  Curriculum,
  Difficulty,
  Lesson,
  Module,
  Problem,
  Project,
  Route,
} from './types';

export const curriculum = curriculumJson as unknown as Curriculum;

export const modules = curriculum.modules;
export const projects = curriculum.projects;
export const datasets = curriculum.datasets;

export const allProblems: Problem[] = modules.flatMap((module) => module.problems);
export const allLessons: Lesson[] = modules.flatMap((module) => module.lessons);

export function getModule(slug: string): Module | undefined {
  return modules.find((module) => module.slug === slug);
}

export function getModuleById(id: string): Module | undefined {
  return modules.find((module) => module.id === id);
}

export function getProblem(slug: string): Problem | undefined {
  return allProblems.find((problem) => problem.slug === slug);
}

export function getProblemById(id: string): Problem | undefined {
  return allProblems.find((problem) => problem.id === id);
}

export function getLesson(slug: string): Lesson | undefined {
  return allLessons.find((lesson) => lesson.slug === slug);
}

export function getProject(slug: string): Project | undefined {
  return projects.find((project) => project.slug === slug);
}

export function getDataset(id: string) {
  return datasets[id];
}

export function getModuleForProblem(problem: Problem): Module | undefined {
  return getModuleById(problem.moduleId);
}

export function getModuleForLesson(lesson: Lesson): Module | undefined {
  return getModuleById(lesson.moduleId);
}

export function getRouteLessons(route: Route): Lesson[] {
  return allLessons.filter((lesson) => lesson.route === route);
}

export function getRouteProblems(route: Route): Problem[] {
  // Problems are shared across routes; the route only changes the instrument.
  return allProblems;
}

export function getModuleLessons(module: Module, route: Route): Lesson[] {
  return module.lessons.filter((lesson) => lesson.route === route);
}

export function getRelatedProblems(problem: Problem): Problem[] {
  return allProblems.filter(
    (candidate) =>
      candidate.datasetId === problem.datasetId && candidate.id !== problem.id,
  );
}

export function getDatasetProblems(datasetId: string): Problem[] {
  return allProblems.filter((problem) => problem.datasetId === datasetId);
}

export function formatProblemNumber(problem: Problem): string {
  return `${String(problem.moduleId.replace('m', '')).padStart(2, '0')}.${String(
    problem.number,
  ).padStart(2, '0')}`;
}

export function formatModuleNumber(module: Module): string {
  return String(module.number).padStart(2, '0');
}

export function getNextProblemForRoute(
  route: Route,
  isSolved: (problem: Problem) => boolean,
): Problem | undefined {
  return allProblems.find((problem) => !isSolved(problem));
}

export function getNextLessonForRoute(
  route: Route,
  isComplete: (lesson: Lesson) => boolean,
): Lesson | undefined {
  return getRouteLessons(route).find((lesson) => !isComplete(lesson));
}

export const DIFFICULTY_LABEL: Record<Difficulty, string> = {
  foundation: 'Foundation',
  working: 'Working',
  stretch: 'Stretch',
};

export type SkillCategory =
  | 'framing'
  | 'shaping'
  | 'combining'
  | 'time'
  | 'comparison'
  | 'communication';

export interface SkillMeta {
  name: string;
  category: SkillCategory;
  description: string;
}

export const SKILLS: Record<string, SkillMeta> = {
  'business-definition': {
    name: 'Business definition',
    category: 'framing',
    description: 'Turn a vague term into explicit filters and denominators.',
  },
  'data-quality': {
    name: 'Data quality',
    category: 'framing',
    description: 'Spot nulls, duplicates, invalid ranges, and timestamp issues.',
  },
  grain: {
    name: 'Grain',
    category: 'shaping',
    description: 'State and preserve the unit of analysis.',
  },
  filtering: {
    name: 'Filtering',
    category: 'framing',
    description: 'Build readable, correct populations.',
  },
  aggregation: {
    name: 'Aggregation',
    category: 'shaping',
    description: 'Summarize without losing meaning.',
  },
  ratios: {
    name: 'Ratios',
    category: 'shaping',
    description: 'Build rates with honest numerators and denominators.',
  },
  joins: {
    name: 'Joins',
    category: 'combining',
    description: 'Combine tables without fan-out or loss.',
  },
  'anti-joins': {
    name: 'Anti-joins',
    category: 'combining',
    description: 'Find missing relationships and clean populations.',
  },
  'date-buckets': {
    name: 'Date buckets',
    category: 'time',
    description: 'Aggregate by period with complete boundaries.',
  },
  trends: {
    name: 'Trends',
    category: 'time',
    description: 'Distinguish signal from noise over time.',
  },
  aging: {
    name: 'Aging',
    category: 'time',
    description: 'Measure open work by age.',
  },
  ranking: {
    name: 'Ranking',
    category: 'comparison',
    description: 'Rank fairly within groups.',
  },
  windows: {
    name: 'Windows',
    category: 'comparison',
    description: 'Use rank, lag, running totals, and share of total.',
  },
  deltas: {
    name: 'Deltas',
    category: 'comparison',
    description: 'Measure change against a previous period.',
  },
  comparison: {
    name: 'Comparison',
    category: 'comparison',
    description: 'Compare groups without confounding.',
  },
  medians: {
    name: 'Medians',
    category: 'shaping',
    description: 'Describe the typical case without letting outliers dominate.',
  },
  'share-of-total': {
    name: 'Share of total',
    category: 'comparison',
    description: 'Keep the denominator visible when measuring concentration.',
  },
  rates: {
    name: 'Rates',
    category: 'shaping',
    description: 'Build rates with explicit populations and denominators.',
  },
  having: {
    name: 'Group filters',
    category: 'shaping',
    description: 'Filter groups without losing the population.',
  },
  bucketing: {
    name: 'Bucketing',
    category: 'shaping',
    description: 'Create bands that make a comparison meaningful.',
  },
  'conditional-metrics': {
    name: 'Conditional metrics',
    category: 'shaping',
    description: 'Compute metrics that depend on a condition.',
  },
  interpretation: {
    name: 'Interpretation',
    category: 'communication',
    description: 'Say what the evidence supports and what it does not.',
  },
  quality: {
    name: 'Quality checks',
    category: 'framing',
    description: 'Check the data before trusting the result.',
  },
  revenue: {
    name: 'Revenue',
    category: 'shaping',
    description: 'Define and calculate revenue consistently.',
  },
  segmentation: {
    name: 'Segmentation',
    category: 'framing',
    description: 'Split a population in a way that answers the question.',
  },
  distributions: {
    name: 'Distributions',
    category: 'shaping',
    description: 'Describe spread, not just the average.',
  },
  profiling: {
    name: 'Profiling',
    category: 'framing',
    description: 'Inspect shape, types, and quality before analyzing.',
  },
  sorting: {
    name: 'Sorting',
    category: 'framing',
    description: 'Make the order deliberate and deterministic.',
  },
  normalization: {
    name: 'Normalization',
    category: 'comparison',
    description: 'Compare populations fairly by adjusting for size.',
  },
  'time-series': {
    name: 'Time series',
    category: 'time',
    description: 'Work with a sequence of observations over time.',
  },
  rolling: {
    name: 'Rolling windows',
    category: 'time',
    description: 'Smooth noise with an explicit window.',
  },
  'risk': {
    name: 'Risk framing',
    category: 'communication',
    description: 'Distinguish a signal from a verdict.',
  },
  'judgment': {
    name: 'Judgment',
    category: 'communication',
    description: 'Choose a defensible next step under uncertainty.',
  },
  'communication': {
    name: 'Communication',
    category: 'communication',
    description: 'Turn a result into a clear, honest readout.',
  },
};
