import React, { useEffect, useMemo, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from 'recharts'
import { Plus, Trash2, Target, Save, RefreshCw } from 'lucide-react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useAppStore } from '../../store/appStore'
import {
  getQuotaDefinitions,
  bulkReplaceQuotas,
  getQuotaReport,
  type QuotaDefinition,
  type QuotaAchievement,
} from '../../api/dashboard'

// ── types ───────────────────────────────────────────────────────────────────

interface LocalCell {
  id: number
  column: string
  value: string
  target_n: number
  target_pct: number
  interlock_group: string
}

const TOOLTIP_STYLE = {
  contentStyle: { background: '#FFFFFF', border: '1px solid #E2E6ED', borderRadius: 6 },
  labelStyle: { color: '#1B2A4A' },
}

function statusStyle(s: string) {
  if (s === 'OVERFILLED' || s === 'over') return 'text-critical'
  if (s === 'ON TRACK'   || s === 'met')  return 'text-accent'
  if (s === 'AT RISK')                    return 'text-warning'
  return 'text-muted'
}

function statusLabel(s: string) {
  if (s === 'over') return 'OVERFILLED'
  if (s === 'met')  return 'ON TRACK'
  return s.toUpperCase()
}

function statusIcon(s: string) {
  if (s === 'OVERFILLED' || s === 'over') return '🔴'
  if (s === 'ON TRACK'   || s === 'met')  return '✅'
  if (s === 'AT RISK')                    return '🟡'
  return '❌'
}

function barColor(s: string) {
  if (s === 'OVERFILLED' || s === 'over') return '#1B2A4A'
  if (s === 'ON TRACK'   || s === 'met')  return '#00B5A3'
  if (s === 'AT RISK')                    return '#00B5A3'
  return '#666'
}

let _id = 0
const newId = () => ++_id
const STORAGE_KEY = 'ds_quota_cells'

// ── component ───────────────────────────────────────────────────────────────

export function Quotas() {
  const { fileId, columnNames, rowCount, authToken, dashboardProjectId } = useAppStore((s) => ({
    fileId: s.fileId,
    columnNames: s.columnNames,
    rowCount: s.rowCount,
    authToken: s.authToken,
    dashboardProjectId: s.dashboardProjectId,
  }))

  const qc = useQueryClient()
  const hasBackend = !!(authToken && dashboardProjectId)

  // ── backend: load quota definitions ──
  const { data: backendDefs, isLoading: defsLoading } = useQuery<QuotaDefinition[]>({
    queryKey: ['quota-definitions', dashboardProjectId],
    enabled: hasBackend,
    staleTime: 30_000,
    queryFn: () => getQuotaDefinitions(dashboardProjectId!, authToken!),
  })

  // ── backend: quota achievement report ──
  const { data: achievement, isLoading: achLoading } = useQuery<QuotaAchievement[]>({
    queryKey: ['quota-report', dashboardProjectId],
    enabled: hasBackend,
    staleTime: 60_000,
    queryFn: () => getQuotaReport(dashboardProjectId!, authToken!),
  })

  // ── local cells (used when no backend) ──
  const [localCells, setLocalCells] = useState<LocalCell[]>(() => {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') } catch { return [] }
  })

  useEffect(() => {
    if (!hasBackend) localStorage.setItem(STORAGE_KEY, JSON.stringify(localCells))
  }, [localCells, hasBackend])

  // Merge backend defs into local representation when switching to backend mode
  useEffect(() => {
    if (hasBackend && backendDefs) {
      setLocalCells(backendDefs.map((d) => ({
        id: d.id,
        column: d.column_name,
        value: d.value,
        target_n: d.target_n ?? 0,
        target_pct: d.target_pct ?? 0,
        interlock_group: d.interlock_group ?? '',
      })))
    }
  }, [hasBackend, backendDefs])

  // ── add-cell form state ──
  const [qCol, setQCol] = useState('')
  const [qVal, setQVal] = useState('')
  const [qN, setQN] = useState(0)
  const [qPct, setQPct] = useState(0)
  const [qGroup, setQGroup] = useState('')

  // ── value counts from backend endpoint ──
  const { data: colValues } = useQuery<{ value: string; count: number }[]>({
    queryKey: ['col-values', fileId, qCol],
    enabled: !!fileId && !!qCol,
    staleTime: 120_000,
    queryFn: async () => {
      const res = await fetch(`/api/qc/eda/values/${fileId}/${encodeURIComponent(qCol)}`)
      if (!res.ok) return []
      const json = await res.json()
      return json.values as { value: string; count: number }[]
    },
  })

  // ── save mutation ──
  const saveMut = useMutation({
    mutationFn: () =>
      bulkReplaceQuotas(
        dashboardProjectId!,
        localCells.map((c) => ({
          column_name: c.column,
          value: c.value,
          target_n: c.target_n || null,
          target_pct: c.target_pct || null,
          interlock_group: c.interlock_group || null,
        })),
        authToken!,
      ),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['quota-definitions', dashboardProjectId] })
      qc.invalidateQueries({ queryKey: ['quota-report', dashboardProjectId] })
    },
  })

  const totalRowsForCalc = rowCount || 1

  // ── compute local rows (when no backend achievement) ──
  const computedRows = useMemo(() => {
    if (hasBackend && achievement) {
      return achievement.map((a) => ({
        id: a.id,
        column: a.column_name,
        value: a.value,
        target_n: a.target_n ?? 0,
        target_pct: a.target_pct ?? 0,
        interlock_group: a.interlock_group ?? '',
        achieved_n: a.achieved_n,
        achieved_pct: a.achieved_pct,
        fill_rate: (a.target_n ?? 0) > 0 ? a.achieved_n / (a.target_n ?? 1) : (a.target_pct ?? 0) > 0 ? a.achieved_pct / (a.target_pct ?? 1) : 0,
        remaining: Math.max(0, (a.target_n ?? 0) - a.achieved_n),
        status: a.status === 'met' ? 'ON TRACK' : a.status === 'over' ? 'OVERFILLED' : 'BEHIND',
      }))
    }
    return localCells.map((cell) => {
      const achieved_n = 0
      const achieved_pct = Math.round((achieved_n / totalRowsForCalc) * 1000) / 10
      const fill_rate = cell.target_n > 0 ? achieved_n / cell.target_n : cell.target_pct > 0 ? achieved_pct / cell.target_pct : 0
      const remaining = Math.max(0, cell.target_n - achieved_n)
      let status = 'BEHIND'
      if (fill_rate > 1.05) status = 'OVERFILLED'
      else if (fill_rate >= 0.90) status = 'ON TRACK'
      else if (fill_rate >= 0.60) status = 'AT RISK'
      return { ...cell, achieved_n, achieved_pct, fill_rate, remaining, status }
    })
  }, [hasBackend, achievement, localCells, totalRowsForCalc])

  const onTrack    = computedRows.filter((r) => r.status === 'ON TRACK').length
  const overfilled = computedRows.filter((r) => r.status === 'OVERFILLED').length
  const atRisk     = computedRows.filter((r) => r.status === 'AT RISK' || r.status === 'BEHIND').length

  const addCell = () => {
    if (!qCol || !qVal.trim()) return
    const target_n   = qN > 0 ? qN : Math.round((qPct / 100) * totalRowsForCalc)
    const target_pct = qPct > 0 ? qPct : Math.round((qN / totalRowsForCalc) * 1000) / 10
    if (!target_n && !target_pct) return
    setLocalCells((cs) => [...cs, { id: newId(), column: qCol, value: qVal.trim(), target_n, target_pct, interlock_group: qGroup.trim() }])
    setQVal(''); setQN(0); setQPct(0); setQGroup('')
  }

  const removeCell = (id: number) => setLocalCells((cs) => cs.filter((c) => c.id !== id))

  const clearAll = () => {
    setLocalCells([])
    if (!hasBackend) localStorage.removeItem(STORAGE_KEY)
  }

  const chartData = computedRows.map((r) => ({
    name: `${r.column}=${r.value}`,
    Target: r.target_n,
    Achieved: r.achieved_n,
    status: r.status,
  }))

  if (!fileId && !hasBackend) {
    return (
      <div className="flex flex-col items-center justify-center h-64 gap-3 text-muted">
        <Target size={32} />
        <p className="text-sm">Upload a file or open a project to manage quota monitoring.</p>
      </div>
    )
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-start justify-between">
        <div>
          <h2 className="font-display font-extrabold text-base text-tx">Quota Monitoring</h2>
          <p className="text-xs text-muted mt-0.5">
            Define target quotas and track achieved sample counts in real time. Over-filled and at-risk cells are flagged automatically.
          </p>
        </div>
        {hasBackend && (
          <div className="flex items-center gap-2">
            <button
              onClick={() => {
                qc.invalidateQueries({ queryKey: ['quota-report', dashboardProjectId] })
                qc.invalidateQueries({ queryKey: ['quota-definitions', dashboardProjectId] })
              }}
              className="btn-ghost flex items-center gap-1.5 text-xs"
              title="Refresh from server"
            >
              <RefreshCw size={12} />
            </button>
            <button
              onClick={() => saveMut.mutate()}
              disabled={saveMut.isPending}
              className="btn-primary flex items-center gap-1.5 text-xs"
            >
              <Save size={12} /> {saveMut.isPending ? 'Saving…' : 'Save to project'}
            </button>
          </div>
        )}
      </div>

      {/* Add quota form */}
      <div className="card p-4 space-y-3">
        <h3 className="text-sm font-medium text-tx">Add Quota Cell</h3>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 items-end">
          <div className="space-y-1">
            <p className="text-xs text-muted">Column</p>
            <select className="w-full" value={qCol} onChange={(e) => { setQCol(e.target.value); setQVal('') }}>
              <option value="">— select —</option>
              {columnNames.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <div className="space-y-1">
            <p className="text-xs text-muted">Value</p>
            {colValues && colValues.length > 0 ? (
              <select className="w-full" value={qVal} onChange={(e) => setQVal(e.target.value)}>
                <option value="">— select value —</option>
                {colValues.map(({ value, count }) => (
                  <option key={value} value={value}>{value} ({count.toLocaleString()})</option>
                ))}
              </select>
            ) : (
              <input
                type="text"
                className="w-full"
                placeholder={qCol ? 'Type value…' : 'Select column first'}
                value={qVal}
                disabled={!qCol}
                onChange={(e) => setQVal(e.target.value)}
              />
            )}
          </div>
          <div className="space-y-1">
            <p className="text-xs text-muted">Interlock group</p>
            <input
              type="text"
              className="w-full"
              placeholder="e.g. gender×region"
              value={qGroup}
              onChange={(e) => setQGroup(e.target.value)}
              title="Optional: cells sharing the same group label are tracked as an interlocked cross-quota"
            />
          </div>
          <div className="space-y-1">
            <p className="text-xs text-muted">Target n</p>
            <input type="number" className="w-full" min={0} value={qN || ''} onChange={(e) => setQN(+e.target.value)} placeholder="0" />
          </div>
          <div className="space-y-1">
            <p className="text-xs text-muted">Target %</p>
            <input type="number" className="w-full" min={0} max={100} step={0.1} value={qPct || ''} onChange={(e) => setQPct(+e.target.value)} placeholder="0.0" />
          </div>
        </div>
        <p className="text-[10px] text-muted">Enter either Target n or Target % — the other will be calculated. Interlock group links cross-tabulated cells.</p>
        <button onClick={addCell} disabled={!qCol || !qVal.trim() || (!qN && !qPct)} className="btn-primary flex items-center gap-1.5">
          <Plus size={13} /> Add quota cell
        </button>
      </div>

      {localCells.length === 0 && !defsLoading && !achLoading && (
        <div className="flex flex-col items-center justify-center h-32 gap-2 text-muted">
          <p className="text-sm">No quota cells defined yet. Add your first above.</p>
        </div>
      )}

      {(defsLoading || achLoading) && (
        <p className="text-xs text-muted animate-pulse">Loading quota data…</p>
      )}

      {computedRows.length > 0 && (
        <>
          {/* Metrics */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              { label: 'Quota cells',          value: localCells.length },
              { label: '✅ On track',           value: onTrack,    color: 'text-accent' },
              { label: '🔴 Overfilled',         value: overfilled, color: 'text-critical' },
              { label: '⚠️ At risk / behind',   value: atRisk,     color: 'text-warning' },
            ].map(({ label, value, color }) => (
              <div key={label} className="card2 px-4 py-3 space-y-1">
                <p className="label">{label}</p>
                <p className={`text-2xl font-display font-extrabold ${color ?? 'text-tx'}`}>{value}</p>
              </div>
            ))}
          </div>

          {/* Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-line">
                  {['Column', 'Value', 'Interlock', 'Target n', 'Target %', 'Achieved n', 'Achieved %', 'Fill rate', 'Remaining', 'Status', ''].map((h) => (
                    <th key={h} className="text-left py-2 px-3 text-muted font-normal whitespace-nowrap">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {computedRows.map((row) => (
                  <tr key={row.id} className="border-b border-line/50 hover:bg-surface2 transition-colors">
                    <td className="py-2 px-3 font-mono text-tx">{row.column}</td>
                    <td className="py-2 px-3 text-tx">{row.value}</td>
                    <td className="py-2 px-3 text-muted font-mono text-[10px]">{row.interlock_group || '—'}</td>
                    <td className="py-2 px-3 text-tx">{row.target_n.toLocaleString()}</td>
                    <td className="py-2 px-3 text-muted">{row.target_pct.toFixed(1)}%</td>
                    <td className="py-2 px-3 text-tx font-medium">{row.achieved_n.toLocaleString()}</td>
                    <td className="py-2 px-3 text-muted">{row.achieved_pct.toFixed(1)}%</td>
                    <td className="py-2 px-3">
                      <div className="flex items-center gap-1.5">
                        <div className="flex-1 bg-line rounded-full h-1.5 w-16">
                          <div
                            className="h-full rounded-full transition-all"
                            style={{ width: `${Math.min(row.fill_rate * 100, 100)}%`, background: barColor(row.status) }}
                          />
                        </div>
                        <span className={statusStyle(row.status)}>{(row.fill_rate * 100).toFixed(1)}%</span>
                      </div>
                    </td>
                    <td className="py-2 px-3 text-muted">{row.remaining.toLocaleString()}</td>
                    <td className={`py-2 px-3 font-medium text-xs ${statusStyle(row.status)}`}>
                      {statusIcon(row.status)} {statusLabel(row.status)}
                    </td>
                    <td className="py-2 px-3">
                      <button onClick={() => removeCell(row.id)} className="text-muted hover:text-critical transition-colors">
                        <Trash2 size={12} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Bar chart */}
          {chartData.length > 0 && (
            <div className="card p-4">
              <h3 className="text-sm font-medium text-tx mb-3">Achieved vs. Target by Quota Cell</h3>
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 60 }} barGap={4}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E6ED" />
                  <XAxis dataKey="name" tick={{ fill: '#6B7280', fontSize: 10 }} angle={-35} textAnchor="end" interval={0} />
                  <YAxis tick={{ fill: '#6B7280', fontSize: 10 }} />
                  <Tooltip {...TOOLTIP_STYLE} />
                  <Legend wrapperStyle={{ color: '#6B7280', fontSize: 11, paddingTop: 8 }} />
                  <Bar dataKey="Target" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.2)" strokeWidth={1} radius={[3, 3, 0, 0] as [number, number, number, number]} />
                  <Bar dataKey="Achieved" radius={[3, 3, 0, 0] as [number, number, number, number]}>
                    {chartData.map((entry, i) => (
                      <Cell key={i} fill={barColor(entry.status)} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          <button onClick={clearAll} className="btn-ghost text-xs text-critical hover:text-critical border-critical/30">
            Clear all quotas
          </button>
        </>
      )}
    </div>
  )
}
