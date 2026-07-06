import { Play, Loader2 } from 'lucide-react'
import useEditorStore from '@/store/editorStore'
import { useCodeExecution } from '@/hooks/useCodeExecution'
import { clsx } from 'clsx'

const LANGUAGES = [
  { id: 'python', label: 'Python 3', icon: '🐍' },
  { id: 'javascript', label: 'JavaScript', icon: '🟨' },
  { id: 'typescript', label: 'TypeScript', icon: '🔷' },
  { id: 'java', label: 'Java', icon: '☕' },
  { id: 'cpp', label: 'C++', icon: '⚙️' },
]

export default function EditorToolbar() {
  const { language, setLanguage, isRunning, setActiveOutputTab, setRightPanelOpen } = useEditorStore()
  const { runCode } = useCodeExecution()

  const handleRun = () => {
    setRightPanelOpen(true)
    setActiveOutputTab('output')
    runCode()
  }

  return (
    <div className="h-12 border-b border-ide-500/20 bg-ide-900/50 flex items-center justify-between px-4">
      
      {/* Language Selector */}
      <div className="flex items-center gap-3">
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          className="bg-ide-800 border border-ide-500/30 text-ide-200 text-sm rounded-lg px-3 py-1.5 focus:outline-none focus:border-accent-500 transition-colors cursor-pointer appearance-none min-w-[140px]"
        >
          {LANGUAGES.map((lang) => (
            <option key={lang.id} value={lang.id}>
              {lang.icon} {lang.label}
            </option>
          ))}
        </select>
        
        {/* Helper text */}
        <span className="text-xs text-ide-400 hidden sm:inline-block">
          Select language to load a buggy example snippet
        </span>
      </div>

      {/* Run Action */}
      <button
        onClick={handleRun}
        disabled={isRunning}
        className={clsx(
          "btn-primary",
          isRunning && "opacity-70 cursor-not-allowed"
        )}
      >
        {isRunning ? (
          <>
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Executing...</span>
          </>
        ) : (
          <>
            <Play className="w-4 h-4" />
            <span>Run Code</span>
          </>
        )}
      </button>

    </div>
  )
}
