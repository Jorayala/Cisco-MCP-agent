import React, { useState, useEffect, useCallback } from 'react';
import { Shield, RefreshCw, CheckCircle, XCircle, Clock, ChevronDown, ChevronUp } from 'lucide-react';
import { APP_CONFIG } from '../config/appConfig';

// ─── Types ────────────────────────────────────────────────────────────────────

interface AuditEntry {
  id: number;
  session_id: string | null;
  user_question: string;
  tool_name: string;
  tool_args: string;        // JSON string
  result_preview: string;
  success: boolean;
  timestamp: string;
}

interface AuditStats {
  total_calls: number;
  unique_tools: number;
  by_tool: Record<string, { calls: number; errors: number }>;
  hours: number;
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

function fmtTime(iso: string): string {
  return new Date(iso).toLocaleString();
}

function parseArgs(raw: string): string {
  try {
    const obj = JSON.parse(raw);
    return Object.entries(obj)
      .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
      .join(' · ');
  } catch {
    return raw;
  }
}

const TOOL_COLORS: Record<string, string> = {
  get_intersight_servers: 'bg-blue-100 dark:bg-blue-900/40 text-blue-700 dark:text-blue-300',
  get_intersight_alarms: 'bg-yellow-100 dark:bg-yellow-900/40 text-yellow-700 dark:text-yellow-300',
  create_intersight_server_profile: 'bg-red-100 dark:bg-red-900/40 text-red-700 dark:text-red-300',
  get_aci_tenants: 'bg-purple-100 dark:bg-purple-900/40 text-purple-700 dark:text-purple-300',
  create_tenant: 'bg-red-100 dark:bg-red-900/40 text-red-700 dark:text-red-300',
  forecast_resource_usage: 'bg-green-100 dark:bg-green-900/40 text-green-700 dark:text-green-300',
  detect_anomalies: 'bg-orange-100 dark:bg-orange-900/40 text-orange-700 dark:text-orange-300',
  ask_rag: 'bg-indigo-100 dark:bg-indigo-900/40 text-indigo-700 dark:text-indigo-300',
};

function toolBadge(name: string) {
  const cls = TOOL_COLORS[name] ?? 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300';
  return <span className={`text-xs font-mono px-2 py-0.5 rounded-full ${cls}`}>{name}</span>;
}

// ─── Audit Row ────────────────────────────────────────────────────────────────

function AuditRow({ entry }: { entry: AuditEntry }) {
  const [expanded, setExpanded] = useState(false);
  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow mb-2 overflow-hidden">
      <button
        onClick={() => setExpanded(p => !p)}
        className="w-full flex items-center gap-3 px-4 py-3 text-left hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors"
      >
        {entry.success
          ? <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0" />
          : <XCircle className="w-4 h-4 text-red-500 flex-shrink-0" />}

        {toolBadge(entry.tool_name)}

        <p className="flex-1 text-sm text-gray-600 dark:text-gray-300 truncate min-w-0">
          {entry.user_question}
        </p>

        <span className="flex items-center gap-1 text-xs text-gray-400 flex-shrink-0">
          <Clock className="w-3 h-3" />
          {fmtTime(entry.timestamp)}
        </span>

        {expanded
          ? <ChevronUp className="w-4 h-4 text-gray-400 flex-shrink-0" />
          : <ChevronDown className="w-4 h-4 text-gray-400 flex-shrink-0" />}
      </button>

      {expanded && (
        <div className="px-4 pb-4 border-t border-gray-100 dark:border-gray-700 space-y-3 pt-3">
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase mb-1">Arguments</p>
            <p className="text-sm text-gray-700 dark:text-gray-300 font-mono bg-gray-50 dark:bg-gray-900 rounded p-2 break-all">
              {parseArgs(entry.tool_args) || '(none)'}
            </p>
          </div>
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase mb-1">Result preview</p>
            <p className={`text-sm font-mono bg-gray-50 dark:bg-gray-900 rounded p-2 break-all whitespace-pre-wrap ${
              entry.success ? 'text-gray-700 dark:text-gray-300' : 'text-red-600 dark:text-red-400'
            }`}>
              {entry.result_preview || '(empty)'}
            </p>
          </div>
          {entry.session_id && (
            <p className="text-xs text-gray-400">Session: <span className="font-mono">{entry.session_id}</span></p>
          )}
        </div>
      )}
    </div>
  );
}

