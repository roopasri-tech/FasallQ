import { Link } from 'react-router-dom';
import { Home } from 'lucide-react';

export default function NotFoundPage() {
  return (
    <div className="min-h-[70vh] flex flex-col items-center justify-center px-6 text-center">
      <p className="text-6xl font-extrabold text-brand-700">404</p>
      <h1 className="text-2xl font-bold text-slate-900 mt-3">Page Not Found</h1>
      <p className="text-sm text-slate-500 mt-2 max-w-md">
        The page you requested does not exist or has moved.
      </p>
      <Link to="/" className="btn-primary mt-6">
        <Home className="h-4 w-4" />
        Back to Home
      </Link>
    </div>
  );
}
