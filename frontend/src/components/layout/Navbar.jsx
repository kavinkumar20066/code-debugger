import { PanelLeftClose, PanelLeft, Settings, Database, Activity } from 'lucide-react'
import useEditorStore from '@/store/editorStore'
import { clsx } from 'clsx'

export default function Navbar() {
  const { isRightPanelOpen, setRightPanelOpen, backendStatus } = useEditorStore()

  return (
    <nav className="h-12 border-b border-ide-500/20 bg-ide-900 flex items-center justify-between px-4 flex-shrink-0">
      
      {/* Brand */}
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-accent-600/20 flex items-center justify-center border border-accent-500/30">
          <Activity className="w-4 h-4 text-accent-400" />
        </div>
        <div>
          <h1 className="text-sm font-bold text-ide-100 tracking-tight">
            Proactive IDE
          </h1>
          <p className="text-xxs text-ide-400 uppercase tracking-widest font-semibold">
            AI Code Debugger
          </p>
        </div>
      </div>

      {/* Center - Status Indicators */}
      <div className="hidden md:flex items-center gap-6 px-4 py-1.5 rounded-full bg-ide-800/50 border border-ide-500/20">
        
        {/* Backend Status */}
        <div className="flex items-center gap-2">
          <div className={clsx(
            "w-2 h-2 rounded-full",
            backendStatus === 'healthy' ? "bg-success-400 shadow-glow-green" :
            backendStatus === 'degraded' ? "bg-warning-400" :
            backendStatus === 'unhealthy' ? "bg-error-400 shadow-glow-red" :
            "bg-ide-500"
          )} />
          <span className="text-xs text-ide-300 font-medium">
            {backendStatus === 'healthy' ? 'System Online' : 
             backendStatus === 'unhealthy' ? 'Backend Offline' : 'Connecting...'}
          </span>
        </div>

        <div className="w-px h-3 bg-ide-500/30" />

        {/* Database Status */}
        <div className="flex items-center gap-1.5">
          <Database className="w-3 h-3 text-ide-400" />
          <span className="text-xs text-ide-300 font-medium">pgvector</span>
        </div>
      </div>

      {/* Right Actions */}
      <div className="flex items-center gap-2">
        <button 
          className="p-2 text-ide-400 hover:text-ide-200 hover:bg-ide-700/50 rounded-lg transition-colors"
          title="Settings"
        >
          <Settings className="w-4 h-4" />
        </button>
        <div className="w-px h-4 bg-ide-500/30 mx-1" />
        <button
          onClick={() => setRightPanelOpen(!isRightPanelOpen)}
          className={clsx(
            "p-2 rounded-lg transition-colors",
            isRightPanelOpen 
              ? "text-accent-400 bg-accent-500/10 hover:bg-accent-500/20" 
              : "text-ide-400 hover:text-ide-200 hover:bg-ide-700/50"
          )}
          title="Toggle Output Panel"
        >
          {isRightPanelOpen ? (
            <PanelLeftClose className="w-4 h-4" />
          ) : (
            <PanelLeft className="w-4 h-4" />
          )}
        </button>
      </div>

    </nav>
  )
}
