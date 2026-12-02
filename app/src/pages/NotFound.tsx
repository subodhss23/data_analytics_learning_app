import { Link } from 'react-router-dom';
import { ArrowRight } from '../components/Icons';

export function NotFound() {
  return (
    <div className="not-found">
      <div className="kicker">404 · a page not in the file</div>
      <h1>This frame has no data.</h1>
      <p>
        The page you asked for is not on the desk. The path is still where you left it.
      </p>
      <div className="not-found__actions">
        <Link to="/desk" className="btn btn--ink">Return to the desk <ArrowRight size={16} /></Link>
        <Link to="/path" className="text-btn">Open the path</Link>
      </div>
    </div>
  );
}
