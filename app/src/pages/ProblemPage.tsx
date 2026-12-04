import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  allProblems,
  curriculum,
  DIFFICULTY_LABEL,
  formatProblemNumber,
  getModuleById,
  getProblem,
} from '../lib/content';
import { useProgress } from '../lib/progress';
import { useToast } from '../components/Toast';
import { executeSQL } from '../lib/engine/duckdb';
import { executePandas } from '../lib/engine/pyodide';
import { gradeResult } from '../lib/grader';
import { suggestChart } from '../lib/chart';
import type {
  ChartSpec,
  EngineStatus,
  GradeReport,
  QueryResult,
  Route,
} from '../lib/types';
import { CodeEditor } from '../components/CodeEditor';
import { ResultTable } from '../components/ResultTable';
import { ChartView } from '../components/ChartView';
import { CheckPanel } from '../components/CheckPanel';
import { HintLadder } from '../components/HintLadder';
import { Readout } from '../components/Readout';
import { SchemaBrowser } from '../components/SchemaBrowser';
import { RouteToggle } from '../components/RouteToggle';
import { Drawer } from '../components/Overlay';
import { CodeBlock } from '../components/CodeBlock';
import { CompareRoutes } from '../components/CompareRoutes';
import { Markdown } from '../components/Markdown';
import {
  ArrowLeft,
  ArrowRight,
  Check,
  Clock,
  Download,
  Hint,
  Lock,
  Play,
  Rotate,
  Spark,
  Table,
} from '../components/Icons';
import { NotFound } from './NotFound';

function errorMessage(error: unknown): string {
  const message = String((error as Error)?.message ?? error);
  if (message.includes('Traceback')) {
    const lines = message.split('\n').filter(Boolean);
    return lines[lines.length - 1]?.slice(0, 280) ?? message.slice(0, 280);
  }
  return message.length > 320 ? `${message.slice(0, 320)}…` : message;
}

