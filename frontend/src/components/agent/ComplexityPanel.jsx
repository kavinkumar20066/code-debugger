// =============================================================================
// frontend/src/components/agent/ComplexityPanel.jsx
// =============================================================================
// Visual Big-O complexity readout panel.
// =============================================================================

import { motion } from 'framer-motion'
import { clsx } from 'clsx'
import { Clock, HardDrive, GitBranch, RefreshCw, Info } from 'lucide-react'

// ─── Big-O class configuration ────────────────────────────────────────────────
const BIG_O_CONFIG = {
  'O(1)':       { label: 'Constant',    color: '#22c55e', bg: '#052e16', severity: 0, emoji: '🟢', grade: 'Excellent' },
  'O(log N)':   { label: 'Logarithmic', color: '#3b82f6', bg: '#001233', severity: 1, emoji: '🔵', grade: 'Great'     },
  'O(N)':       { label: 'Linear',      color: '#60a5fa', bg: '#001233', severity: 2, emoji: '🔵', grade: 'Good'      },
  'O(N log N)': { label: 'Linearithmic',color: '#f59e0b', bg: '#1c1003', severity: 3, emoji: '🟡', grade: 'Fair'      },
  'O(N²)':      { label: 'Quadratic',   color: '#ef4444', bg: '#1f0a0a', severity: 4, emoji: '🔴', grade: 'Poor'      },
  'O(N³)':      { label: 'Cubic',       color: '#dc2626', bg: '#1f0a0a', severity: 5, emoji: '🔴', grade: 'Bad'       },
  'O(2^N)':     { label: 'Exponential', color: '#7c2d12', bg: '#1f0505', severity: 6, emoji: '💀', grade: 'Critical'  },
  'O(?)'  :     { label: 'Unknown',     color: '#6b7280', bg: '#111827', severity: -1, emoji: '❓', grade: 'Unknown'  },
}

function getConfig(complexity) {
  return BIG_O_CONFIG[complexity]
    || Object.entries(BIG_O_CONFIG).find(([k]) => complexity?.includes(k.slice(2, -1)))?.[1]
    || BIG_O_CONFIG['O(?)']
}

// ─── Severity Progress Bar ────────────────────────────────────────────────────
function SeverityBar({ severity, color }) {
  const maxSeverity = 6
  const pct = severity < 0 ? 0 : Math.min((severity / maxSeverity) * 100, 100)

  return (
    <div className="w-full bg-ide-700/50 rounded-full h-1.5 overflow-hidden">
      <motion.div
        initial={{ width: 0 }}
        animate={{ width: `${pct}%` }}
        transition={{ duration: 0.8, ease: 'easeOut', delay: 0.2 }}
        className="h-full rounded-full"
        style={{ backgroundColor: color }}
      />
    </div>
  )
}

// ─── Big Complexity Card ──────────────────────────────────────────────────────
function ComplexityCard({ label, complexity, icon: Icon, delay = 0 }) {
  const config = getConfig(complexity)

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9, y: 10 }}
      animate={{ opacity: 1, scale: 1,   y: 0  }}
      transition={{ duration: 0.4, delay, ease: 'easeOut' }}
      className="flex-1 rounded-xl p-4 border flex flex-col items-center gap-3"
      style={{ backgroundColor: config.bg, borderColor: `${config.color}30` }}
    >
      <div className="flex items-center gap-1.5">
        <Icon className="w-3.5 h-3.5" style={{ color: config.color }} />
        <span className="text-xs text-ide-400 font-medium uppercase tracking-wider">
          {label}
        </span>
      </div>

      <div
        className="text-2xl font-mono font-black tracking-tight"
        style={{ color: config.color }}
      >
        {complexity}
      </div>

      <div className="text-center">
        <span className="text-xs font-medium" style={{ color: config.color }}>
          {config.emoji} {config.label}
        </span>
      </div>

      <span
        className="px-2.5 py-0.5 rounded-full text-xxs font-bold uppercase tracking-widest"
        style={{
          backgroundColor: `${config.color}20`,
          color: config.color,
          border: `1px solid ${config.color}30`,
        }}
      >
        {config.grade}
      </span>

      <div className="w-full">
        <SeverityBar severity={config.severity} color={config.color} />
        <div className="flex justify-between text-xxs text-ide-500 mt-1">
          <span>Fast</span>
          <span>Slow</span>
        </div>
      </div>
    </motion.div>
  )
}

