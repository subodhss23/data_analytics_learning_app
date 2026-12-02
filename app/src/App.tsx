import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
  useLocation,
} from 'react-router-dom';
import { useEffect, type ReactNode } from 'react';
import { ProgressProvider, useProgress } from './lib/progress';
import { ThemeProvider } from './lib/theme';
import { ToastProvider } from './components/Toast';
import { Shell } from './components/Shell';
import { Landing } from './pages/Landing';
import { Onboarding } from './pages/Onboarding';
import { Desk } from './pages/Desk';
import { PathPage } from './pages/PathPage';
import { LessonPage } from './pages/LessonPage';
import { ProblemPage } from './pages/ProblemPage';
import { CaseFiles } from './pages/CaseFiles';
import { DatasetDetail } from './pages/DatasetDetail';
import { Projects } from './pages/Projects';
import { ProjectDetail } from './pages/ProjectDetail';
import { Evidence } from './pages/Evidence';
import { Pricing } from './pages/Pricing';
import { Settings } from './pages/Settings';
import { NotFound } from './pages/NotFound';

function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior });
  }, [pathname]);
  return null;
}

function RequireProfile({ children }: { children: ReactNode }) {
  const { profile } = useProgress();
  if (!profile) return <Navigate to="/start" replace />;
  return <>{children}</>;
}

function AppRoutes() {
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route path="/" element={<Landing />} />
        <Route path="/start" element={<Onboarding />} />
        <Route
          path="/desk"
          element={<RequireProfile><Desk /></RequireProfile>}
        />
        <Route
          path="/path"
          element={<RequireProfile><PathPage /></RequireProfile>}
        />
        <Route
          path="/lesson/:slug"
          element={<RequireProfile><LessonPage /></RequireProfile>}
        />
        <Route
          path="/problem/:slug"
          element={<RequireProfile><ProblemPage /></RequireProfile>}
        />
        <Route
          path="/case-files"
          element={<RequireProfile><CaseFiles /></RequireProfile>}
        />
        <Route
          path="/case-files/:datasetId"
          element={<RequireProfile><DatasetDetail /></RequireProfile>}
        />
        <Route
          path="/projects"
          element={<RequireProfile><Projects /></RequireProfile>}
        />
        <Route
          path="/projects/:slug"
          element={<RequireProfile><ProjectDetail /></RequireProfile>}
        />
        <Route
          path="/evidence"
          element={<RequireProfile><Evidence /></RequireProfile>}
        />
        <Route
          path="/pricing"
          element={<RequireProfile><Pricing /></RequireProfile>}
        />
        <Route
          path="/settings"
          element={<RequireProfile><Settings /></RequireProfile>}
        />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <ThemeProvider>
        <ProgressProvider>
          <ToastProvider>
            <ScrollToTop />
            <AppRoutes />
          </ToastProvider>
        </ProgressProvider>
      </ThemeProvider>
    </BrowserRouter>
  );
}
