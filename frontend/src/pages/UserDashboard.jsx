import React, { useEffect, useState } from 'react';
import { toast } from 'react-toastify';
import { Download, Plus, Search, Trash2, Eye, Ruler, Calendar, AlertCircle } from 'lucide-react';
import { api } from '../services/api';

export default function UserDashboard({ onStartNew, onOpenSession }) {
  const [sessions, setSessions] = useState([]);
  const [search, setSearch] = useState('');
  const [genderFilter, setGenderFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadSessions = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.listSessions(search, genderFilter);
      setSessions(data);
    } catch (err) {
      setError(err.message);
      toast.error(err.message || 'Failed to load sessions.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSessions();
  }, [genderFilter]);

  const handleDelete = async (id) => {
    try {
      await api.deleteSession(id);
      setSessions((prev) => prev.filter((s) => s.id !== id));
      toast.success('Report session deleted.');
    } catch (err) {
      setError(err.message);
      toast.error(err.message || 'Failed to delete session.');
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">Measurement History & Reports</h1>
          <p className="mt-1 text-sm text-slate-400">
            Access saved measurement sessions, inspect 3D profiles, or download PDF reports.
          </p>
        </div>
        <button
          onClick={onStartNew}
          className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-600/25 transition hover:from-blue-500 hover:to-violet-500"
        >
          <Plus className="h-4 w-4" />
          Start New Scan
        </button>
      </div>

      {/* Filters */}
      <div className="mt-6 flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadSessions()}
            placeholder="Search by customer name or Report ID (e.g. ST360-...)"
            className="w-full rounded-xl border border-slate-800 bg-slate-900/70 py-2.5 pl-10 pr-4 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
          />
        </div>
        <select
          value={genderFilter}
          onChange={(e) => setGenderFilter(e.target.value)}
          className="rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-2.5 text-sm text-slate-200 focus:border-blue-500 focus:outline-none"
        >
          <option value="">All Profiles</option>
          <option value="male">Male Profile</option>
          <option value="female">Female Profile</option>
        </select>
        <button
          onClick={loadSessions}
          className="rounded-xl border border-slate-700 bg-slate-800/80 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-slate-700"
        >
          Search
        </button>
      </div>

      {error && (
        <div className="mt-6 flex items-center gap-2 rounded-xl border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-300">
          <AlertCircle className="h-4 w-4 shrink-0" />
          {error}
        </div>
      )}

      {loading ? (
        <div className="mt-10 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass-card h-48 animate-pulse rounded-2xl p-6" />
          ))}
        </div>
      ) : sessions.length === 0 ? (
        <div className="glass-card mt-10 rounded-3xl p-12 text-center">
          <Ruler className="mx-auto h-10 w-10 text-blue-400" />
          <h3 className="mt-4 text-lg font-bold text-white">No measurement sessions yet</h3>
          <p className="mt-1 text-sm text-slate-400">
            Start a body measurement scan to generate your 3D model, fabric estimates, and PDF report.
          </p>
          <button
            onClick={onStartNew}
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-500"
          >
            <Plus className="h-4 w-4" />
            Start New Measurement
          </button>
        </div>
      ) : (
        <div className="mt-8 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {sessions.map((s) => {
            const totalFabric = (s.garments || []).reduce(
              (acc, g) => acc + (g.estimated_fabric_meters || 0),
              0
            );
            return (
              <div key={s.id} className="glass-card flex flex-col justify-between rounded-2xl p-5">
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="rounded-md bg-blue-500/15 px-2 py-0.5 text-[11px] font-semibold text-blue-300">
                        {s.report_id}
                      </span>
                      <h3 className="mt-2 text-lg font-bold text-white">
                        {s.customer_name || 'Guest User'}
                      </h3>
                    </div>
                    <span className="rounded-full border border-slate-700 bg-slate-900 px-2.5 py-0.5 text-xs capitalize text-slate-300">
                      {s.gender}
                    </span>
                  </div>

                  <div className="mt-3 grid grid-cols-3 gap-2 rounded-xl border border-slate-800/80 bg-slate-900/50 p-3 text-center text-xs">
                    <div>
                      <div className="text-slate-400">Height</div>
                      <div className="font-bold text-white">{s.height_cm} cm</div>
                    </div>
                    <div>
                      <div className="text-slate-400">Garments</div>
                      <div className="font-bold text-white">{(s.garments || []).length}</div>
                    </div>
                    <div>
                      <div className="text-slate-400">Fabric</div>
                      <div className="font-bold text-blue-400">{totalFabric.toFixed(2)} m</div>
                    </div>
                  </div>

                  <div className="mt-3 flex items-center gap-1.5 text-xs text-slate-400">
                    <Calendar className="h-3.5 w-3.5" />
                    {new Date(s.created_at).toLocaleString()}
                  </div>
                </div>

                <div className="mt-5 flex items-center gap-2 border-t border-slate-800/80 pt-4">
                  <button
                    onClick={() => onOpenSession(s.id)}
                    className="flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-slate-800 px-3 py-2 text-xs font-semibold text-white transition hover:bg-slate-700"
                  >
                    <Eye className="h-3.5 w-3.5" />
                    Open
                  </button>
                  <a
                    href={api.getPdfUrl(s.id)}
                    target="_blank"
                    rel="noreferrer"
                    className="flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-blue-600/90 px-3 py-2 text-xs font-semibold text-white transition hover:bg-blue-500"
                  >
                    <Download className="h-3.5 w-3.5" />
                    PDF
                  </a>
                  <button
                    onClick={() => handleDelete(s.id)}
                    className="rounded-xl border border-slate-800 p-2 text-slate-400 transition hover:border-red-500/40 hover:bg-red-500/10 hover:text-red-400"
                    title="Delete Session & Data"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