// ─── Big-O Comparison Reference ──────────────────────────────────────────────
const BIG_O_REFERENCE = [
  { notation: 'O(1)',     ops: '1',         color: '#22c55e' },
  { notation: 'O(log N)', ops: '~20',       color: '#3b82f6' },
  { notation: 'O(N)',     ops: '1,000',     color: '#60a5fa' },
  { notation: 'O(N²)',   ops: '1,000,000', color: '#ef4444' },
  { notation: 'O(2^N)',  ops: '2^1000 ≈ ∞',color: '#7c2d12' },
]

function BigOReferenceTable() {
  return (
    <div className="mt-4 rounded-xl border border-ide-500/20 overflow-hidden">
      <div className="flex items-center gap-2 px-3 py-2 bg-ide-700/40 border-b border-ide-500/20">
        <Info className="w-3.5 h-3.5 text-ide-400" />
        <span className="text-xs font-medium text-ide-300">
          Operations for N = 1,000 inputs
        </span>
      </div>
      <div className="divide-y divide-ide-500/10">
        {BIG_O_REFERENCE.map((row) => (
          <div key={row.notation} className="flex items-center justify-between px-3 py-1.5">
            <span className="font-mono text-xs font-bold" style={{ color: row.color }}>
              {row.notation}
            </span>
            <span className="text-xs text-ide-400 font-mono">{row.ops}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

// =============================================================================
// MAIN COMPLEXITY PANEL
// =============================================================================
export default function ComplexityPanel({ complexity }) {
  if (!complexity) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-3 text-ide-400">
        <Clock className="w-8 h-8 text-ide-500" />
        <p className="text-sm text-center">
          Run code analysis to see<br />complexity estimates
        </p>
      </div>
    )
  }

  const {
    time_complexity,
    space_complexity,
    explanation,
    max_loop_depth,
    has_recursion,
  } = complexity

  return (
    <div className="flex flex-col gap-4 px-4 py-3 overflow-y-auto no-scrollbar h-full bg-ide-900">

      <div className="flex items-center gap-2">
        <div className="w-6 h-6 rounded-md bg-accent-600/20 flex items-center justify-center">
          <Clock className="w-3.5 h-3.5 text-accent-400" />
        </div>
        <span className="text-sm font-semibold text-ide-100">
          Complexity Analysis
        </span>
        <span className="text-xxs text-ide-500 ml-auto">via Tree-sitter AST</span>
      </div>

      <div className="flex gap-3">
        <ComplexityCard
          label="Time"
          complexity={time_complexity}
          icon={Clock}
          delay={0}
        />
        <ComplexityCard
          label="Space"
          complexity={space_complexity}
          icon={HardDrive}
          delay={0.1}
        />
      </div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
        className="grid grid-cols-2 gap-2"
      >
        <div className={clsx(
          'rounded-lg p-3 border flex items-center gap-2',
          max_loop_depth >= 2
            ? 'bg-error-500/10 border-error-500/20'
            : max_loop_depth === 1
              ? 'bg-accent-500/10 border-accent-500/20'
              : 'bg-ide-700/40 border-ide-500/20',
        )}>
          <RefreshCw className={clsx(
            'w-4 h-4 flex-shrink-0',
            max_loop_depth >= 2 ? 'text-error-400'
              : max_loop_depth === 1 ? 'text-accent-400'
              : 'text-ide-500',
          )} />
          <div>
            <p className="text-xxs text-ide-400 uppercase tracking-wide">Loop Depth</p>
            <p className="text-sm font-bold text-ide-100">{max_loop_depth}</p>
          </div>
        </div>

        <div className={clsx(
          'rounded-lg p-3 border flex items-center gap-2',
          has_recursion
            ? 'bg-warning-500/10 border-warning-500/20'
            : 'bg-ide-700/40 border-ide-500/20',
        )}>
          <GitBranch className={clsx(
            'w-4 h-4 flex-shrink-0',
            has_recursion ? 'text-warning-400' : 'text-ide-500',
          )} />
          <div>
            <p className="text-xxs text-ide-400 uppercase tracking-wide">Recursion</p>
            <p className={clsx(
              'text-sm font-bold',
              has_recursion ? 'text-warning-400' : 'text-ide-400',
            )}>
              {has_recursion ? 'Detected' : 'None'}
            </p>
          </div>
        </div>
      </motion.div>

      {explanation && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
          className="rounded-xl border border-ide-500/20 bg-ide-700/30 p-3"
        >
          <p className="text-xxs uppercase tracking-wider text-ide-500 mb-2 font-semibold">
            Analysis Explanation
          </p>
          <p className="text-xs text-ide-300 leading-relaxed whitespace-pre-wrap">
            {explanation}
          </p>
        </motion.div>
      )}

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
      >
        <BigOReferenceTable />
      </motion.div>
    </div>
  )
}
