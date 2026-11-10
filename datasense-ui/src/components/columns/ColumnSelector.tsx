import React, { useState } from 'react'
import { X, Search } from 'lucide-react'
import { useAppStore } from '../../store/appStore'

interface Props {
  selected: string[]
  onChange: (cols: string[]) => void
  multi?: boolean
  label?: string
  placeholder?: string
  columns?: string[]
}

export function ColumnSelector({ selected, onChange, multi = true, label, placeholder, columns: colsProp }: Props) {
  const storeColumns = useAppStore((s) => s.columnNames)
  const columns = colsProp ?? storeColumns
  const [search, setSearch] = useState('')

  const filtered = search.trim()
    ? columns.filter((c) => c.toLowerCase().includes(search.toLowerCase()))
    : columns

  const toggle = (col: string) => {
    if (multi) {
      onChange(selected.includes(col) ? selected.filter((c) => c !== col) : [...selected, col])
    } else {
      onChange(selected[0] === col ? [] : [col])
    }
  }

  const remove = (col: string) => onChange(selected.filter((c) => c !== col))

  if (columns.length === 0) {
    return (
      <div className="text-xs text-muted italic py-2">
        {placeholder ?? 'Upload a file first to see columns.'}
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {label && <p className="label">{label}</p>}

      {/* Selected pills */}
      {selected.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {selected.map((col) => (
            <span
              key={col}
              className="inline-flex items-center gap-1 bg-accent/20 text-accent text-xs px-2 py-0.5 rounded-full"
            >
              {col}
              <button onClick={() => remove(col)} className="hover:text-white transition-colors">
                <X size={10} />
              </button>
            </span>
          ))}
        </div>
      )}

      {/* Search input — only shown when there are enough columns to warrant it */}
      {columns.length > 8 && (
        <div className="relative">
          <Search size={11} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-muted pointer-events-none" />
          <input
            type="text"
            className="w-full pl-7 pr-2 py-1 text-xs"
            placeholder="Filter columns…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      )}

      {/* Column chips */}
      <div className="flex flex-wrap gap-1.5 max-h-40 overflow-y-auto pr-1">
        {filtered.length === 0 && (
          <p className="text-xs text-muted italic">No columns match "{search}"</p>
        )}
        {filtered.map((col) => {
          const active = selected.includes(col)
          return (
            <button
              key={col}
              onClick={() => toggle(col)}
              className={`
                text-xs px-2.5 py-1 rounded-full border transition-all
                ${active
                  ? 'border-accent bg-accent/10 text-accent'
                  : 'border-line text-muted hover:border-muted hover:text-tx'
                }
              `}
            >
              {col}
            </button>
          )
        })}
      </div>
    </div>
  )
}
