import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";

export default function NotFoundPage() {
  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-[#F3EDE2] dark:bg-[#0B120F]">
      <div className="max-w-lg w-full obsidian-panel p-10 text-center space-y-5">
        <p className="font-mono text-xs uppercase tracking-[0.26em] text-copper-300">Error 404</p>
        <h1 className="font-display text-5xl text-white">Page not found.</h1>
        <p className="text-sm text-[#B4C4BA]">
          The requested lifecycle route does not exist or has been archived.
        </p>
        <div className="flex justify-center gap-3 pt-2">
          <Link to="/" className="editorial-btn-copper text-xs">
            <ArrowLeft className="w-4 h-4" /> Home
          </Link>
          <Link to="/app/dashboard" className="px-5 py-2.5 rounded-full border border-white/25 text-xs text-white hover:bg-white/10">
            Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