// ─── Main Component ───────────────────────────────────────────────────────────

export function AuditLogView() {
  const [entries, setEntries] = useState<AuditEntry[]>([]);
  const [stats, setStats] = useState<AuditStats | null>(null);
  const [toolFilter, setToolFilter] = useState<string>('all');
  const [hours, setHours] = useState<number>(24);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({ hours: String(hours), limit: '200' });
      if (toolFilter !== 'all') params.set('tool_name', toolFilter);

      const [entriesRes, statsRes] = await Promise.all([
        fetch(`${APP_CONFIG.BACKEND_URL}/audit/?${params}`),
        fetch(`${APP_CONFIG.BACKEND_URL}/audit/stats?hours=${hours}`),
      ]);

      if (!entriesRes.ok || !statsRes.ok) throw new Error('Audit endpoints failed');

      const [e, s] = await Promise.all([entriesRes.json(), statsRes.json()]);
      setEntries(e);
      setStats(s);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }, [hours, toolFilter]);

  useEffect(() => { load(); }, [load]);

  const allTools = stats ? Object.keys(stats.by_tool).sort() : [];

  return (
    <div className="max-w-5xl mx-auto px-4 py-6">

      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
            <Shield className="w-5 h-5 text-blue-500" />
            Tool Audit Log
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">
            Every tool call executed by the agent — args, result, success/failure
          </p>
        </div>
        <button
          onClick={load}
          disabled={loading}
          className="flex items-center gap-2 px-3 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-sm transition-colors"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="mb-4 p-4 rounded-lg bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 text-sm">
          {error}
        </div>
      )}

      {/* Stats row */}
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
          <div className="bg-white dark:bg-gray-800 rounded-xl p-4 shadow text-center">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.total_calls}</p>
            <p className="text-xs text-gray-400 mt-0.5">Total calls</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-4 shadow text-center">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{stats.unique_tools}</p>
            <p className="text-xs text-gray-400 mt-0.5">Unique tools</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-4 shadow text-center">
            <p className="text-2xl font-bold text-green-500">
              {entries.filter(e => e.success).length}
            </p>
            <p className="text-xs text-gray-400 mt-0.5">Successful</p>
          </div>
          <div className="bg-white dark:bg-gray-800 rounded-xl p-4 shadow text-center">
            <p className="text-2xl font-bold text-red-500">
              {entries.filter(e => !e.success).length}
            </p>
            <p className="text-xs text-gray-400 mt-0.5">Errors</p>
          </div>
        </div>
      )}

      {/* Controls */}
      <div className="flex flex-wrap gap-2 items-center mb-4">
        {/* Time window */}
        <div className="flex gap-1">
          {[6, 24, 72, 168].map(h => (
            <button
              key={h}
              onClick={() => setHours(h)}
              className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                hours === h
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
              }`}
            >
              {h < 24 ? `${h}h` : h === 24 ? '24h' : h === 72 ? '3d' : '7d'}
            </button>
          ))}
        </div>

        {/* Tool filter */}
        <div className="flex flex-wrap gap-1">
          <button
            onClick={() => setToolFilter('all')}
            className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
              toolFilter === 'all'
                ? 'bg-gray-800 dark:bg-gray-200 text-white dark:text-gray-900'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300'
            }`}
          >
            All tools
          </button>
          {allTools.map(t => (
            <button
              key={t}
              onClick={() => setToolFilter(t)}
              className={`px-3 py-1.5 rounded-full text-xs font-mono transition-colors ${
                toolFilter === t
                  ? 'bg-gray-800 dark:bg-gray-200 text-white dark:text-gray-900'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300'
              }`}
            >
              {t}
              {stats && (
                <span className="ml-1 opacity-60">{stats.by_tool[t]?.calls}</span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Entries */}
      {loading ? (
        <div className="space-y-2">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-12 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" />
          ))}
        </div>
      ) : entries.length === 0 ? (
        <div className="text-center py-16 text-gray-400">
          <Shield className="w-10 h-10 mx-auto mb-3 opacity-30" />
          <p>No tool calls recorded yet.</p>
          <p className="text-sm mt-1">Ask the agent something to see calls logged here.</p>
        </div>
      ) : (
        entries.map(e => <AuditRow key={e.id} entry={e} />)
      )}
    </div>
  );
}