export function ProblemPage() {
  const { slug } = useParams();
  const problem = slug ? getProblem(slug) : undefined;
  const {
    route,
    setRoute,
    getProblemState,
    recordRun,
    saveCode,
    saveSupport,
    saveReadout,
    saveChart,
    revealSolution,
    isProblemSolved,
  } = useProgress();
  const { push } = useToast();
  const navigate = useNavigate();
  const [code, setCode] = useState(problem?.starter[route] ?? '');
  const [result, setResult] = useState<QueryResult | null>(null);
  const [report, setReport] = useState<GradeReport | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<EngineStatus>('idle');
  const [statusMessage, setStatusMessage] = useState('');
  const [running, setRunning] = useState(false);
  const [tab, setTab] = useState<'result' | 'chart' | 'readout'>('result');
  const [chartSpec, setChartSpec] = useState<ChartSpec | null>(null);
  const [hintsOpen, setHintsOpen] = useState(false);
  const [solutionOpen, setSolutionOpen] = useState(false);
  const [compareOpen, setCompareOpen] = useState(false);
  const [solutionRoute, setSolutionRoute] = useState<Route>(route);
  const [hintsUsed, setHintsUsed] = useState(0);
  const [solutionViewed, setSolutionViewed] = useState(false);
  const [failedCheck, setFailedCheck] = useState(false);
  const [restoredSnapshot, setRestoredSnapshot] = useState(false);
  const startedAt = useRef(Date.now());

  useEffect(() => {
    if (!problem) return;
    const saved = getProblemState(problem.id, route);
    const snapshot = saved.lastResult;
    setCode(saved.code || problem.starter[route]);
    setResult(
      snapshot
        ? {
            columns: snapshot.columns,
            rows: snapshot.rows,
            rowCount: snapshot.rowCount,
            durationMs: snapshot.durationMs,
          }
        : null,
    );
    setReport(
      snapshot
        ? {
            passed: true,
            checks: snapshot.checks,
            normalizedRows: [],
            rowCount: snapshot.rowCount,
          }
        : null,
    );
    setRestoredSnapshot(Boolean(snapshot));
    setError(null);
    setStatus('idle');
    setStatusMessage(
      snapshot
        ? `Last verified result · ${new Date(snapshot.capturedAt).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}`
        : '',
    );
    setChartSpec(
      saved.chart ??
        (snapshot ? suggestChart(snapshot.columns, snapshot.rows) : null),
    );
    setHintsUsed(saved.hintsUsed ?? 0);
    setSolutionViewed(Boolean(saved.solutionViewed));
    setFailedCheck(false);
    setTab('result');
    startedAt.current = Date.now();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [problem?.id, route]);

  useEffect(() => {
    if (!problem) return;
    const timer = window.setTimeout(() => {
      saveCode(problem.id, route, code);
    }, 700);
    return () => window.clearTimeout(timer);
  }, [code, problem?.id, route, saveCode]);

  if (!problem) return <NotFound />;

  const module = getModuleById(problem.moduleId);
  const dataset = curriculum.datasets[problem.datasetId];
  const state = getProblemState(problem.id, route);
  const solved = isProblemSolved(problem.id, route) || Boolean(report?.passed);
  const sqlState = getProblemState(problem.id, 'sql');
  const pandasState = getProblemState(problem.id, 'pandas');
  const sqlSolved = isProblemSolved(problem.id, 'sql');
  const pandasSolved = isProblemSolved(problem.id, 'pandas');
  const hasDualProof = sqlSolved && pandasSolved;
  const hasOneProof = sqlSolved || pandasSolved;
  const readoutSaved = Boolean(state.readout);
  const canRevealSolution = failedCheck || hintsUsed >= 3 || solutionViewed;
  const currentIndex = allProblems.findIndex((entry) => entry.id === problem.id);
  const nextAfter = [
    ...allProblems.slice(currentIndex + 1),
    ...allProblems.slice(0, currentIndex),
  ].find((entry) => !isProblemSolved(entry.id, route));

  const minutesSpent = () =>
    Math.max(1, Math.min(90, Math.round((Date.now() - startedAt.current) / 60_000)));

  const exportArtifact = async () => {
    const { downloadArtifact } = await import('../lib/artifact');
    downloadArtifact(problem, route, { ...state, chart: chartSpec ?? state.chart });
  };

  const run = async () => {
    if (running) return;
    if (!dataset) return;
    setRunning(true);
    setError(null);
    setReport(null);
    setRestoredSnapshot(false);
    setStatus('booting');
    setStatusMessage(route === 'sql' ? 'Booting the query engine…' : 'Starting Python…');
    try {
      const started = performance.now();
      const queryResult =
        route === 'sql'
          ? await executeSQL(dataset, code, (nextStatus, message) => {
              setStatus(nextStatus);
              if (message) setStatusMessage(message);
            })
          : await executePandas(dataset, code, (nextStatus, message) => {
              setStatus(nextStatus);
              if (message) setStatusMessage(message);
            });
      setResult(queryResult);
      const grade = gradeResult(problem.expected, queryResult.rows);
      setReport(grade);
      if (!chartSpec) {
        const suggested = suggestChart(queryResult.columns, queryResult.rows);
        if (suggested) {
          setChartSpec(suggested);
          saveChart(problem.id, route, suggested);
        }
      }
      setFailedCheck(!grade.passed);
      recordRun(problem.id, route, {
        code,
        solved: grade.passed,
        hintsUsed,
        solutionViewed,
        minutes: minutesSpent(),
        result: queryResult,
        report: grade,
      });
      if (grade.passed) {
        setStatusMessage(
          `Returned ${queryResult.rows.length.toLocaleString()} rows in ${queryResult.durationMs} ms.`,
        );
        push('Result matches. The readout is the last mile.', 'success');
      } else {
        setStatusMessage(
          `Returned ${queryResult.rows.length.toLocaleString()} rows in ${queryResult.durationMs} ms.`,
        );
      }
    } catch (caught) {
      setError(errorMessage(caught));
      setStatus('error');
      setStatusMessage('The engine stopped before returning a result.');
      recordRun(problem.id, route, {
        code,
        solved: false,
        hintsUsed,
        solutionViewed,
        minutes: minutesSpent(),
      });
    } finally {
      setRunning(false);
    }
  };

  const switchRoute = (nextRoute: Route) => {
    if (nextRoute === route) return;
    saveCode(problem.id, route, code);
    setRoute(nextRoute);
    const saved = getProblemState(problem.id, nextRoute);
    push(
      saved.code
        ? `Your ${nextRoute === 'sql' ? 'SQL' : 'pandas'} code is back.`
        : `${nextRoute === 'sql' ? 'SQL' : 'pandas'} starter loaded. Same question, different instrument.`,
      'default',
    );
  };

  const resetCode = () => {
    setCode(problem.starter[route]);
    setResult(null);
    setReport(null);
    setError(null);
    setFailedCheck(false);
    push('Starter restored. Your saved attempt is still in the thread.', 'default');
  };

  const revealNextHint = () => {
    const next = Math.min(3, hintsUsed + 1);
    setHintsUsed(next);
    saveSupport(problem.id, route, next, solutionViewed);
    if (next === 3) push('All three hints are open. The model solution is available.', 'default');
  };

  const showSolution = () => {
    setHintsOpen(false);
    setSolutionRoute(route);
    setSolutionViewed(true);
    setSolutionOpen(true);
    revealSolution(problem.id, route);
    saveSupport(problem.id, route, hintsUsed, true);
  };

  const readout = (
    <Readout
      key={`${problem.id}-${route}`}
      problem={problem}
      value={state.readout}
      solved={solved}
      onSave={(text, checks) => {
        saveReadout(problem.id, route, text, checks);
        push('Readout saved. The frame is complete.', 'success');
      }}
    />
  );

  return (
    <div className="problem-page">
      <div className="workroom-top">
        <div className="workroom-top__left">
          <Link to="/path" className="text-btn"><ArrowLeft size={14} /> Learn</Link>
          <span className="workroom-top__slash">/</span>
          <span className="mono">{module?.title}</span>
          <span className="workroom-top__title">
            <strong>{problem.title}</strong>
            <span className="mono">{formatProblemNumber(problem)}</span>
          </span>
        </div>
        <div className="workroom-top__right">
          {hasOneProof && (
            <button
              type="button"
              className={`btn btn--ghost compare-trigger ${hasDualProof ? '' : 'is-locked'}`}
              onClick={() => setCompareOpen(true)}
              aria-label={hasDualProof ? 'Compare both routes' : 'Dual proof, one route complete'}
            >
              {hasDualProof ? <Spark size={14} /> : <Lock size={14} />}
              <span>{hasDualProof ? 'Dual proof' : 'Dual proof 1/2'}</span>
            </button>
          )}
          <span className={`engine-state engine-state--${status}`}>
            <span className="engine-state__dot" />
            {status === 'running' ? 'Running' : status === 'error' ? 'Engine error' : solved ? 'Solved' : 'Ready'}
          </span>
          <RouteToggle value={route} onChange={switchRoute} size="sm" />
          <button type="button" className="btn btn--vermilion run-btn" onClick={run} disabled={running}>
            <Play size={15} /> {running ? 'Running' : 'Run'}
            <kbd>⌘↵</kbd>
          </button>
        </div>
      </div>

      <div className="workroom-steps" aria-label="Problem steps">
        <div className="workroom-step is-done">
          <span className="workroom-step__num">1</span>
          <div><strong>Read the brief</strong><small>Understand the question and deliverable.</small></div>
        </div>
        <div className={`workroom-step ${solved ? 'is-done' : 'is-active'}`}>
          <span className="workroom-step__num">2</span>
          <div><strong>Run and check</strong><small>Write the query or pandas code.</small></div>
        </div>
        <button
          type="button"
          className={`workroom-step ${solved && readoutSaved ? 'is-done' : solved ? 'is-active' : ''}`}
          onClick={() => solved && setTab('readout')}
          disabled={!solved}
        >
          <span className="workroom-step__num">3</span>
          <div><strong>Write the readout</strong><small>Explain the finding and the next step.</small></div>
        </button>
      </div>

      <div className="workroom">
        <aside className="brief-pane">
          <div className="brief-pane__scroll">
            <div className="brief-head">
              <div className="kicker">The brief · {module?.domain}</div>
              <h1>{problem.title}</h1>
              <div className="brief-meta">
                <span className={`difficulty difficulty--${problem.difficulty}`}>
                  {DIFFICULTY_LABEL[problem.difficulty]}
                </span>
                <span><Clock size={13} /> {problem.estimatedMinutes} min</span>
                <span><Table size={13} /> {problem.tablesUsed.length} tables</span>
              </div>
            </div>

            <Markdown content={problem.briefMd} className="brief-copy" />

            <div className="brief-question">
              <span className="kicker">The question</span>
              <p>{problem.questionMd}</p>
            </div>

            <div className="brief-deliverable">
              <span className="kicker">Deliverable</span>
              <Markdown content={problem.deliverableMd} />
            </div>

            <div className="brief-constraints">
              <span className="kicker">Constraints</span>
              <ul>
                {problem.constraints.map((constraint) => (
                  <li key={constraint}><Check size={13} /> {constraint}</li>
                ))}
              </ul>
            </div>

            <SchemaBrowser datasetId={problem.datasetId} tablesUsed={problem.tablesUsed} />

            <button type="button" className="hint-callout" onClick={() => setHintsOpen(true)}>
              <span className="hint-callout__icon"><Hint size={18} /></span>
              <span>
                <strong>Stuck in the right way?</strong>
                <span>Three levels of hint. No answer dumping.</span>
              </span>
              <span className="mono">{hintsUsed}/3</span>
            </button>
          </div>
        </aside>

        <section className="work-pane">
          <div className="editor-panel">
            <div className="editor-head">
              <div className="editor-head__left">
                <span className="editor-file">
                  <span className="editor-file__dot" />
                  {route === 'sql' ? 'query.sql' : 'analysis.py'}
                </span>
                <span className="editor-head__hint">⌘↵ to run</span>
              </div>
              <div className="editor-head__right">
                <button type="button" className="text-btn" onClick={resetCode}>
                  <Rotate size={14} /> Reset
                </button>
                <button type="button" className="btn btn--vermilion editor-run" onClick={run} disabled={running}>
                  <Play size={14} /> {running ? 'Running' : 'Run'}
                </button>
              </div>
            </div>
            <CodeEditor
              value={code}
              onChange={setCode}
              language={route === 'sql' ? 'sql' : 'python'}
              onRun={run}
              minHeight={330}
            />
            <div className="editor-status" aria-live="polite">
              <span className={`editor-status__dot editor-status__dot--${status}`} />
              <span>{statusMessage || (route === 'sql' ? 'DuckDB runs locally in your browser.' : 'pandas runs in a local Python worker. First boot is about 30 MB.')}</span>
              {result && (
                <span className="editor-status__metrics mono">
                  {result.rowCount.toLocaleString()} rows · {result.durationMs} ms
                </span>
              )}
            </div>
          </div>

          <div className="output-panel">
            <div className="output-tabs" role="tablist" aria-label="Result views">
              <button
                type="button"
                role="tab"
                aria-selected={tab === 'result'}
                className={tab === 'result' ? 'is-active' : ''}
                onClick={() => setTab('result')}
              >
                Result
                {report?.passed && <span className="tab-dot tab-dot--pass" />}
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={tab === 'chart'}
                className={tab === 'chart' ? 'is-active' : ''}
                onClick={() => setTab('chart')}
              >
                Chart
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={tab === 'readout'}
                className={tab === 'readout' ? 'is-active' : ''}
                onClick={() => setTab('readout')}
              >
                Readout
                {solved && !readoutSaved && <span className="tab-dot" />}
              </button>
            </div>

            <CheckPanel
              report={report}
              error={error}
              running={running}
              expectedColumns={problem.expected.columns}
              onHint={() => setHintsOpen(true)}
              onSolution={showSolution}
              canRevealSolution={canRevealSolution}
              solutionViewed={solutionViewed}
              hintsUsed={hintsUsed}
            />

            {restoredSnapshot && state.lastResult && (
              <div className="result-snapshot">
                <div>
                  <span className="kicker">Saved result</span>
                  <p>
                    Last verified {new Date(state.lastResult.capturedAt).toLocaleString('en-US', {
                      month: 'short',
                      day: 'numeric',
                      hour: 'numeric',
                      minute: '2-digit',
                    })}
                    {state.lastResult.truncated
                      ? ` · showing first ${state.lastResult.rows.length} of ${state.lastResult.rowCount.toLocaleString()} rows`
                      : ` · ${state.lastResult.rowCount.toLocaleString()} rows`}
                  </p>
                </div>
                <button type="button" className="text-btn" onClick={run} disabled={running}>
                  Re-run to refresh
                </button>
              </div>
            )}

            <div className="output-content">
              {tab === 'result' && result && (
                <ResultTable columns={result.columns} rows={result.rows} />
              )}
              {tab === 'result' && !result && solved && (
                <div className="replay-result">
                  <div>
                    <span className="kicker">Frame complete</span>
                    <p>This brief is solved. Run your saved code to see the result and chart again.</p>
                  </div>
                  <button type="button" className="btn btn--ghost" onClick={run} disabled={running}>
                    <Play size={15} /> Run saved code
                  </button>
                </div>
              )}
              {tab === 'result' && !result && !solved && (
                <ResultTable
                  columns={[]}
                  rows={[]}
                  emptyLabel="Run the query or the pandas cell. The result will land here."
                />
              )}
              {tab === 'chart' && (
                <ChartView
                  columns={result?.columns ?? []}
                  rows={result?.rows ?? []}
                  spec={chartSpec}
                  onChange={(nextSpec) => {
                    setChartSpec(nextSpec);
                    saveChart(problem.id, route, nextSpec);
                  }}
                  title={`${problem.title} · ${route === 'sql' ? 'SQL' : 'pandas'}`}
                />
              )}
              {tab === 'readout' && readout}

              {solved && readoutSaved && (
                <div className="next-frame-bar">
                  <div>
                    <span className="kicker">Frame complete</span>
                    <strong>{nextAfter ? nextAfter.title : 'Open a portfolio project'}</strong>
                  </div>
                  <div className="next-frame-bar__actions">
                    {nextAfter ? (
                      <Link to={`/problem/${nextAfter.slug}`} className="btn btn--ink">
                        Next brief <ArrowRight size={16} />
                      </Link>
                    ) : (
                      <Link to="/projects" className="btn btn--ink">
                        Open projects <ArrowRight size={16} />
                      </Link>
                    )}
                    <button
                      type="button"
                      className="text-btn"
                      onClick={() => void exportArtifact()}
                    >
                      <Download size={14} /> Download artifact
                    </button>
                    <Link to="/path" className="text-btn">Back to the path</Link>
                  </div>
                </div>
              )}
            </div>
          </div>
        </section>
      </div>

      <Drawer
        open={hintsOpen}
        onClose={() => setHintsOpen(false)}
        eyebrow={`Hint ladder · ${problem.estimatedMinutes} min brief`}
        title="A little more thinking."
        footer={<button type="button" className="btn btn--ghost" onClick={() => setHintsOpen(false)}>Back to the work</button>}
      >
        <HintLadder
          hints={problem.hints}
          used={hintsUsed}
          onRevealNext={revealNextHint}
          onShowSolution={showSolution}
          canShowSolution={canRevealSolution}
          solutionViewed={solutionViewed}
        />
      </Drawer>

      <CompareRoutes
        open={compareOpen}
        onClose={() => setCompareOpen(false)}
        problem={problem}
        sqlState={sqlState}
        pandasState={pandasState}
        sqlSolved={sqlSolved}
        pandasSolved={pandasSolved}
        onSwitch={(nextRoute) => {
          switchRoute(nextRoute);
          setCompareOpen(false);
        }}
      />

      <Drawer
        open={solutionOpen}
        onClose={() => setSolutionOpen(false)}
        eyebrow="Model solution"
        title="The reasoning, not just the code."
        footer={<button type="button" className="btn btn--ghost" onClick={() => setSolutionOpen(false)}>Close</button>}
      >
        <div className="solution">
          <RouteToggle value={solutionRoute} onChange={setSolutionRoute} />
          <CodeBlock
            code={problem.solution[solutionRoute]}
            language={solutionRoute === 'sql' ? 'sql' : 'python'}
            title={solutionRoute === 'sql' ? 'model.sql' : 'model.py'}
          />
          <div className="solution__explanation">
            <span className="kicker">Why it works</span>
            <p>{problem.solution.explanation}</p>
          </div>
          <div className="solution__note">
            <strong>Use it as a comparison, not a copy.</strong>
            <p>Re-run the problem in the other route after you close this. The second pass is where the transfer happens.</p>
          </div>
          <button
            type="button"
            className="text-btn"
            onClick={() => {
              setSolutionOpen(false);
              navigate(`/path`);
            }}
          >
            Back to the path
          </button>
        </div>
      </Drawer>
    </div>
  );
}
