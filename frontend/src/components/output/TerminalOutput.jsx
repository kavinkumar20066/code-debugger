import { Terminal, AlertCircle, Clock } from 'lucide-react'
import useEditorStore from '@/store/editorStore'
import { clsx } from 'clsx'

export default function TerminalOutput() {
  const { executionResult, isRunning } = useEditorStore()

  if (isRunning) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-4 text-ide-400">
        <div className="w-8 h-8 rounded-full border-2 border-ide-500 border-t-accent-500 animate-spin" />
        <p className="text-sm animate-pulse">Running in secure sandbox...</p>
      </div>
    )
  }

  if (!executionResult) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-3 text-ide-500">
        <Terminal className="w-10 h-10 opacity-50" />
        <p className="text-sm">Click "Run Code" to see output here</p>
      </div>
    )
  }

  const { stdout, stderr, exit_code, execution_time_ms } = executionResult
  const isError = exit_code !== 0 || stderr.length > 0

  return (
    <div className="flex flex-col h-full bg-ide-900 font-mono text-sm relative">
      
      {/* Terminal Header */}
      <div className="flex items-center justify-between px-3 py-1.5 bg-ide-800/80 border-b border-ide-500/20 text-xs">
        <div className="flex items-center gap-3">
          <span className={clsx(
            "font-semibold uppercase tracking-wider",
            isError ? "text-error-400" : "text-success-400"
          )}>
            Process Exited (Code {exit_code})
          </span>
        </div>
        <div className="flex items-center gap-1 text-ide-400">
          <Clock className="w-3.5 h-3.5" />
          <span>{execution_time_ms.toFixed(1)}ms</span>
        </div>
      </div>

      {/* Terminal Body */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        
        {/* STDOUT */}
        {stdout && (
          <div className="whitespace-pre-wrap text-ide-200">
            {stdout}
          </div>
        )}

        {/* STDERR */}
        {stderr && (
          <div className="flex items-start gap-2 text-error-400 bg-error-500/5 p-3 rounded border border-error-500/10">
            <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
            <div className="whitespace-pre-wrap leading-relaxed">
              {stderr}
            </div>
          </div>
        )}

        {/* Empty State */}
        {!stdout && !stderr && (
          <div className="text-ide-500 italic">
            (No output generated)
          </div>
        )}
      </div>

    </div>
  )
}
