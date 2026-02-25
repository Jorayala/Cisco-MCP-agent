import React, { useState, useEffect, useCallback } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ReferenceLine, ResponsiveContainer, Legend
} from 'recharts';
import { Activity, AlertTriangle, BarChart2, ChevronDown, ChevronUp, RefreshCw } from 'lucide-react';
import { APP_CONFIG } from '../config/appConfig';

// ─── Types ────────────────────────────────────────────────────────────────────

interface DashboardStats {
  total_forecasts: number;
  forecasts_by_resource: Record<string, number>;
  total_slo_violations: number;
  violations_by_resource: Record<string, number>;
  last_forecast_time: string | null;
}

interface ForecastRun {
  id: number;
  resource_type: string;
  horizon_hours: number;
  current_value: number;
  predicted_value: number;
  slo_threshold: number;
  will_violate: boolean;
  time_to_violation_minutes: number | null;
  model_version: string;
  is_mock: boolean;
  timestamp: string;
}

interface TimeSeriesPoint {
  time_offset_minutes: number;
  mean_value: number;
  q10_value: number;
  q25_value: number;
  q50_value: number;
  q75_value: number;
  q90_value: number;
}

interface ForecastDetail extends ForecastRun {
  time_series: TimeSeriesPoint[];
}

interface AnomalyRun {
  id: number;
  resource_type: string;
  detection_time: string;
  total_anomalies: number;
  anomaly_threshold: number;
  model_version: string;
  is_mock: boolean;
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

const RESOURCE_LABELS: Record<string, string> = {
  cpu: 'CPU',
  memory: 'Memory',
  health_score: 'Health Score',
};

const RESOURCE_COLORS: Record<string, string> = {
  cpu: '#3b82f6',
  memory: '#8b5cf6',
  health_score: '#10b981',
};

function fmtTime(iso: string | null): string {
  if (!iso) return '—';
  return new Date(iso).toLocaleString();
}

function fmtVal(v: number | null | undefined): string {
  if (v == null) return '—';
  return `${v.toFixed(1)}%`;
}

// ─── Stat Card ────────────────────────────────────────────────────────────────

function StatCard({ label, value, icon, accent }: {
  label: string;
  value: string | number;
  icon: React.ReactNode;
  accent: string;
}) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl p-5 shadow flex items-center gap-4">
      <div className={`p-3 rounded-lg ${accent}`}>{icon}</div>
      <div>
        <p className="text-sm text-gray-500 dark:text-gray-400">{label}</p>
        <p className="text-2xl font-bold text-gray-900 dark:text-white">{value}</p>
      </div>
    </div>
  );
}

// ─── Forecast Chart ───────────────────────────────────────────────────────────

