import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Loader2, AlertTriangle, CheckCircle2 } from 'lucide-react'
import { useAppStore } from '../../store/appStore'
import { getDashboardSummary, getExecutiveSummary, type ProjectSummary, type ExecutiveSummary } from '../../api/dashboard'
import { DataTab } from './tabs/DataTab'
import { QualityReportTab } from './tabs/QualityReportTab'
import { BackcheckTab } from './tabs/BackcheckTab'
import { ListenInTab } from './tabs/ListenInTab'
import { PerformanceTab } from './tabs/PerformanceTab'
import { TimingTab } from './tabs/TimingTab'
import { CancelledTab } from './tabs/CancelledTab'
import { AdminTab } from './tabs/AdminTab'
import { CombinedReportTab } from './tabs/CombinedReportTab'

type SubTab = 'data' | 'quality' | 'backcheck' | 'listenin' | 'performance' | 'timing' | 'cancelled' | 'combined' | 'admin' | 'summary'

export const ADMIN_ROLES = new Set(['admin'])

interface Props { id: number }

export function ProjectDetail({ id }: Props) {
  const { authUser, authToken } = useAppStore()
  const token = authToken ?? ''
  const [subTab, setSubTab] = useState<SubTab>('quality')

  const { data: summary = [], isLoading } = useQuery({
    queryKey: ['dash-summary'],
    queryFn: () => getDashboardSummary(token),
    enabled: !!token,
  })

  const project: ProjectSummary | undefined = summary.find((p: ProjectSummary) => p.id === id)

  const isAdmin = authUser && ADMIN_ROLES.has(authUser.role)

  const { data: execSummary, isLoading: execLoading } = useQuery<ExecutiveSummary>({
    queryKey: ['exec-summary', id],
    queryFn: () => getExecutiveSummary(id, token),
    enabled: !!token && subTab === 'summary',
    staleTime: 60_000,
  })

  const tabs: { key: SubTab; label: string }[] = [
    { key: 'summary',      label: 'Executive Summary' },
    { key: 'data',         label: 'Data' },
    { key: 'quality',      label: 'Quality Report' },
    { key: 'backcheck',    label: 'Back-check' },
    { key: 'listenin',     label: 'Listen-in' },
    { key: 'performance',  label: 'Performance' },
    { key: 'timing',       label: 'Timing' },
    { key: 'cancelled',    label: 'Cancelled' },
    { key: 'combined',     label: 'Combined Report' },
    ...(isAdmin ? [{ key: 'admin' as SubTab, label: 'Admin' }] : []),
  ]

  if (isLoading) {
    return (
      <div className="flex items-center gap-2 text-muted text-sm p-6">
        <Loader2 size={14} className="animate-spin" /> Loading project…
      </div>
    )
  }

  if (!project) {
    return <div className="p-6 text-muted text-sm">Project not found.</div>
  }

  const bcRateColor = project.backcheck_rate >= project.backcheck_target * 100
    ? 'text-accent'
    : project.backcheck_rate >= project.backcheck_target * 80
    ? 'text-warning'
    : 'text-critical'

  const liRateColor = project.listenin_rate >= project.listenin_target * 100
    ? 'text-accent'
    : project.listenin_rate >= project.listenin_target * 80
    ? 'text-warning'
    : 'text-critical'

  return (
    <div className="space-y-4">
      {/* Project header */}
      <div className="card p-5">
        <div className="flex items-start justify-between flex-wrap gap-3">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className={`w-2 h-2 rounded-full ${
                project.status === 'active' ? 'bg-accent' : project.status === 'closed' ? 'bg-muted' : 'bg-warning'
              }`} />
              <h2 className="text-lg font-display font-bold text-tx">{project.name}</h2>
              {project.job_number && (
                <span className="text-xs text-muted border border-line rounded px-1.5 py-0.5">{project.job_number}</span>
              )}
            </div>
            {project.client && <p className="text-sm text-muted">{project.client}</p>}
            {(project.start_date || project.end_date) && (
              <p className="text-xs text-muted mt-1">
                {project.start_date ?? '?'} → {project.end_date ?? 'ongoing'}
              </p>
            )}
          </div>

          {/* KPI pills */}
          <div className="flex flex-wrap gap-3">
            <div className="card2 p-3 text-center min-w-[80px]">
              <p className="label mb-0.5">Approved</p>
              <p className="text-lg font-bold font-display text-accent">{project.approved}</p>
              <p className="text-[10px] text-muted">of {project.sample_target}</p>
            </div>
            <div className="card2 p-3 text-center min-w-[80px]">
              <p className="label mb-0.5">Completion</p>
              <p className="text-lg font-bold font-display text-accent">{project.completion_pct}%</p>
            </div>
            <div className="card2 p-3 text-center min-w-[80px]">
              <p className="label mb-0.5">BC Rate</p>
              <p className={`text-lg font-bold font-display ${bcRateColor}`}>{project.backcheck_rate}%</p>
              <p className="text-[10px] text-muted">tgt {Math.round(project.backcheck_target * 100)}%</p>
            </div>
            <div className="card2 p-3 text-center min-w-[80px]">
              <p className="label mb-0.5">Listen-in</p>
              <p className={`text-lg font-bold font-display ${liRateColor}`}>{project.listenin_rate}%</p>
              <p className="text-[10px] text-muted">tgt {Math.round(project.listenin_target * 100)}%</p>
            </div>
            <div className="card2 p-3 text-center min-w-[80px]">
              <p className="label mb-0.5">Flagged</p>
              <p className={`text-lg font-bold font-display ${project.flagged > 0 ? 'text-critical' : 'text-muted'}`}>
                {project.flagged}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Sub-tabs */}
      <div className="flex gap-1 border-b border-line pb-0">
        {tabs.map(t => (
          <button
            key={t.key}
            onClick={() => setSubTab(t.key)}
            className={`px-4 py-2 text-sm border-b-2 transition-colors -mb-px ${
              subTab === t.key
                ? 'border-accent text-accent'
                : 'border-transparent text-muted hover:text-tx'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {subTab === 'summary' && (
        execLoading ? (
          <div className="flex items-center gap-2 text-muted text-sm p-4">
            <Loader2 size={14} className="animate-spin" /> Building executive summary…
          </div>
        ) : execSummary ? (
          <ExecutiveSummaryPanel summary={execSummary} />
        ) : (
          <p className="text-sm text-muted p-4">No data available yet. Upload quality records to generate a summary.</p>
        )
      )}
      {subTab === 'data'         && <DataTab projectId={id} onViewResults={() => setSubTab('quality')} />}
      {subTab === 'quality'      && <QualityReportTab projectId={id} />}
      {subTab === 'backcheck'    && <BackcheckTab projectId={id} target={project.backcheck_target} />}
      {subTab === 'listenin'     && <ListenInTab projectId={id} target={project.listenin_target} />}
      {subTab === 'performance'  && <PerformanceTab projectId={id} />}
      {subTab === 'timing'       && <TimingTab projectId={id} loiMin={project.loi_min_minutes ?? undefined} />}
      {subTab === 'cancelled'    && <CancelledTab projectId={id} />}
      {subTab === 'combined'     && <CombinedReportTab projectId={id} />}
      {subTab === 'admin'        && isAdmin && <AdminTab projectId={id} />}
    </div>
  )
}

function ExecutiveSummaryPanel({ summary: s }: { summary: ExecutiveSummary }) {
  const kpis = [
    { label: 'Total submitted', value: s.total_submitted },
    { label: 'Approved',        value: s.approved,        color: 'text-accent' },
    { label: 'Cancelled',       value: s.cancelled,       color: s.cancelled > 0 ? 'text-warning' : undefined },
    { label: 'Completion',      value: `${s.completion_pct.toFixed(1)}%`, color: s.completion_pct >= 80 ? 'text-accent' : 'text-warning' },
    { label: 'Duration flags',  value: s.duration_flags,  color: s.duration_flags > 0 ? 'text-critical' : 'text-muted' },
    { label: 'Straight-lining', value: s.straight_lining_flags, color: s.straight_lining_flags > 0 ? 'text-critical' : 'text-muted' },
    { label: 'GPS flags',       value: s.gps_flags,       color: s.gps_flags > 0 ? 'text-warning' : 'text-muted' },
    { label: 'BC conducted',    value: s.backcheck_total },
    { label: 'BC errors',       value: s.backcheck_errors, color: s.backcheck_errors > 0 ? 'text-critical' : 'text-muted' },
    { label: 'Listen-in pass',  value: s.listenin_pass,   color: 'text-accent' },
    { label: 'Listen-in fail',  value: s.listenin_fail,   color: s.listenin_fail > 0 ? 'text-critical' : 'text-muted' },
  ]

  return (
    <div className="space-y-5 animate-fade-in">
      {/* KPI grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
        {kpis.map(({ label, value, color }) => (
          <div key={label} className="card2 px-4 py-3 space-y-1">
            <p className="label">{label}</p>
            <p className={`text-2xl font-display font-extrabold ${color ?? 'text-tx'}`}>{value}</p>
          </div>
        ))}
      </div>

      {/* Key findings */}
      {s.key_findings.length > 0 && (
        <div className="card p-4 space-y-2">
          <h3 className="text-sm font-semibold text-tx">Key Findings</h3>
          <ul className="space-y-1.5">
            {s.key_findings.map((f, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-tx">
                <AlertTriangle size={13} className="text-warning mt-0.5 shrink-0" />
                {f}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* High-risk interviewers */}
      {s.high_risk_interviewers.length > 0 && (
        <div className="card p-4 space-y-3">
          <h3 className="text-sm font-semibold text-tx">High-Risk Interviewers</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-line">
                  {['Code', 'Name', 'Flag rate', 'BC errors'].map((h) => (
                    <th key={h} className="text-left py-2 px-3 text-muted font-normal">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {s.high_risk_interviewers.map((itv) => (
                  <tr key={itv.code} className="border-b border-line/50 hover:bg-surface2 transition-colors">
                    <td className="py-2 px-3 font-mono text-tx">{itv.code}</td>
                    <td className="py-2 px-3 text-muted">{itv.name ?? '—'}</td>
                    <td className="py-2 px-3 text-critical font-medium">{(itv.flag_rate * 100).toFixed(1)}%</td>
                    <td className="py-2 px-3 text-critical font-medium">{itv.bc_errors}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {s.key_findings.length === 0 && s.high_risk_interviewers.length === 0 && (
        <div className="flex items-center gap-2 text-sm text-accent p-4 card">
          <CheckCircle2 size={16} />
          No critical issues detected based on current data.
        </div>
      )}
    </div>
  )
}
