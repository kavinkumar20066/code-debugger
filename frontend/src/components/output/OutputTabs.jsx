import { Terminal, Sparkles, Clock, Loader2 } from 'lucide-react'
import useEditorStore from '@/store/editorStore'
import { clsx } from 'clsx'

export default function OutputTabs() {
  const { 
    activeOutputTab, 
    setActiveOutputTab, 
    isAnalyzing, 
    analysisResult,
    hasError,
  } = useEditorStore()

  const hasAnalysis = !!analysisResult
  const hasRuntimeError = hasError()

  return (
    <div className="flex items-center gap-1 px-2 pt-2 bg-ide-850 border-b border-ide-500/20">
      
      {/* 1. Terminal Tab */}
      <button
        onClick={() => setActiveOutputTab('output')}
        className={clsx(
          "tab-btn flex items-center gap-2",
          activeOutputTab === 'output' ? "active" : ""
        )}
      >
        <Terminal className="w-4 h-4" />
        Output
        {hasError() && (
          <span className="w-2 h-2 rounded-full bg-error-500 shadow-glow-red ml-1" />
        )}
      </button>

      {/* 2. AI Solution Tab (Only enabled if analyzing or has result) */}
      <button
        onClick={() => (isAnalyzing || hasAnalysis || hasRuntimeError) && setActiveOutputTab('ai-solution')}
        disabled={!isAnalyzing && !hasAnalysis && !hasRuntimeError}
        className={clsx(
          "tab-btn flex items-center gap-2",
          activeOutputTab === 'ai-solution' ? "active" : "",
          (!isAnalyzing && !hasAnalysis && !hasRuntimeError) ? "opacity-30 cursor-not-allowed" : ""
        )}
      >
        {isAnalyzing ? (
          <Loader2 className="w-4 h-4 text-accent-400 animate-spin" />
        ) : (
          <Sparkles className={clsx(
            "w-4 h-4", 
            hasAnalysis ? "text-accent-400" : ""
          )} />
        )}
        AI Solution
        {/* Unread badge logic could go here */}
      </button>

      {/* 3. Complexity Tab (Always enabled) */}
      <button
        onClick={() => setActiveOutputTab('complexity')}
        className={clsx(
          "tab-btn flex items-center gap-2",
          activeOutputTab === 'complexity' ? "active" : ""
        )}
      >
        <Clock className="w-4 h-4" />
        Complexity
      </button>

    </div>
  )
}