function ForecastChart({ detail }: { detail: ForecastDetail }) {
  const data = detail.time_series.map(p => ({
    t: p.time_offset_minutes,
    mean: +p.mean_value.toFixed(2),
    q10: +p.q10_value.toFixed(2),
    q25: +p.q25_value.toFixed(2),
    q75: +p.q75_value.toFixed(2),
    q90: +p.q90_value.toFixed(2),
    band_outer: [+p.q10_value.toFixed(2), +p.q90_value.toFixed(2)] as [number, number],
    band_inner: [+p.q25_value.toFixed(2), +p.q75_value.toFixed(2)] as [number, number],
  }));

  const color = RESOURCE_COLORS[detail.resource_type] ?? '#3b82f6';

  if (data.length === 0) {
    return (
      <p className="text-sm text-gray-400 italic py-4 text-center">
        No time-series data available for this forecast.
      </p>
    );
  }

  return (
    <div className="mt-4">
      <ResponsiveContainer width="100%" height={280}>
        <AreaChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id={`outer-${detail.id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={color} stopOpacity={0.15} />
              <stop offset="95%" stopColor={color} stopOpacity={0.05} />
            </linearGradient>
            <linearGradient id={`inner-${detail.id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={color} stopOpacity={0.35} />
              <stop offset="95%" stopColor={color} stopOpacity={0.1} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" strokeOpacity={0.3} />
          <XAxis
            dataKey="t"
            tickFormatter={v => `${v}m`}
            tick={{ fontSize: 11, fill: '#9ca3af' }}
            label={{ value: 'Time offset (min)', position: 'insideBottom', offset: -2, fontSize: 11, fill: '#9ca3af' }}
          />
          <YAxis
            tickFormatter={v => `${v}%`}
            tick={{ fontSize: 11, fill: '#9ca3af' }}
            domain={[0, 100]}
            width={42}
          />
          <Tooltip
            contentStyle={{ background: '#1f2937', border: '1px solid #374151', borderRadius: 8 }}
            labelStyle={{ color: '#9ca3af', fontSize: 12 }}
            itemStyle={{ fontSize: 12 }}
            formatter={(v: number) => `${v.toFixed(1)}%`}
            labelFormatter={v => `T+${v} min`}
          />
          <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />

          {/* Outer band q10–q90 */}
          <Area
            type="monotone"
            dataKey="q90"
            stroke="none"
            fill={`url(#outer-${detail.id})`}
            name="P10–P90"
            legendType="rect"
          />
          <Area
            type="monotone"
            dataKey="q10"
            stroke="none"
            fill="white"
            fillOpacity={0}
            name=" "
            legendType="none"
          />

          {/* Inner band q25–q75 */}
          <Area
            type="monotone"
            dataKey="q75"
            stroke="none"
            fill={`url(#inner-${detail.id})`}
            name="P25–P75"
            legendType="rect"
          />
          <Area
            type="monotone"
            dataKey="q25"
            stroke="none"
            fill="white"
            fillOpacity={0}
            name=" "
            legendType="none"
          />

          {/* Mean line */}
          <Area
            type="monotone"
            dataKey="mean"
            stroke={color}
            strokeWidth={2.5}
            fill="none"
            dot={false}
            name="Mean"
          />

          {/* SLO threshold */}
          <ReferenceLine
            y={detail.slo_threshold}
            stroke="#ef4444"
            strokeDasharray="6 3"
            label={{ value: `SLO ${detail.slo_threshold}%`, position: 'right', fontSize: 11, fill: '#ef4444' }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

// ─── Forecast Row ─────────────────────────────────────────────────────────────

function ForecastRow({ run }: { run: ForecastRun }) {
  const [expanded, setExpanded] = useState(false);
  const [detail, setDetail] = useState<ForecastDetail | null>(null);
  const [loading, setLoading] = useState(false);

  const toggle = async () => {
    if (!expanded && !detail) {
      setLoading(true);
      try {
        const res = await fetch(`${APP_CONFIG.BACKEND_URL}/forecasts/${run.id}`);
        if (res.ok) setDetail(await res.json());
      } finally {
        setLoading(false);
      }
    }
    setExpanded(prev => !prev);
  };

  const color = RESOURCE_COLORS[run.resource_type] ?? '#3b82f6';
  const label = RESOURCE_LABELS[run.resource_type] ?? run.resource_type;

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow mb-3 overflow-hidden">
      <button
        onClick={toggle}
        className="w-full flex items-center gap-3 px-5 py-4 text-left hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors"
      >
        {/* Color dot */}
        <span className="w-3 h-3 rounded-full flex-shrink-0" style={{ background: color }} />

        {/* Resource + timestamp */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-semibold text-gray-900 dark:text-white text-sm">{label}</span>
            {run.is_mock && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-yellow-100 dark:bg-yellow-900 text-yellow-700 dark:text-yellow-300">
                demo
              </span>
            )}
            {run.will_violate && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-red-100 dark:bg-red-900 text-red-600 dark:text-red-400 flex items-center gap-1">
                <AlertTriangle className="w-3 h-3" /> SLO violation
              </span>
            )}
          </div>
          <p className="text-xs text-gray-400 mt-0.5">{fmtTime(run.timestamp)}</p>
        </div>

        {/* Values */}
        <div className="hidden sm:flex items-center gap-6 text-sm">
          <div className="text-center">
            <p className="text-gray-400 text-xs">Current</p>
            <p className="font-medium text-gray-700 dark:text-gray-200">{fmtVal(run.current_value)}</p>
          </div>
          <div className="text-center">
            <p className="text-gray-400 text-xs">Predicted</p>
            <p className={`font-medium ${run.will_violate ? 'text-red-500' : 'text-green-500'}`}>
              {fmtVal(run.predicted_value)}
            </p>
          </div>
          <div className="text-center">
            <p className="text-gray-400 text-xs">Horizon</p>
            <p className="font-medium text-gray-700 dark:text-gray-200">{run.horizon_hours}h</p>
          </div>
        </div>

        {/* Expand icon */}
        <span className="text-gray-400 ml-2 flex-shrink-0">
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </span>
      </button>

      {expanded && (
        <div className="px-5 pb-5 border-t border-gray-100 dark:border-gray-700">
          {loading ? (
            <p className="text-sm text-gray-400 py-4 text-center animate-pulse">Loading chart…</p>
          ) : detail ? (
            <ForecastChart detail={detail} />
          ) : (
            <p className="text-sm text-red-400 py-4 text-center">Failed to load detail.</p>
          )}
        </div>
      )}
    </div>
  );
}

// ─── Main Dashboard ───────────────────────────────────────────────────────────

export function ForecastDashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [forecasts, setForecasts] = useState<ForecastRun[]>([]);
  const [anomalies, setAnomalies] = useState<AnomalyRun[]>([]);
  const [filter, setFilter] = useState<string>('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [statsRes, forecastsRes, anomaliesRes] = await Promise.all([
        fetch(`${APP_CONFIG.BACKEND_URL}/forecasts/dashboard/stats`),
        fetch(`${APP_CONFIG.BACKEND_URL}/forecasts/?limit=50`),
        fetch(`${APP_CONFIG.BACKEND_URL}/forecasts/anomalies/recent?hours=48`),
      ]);

      if (!statsRes.ok || !forecastsRes.ok || !anomaliesRes.ok) {
        throw new Error('One or more forecast endpoints failed');
      }

      const [s, f, a] = await Promise.all([
        statsRes.json(),
        forecastsRes.json(),
        anomaliesRes.json(),
      ]);

      setStats(s);
      setForecasts(f);
      setAnomalies(a);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const filtered = filter === 'all'
    ? forecasts
    : forecasts.filter(f => f.resource_type === filter);

  const resourceTypes = ['all', ...Array.from(new Set(forecasts.map(f => f.resource_type)))];

  return (
    <div className="max-w-5xl mx-auto px-4 py-6">

      {/* Header row */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
            <BarChart2 className="w-5 h-5 text-blue-500" />
            Forecast Dashboard
          </h2>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-0.5">
            Time-series predictions · SLO monitoring · Anomaly detection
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

      {/* Stats cards */}
      {stats && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">
          <StatCard
            label="Total Forecasts"
            value={stats.total_forecasts}
            icon={<BarChart2 className="w-5 h-5 text-blue-600" />}
            accent="bg-blue-50 dark:bg-blue-900/30"
          />
          <StatCard
            label="SLO Violations"
            value={stats.total_slo_violations}
            icon={<AlertTriangle className="w-5 h-5 text-red-500" />}
            accent="bg-red-50 dark:bg-red-900/30"
          />
          <StatCard
            label="Anomaly Runs (48h)"
            value={anomalies.length}
            icon={<Activity className="w-5 h-5 text-purple-500" />}
            accent="bg-purple-50 dark:bg-purple-900/30"
          />
        </div>
      )}

      {/* Filter tabs */}
      <div className="flex gap-2 mb-4 flex-wrap">
        {resourceTypes.map(rt => (
          <button
            key={rt}
            onClick={() => setFilter(rt)}
            className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
              filter === rt
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
            }`}
          >
            {rt === 'all' ? 'All' : RESOURCE_LABELS[rt] ?? rt}
            {rt !== 'all' && stats?.forecasts_by_resource[rt] != null && (
              <span className="ml-1.5 opacity-70">{stats.forecasts_by_resource[rt]}</span>
            )}
          </button>
        ))}
      </div>

      {/* Forecast list */}
      <section className="mb-8">
        {loading ? (
          <div className="space-y-3">
            {[1, 2, 3].map(i => (
              <div key={i} className="h-16 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" />
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <BarChart2 className="w-10 h-10 mx-auto mb-3 opacity-30" />
            <p>No forecasts found. Ask the agent to run a forecast first.</p>
          </div>
        ) : (
          filtered.map(run => <ForecastRow key={run.id} run={run} />)
        )}
      </section>

      {/* Recent Anomalies */}
      {anomalies.length > 0 && (
        <section>
          <h3 className="text-sm font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-3">
            Recent Anomaly Runs (48h)
          </h3>
          <div className="overflow-hidden rounded-xl shadow">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 dark:bg-gray-700 text-gray-500 dark:text-gray-400 text-xs uppercase">
                <tr>
                  <th className="px-4 py-3 text-left">Resource</th>
                  <th className="px-4 py-3 text-left">Detected</th>
                  <th className="px-4 py-3 text-right">Anomalies</th>
                  <th className="px-4 py-3 text-right">Threshold</th>
                  <th className="px-4 py-3 text-center">Source</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100 dark:divide-gray-700 bg-white dark:bg-gray-800">
                {anomalies.map(a => (
                  <tr key={a.id} className="hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors">
                    <td className="px-4 py-3 font-medium text-gray-900 dark:text-white">
                      <span
                        className="w-2 h-2 rounded-full inline-block mr-2"
                        style={{ background: RESOURCE_COLORS[a.resource_type] ?? '#6b7280' }}
                      />
                      {RESOURCE_LABELS[a.resource_type] ?? a.resource_type}
                    </td>
                    <td className="px-4 py-3 text-gray-500 dark:text-gray-400">{fmtTime(a.detection_time)}</td>
                    <td className="px-4 py-3 text-right">
                      <span className={`font-semibold ${a.total_anomalies > 0 ? 'text-red-500' : 'text-green-500'}`}>
                        {a.total_anomalies}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right text-gray-500 dark:text-gray-400">
                      {a.anomaly_threshold}
                    </td>
                    <td className="px-4 py-3 text-center">
                      {a.is_mock ? (
                        <span className="text-xs px-2 py-0.5 rounded-full bg-yellow-100 dark:bg-yellow-900 text-yellow-700 dark:text-yellow-300">demo</span>
                      ) : (
                        <span className="text-xs px-2 py-0.5 rounded-full bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300">live</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
