import { useEffect } from 'react'
import IDEContainer from './components/layout/IDEContainer'
import Navbar from './components/layout/Navbar'
import MonacoEditor from './components/editor/MonacoEditor'
import EditorToolbar from './components/editor/EditorToolbar'
import AgentPopup from './components/agent/AgentPopup'
import OutputTabs from './components/output/OutputTabs'
import TerminalOutput from './components/output/TerminalOutput'
import AITabPanel from './components/agent/AITabPanel'
import ComplexityPanel from './components/agent/ComplexityPanel'
import useEditorStore from './store/editorStore'
import { healthCheck } from './services/api'
import LoadingOverlay from './components/layout/LoadingOverlay'

function App() {
  const { setBackendStatus, activeOutputTab, isRightPanelOpen, backendStatus } = useEditorStore()

  // Ping backend on mount to check health
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await healthCheck()
        setBackendStatus(res.status)
      } catch (e) {
        setBackendStatus('unhealthy')
      }
    }
    checkHealth()
    
    // Poll every 30s
    const interval = setInterval(checkHealth, 30000)
    return () => clearInterval(interval)
  }, [setBackendStatus])

  return (
    <div className="flex flex-col h-screen bg-ide-850 text-ide-200 overflow-hidden font-sans">
      {/* Show loading overlay while backendStatus is unknown or unhealthy */}
      {(backendStatus === 'unknown' || backendStatus === 'unhealthy') && (
        <LoadingOverlay message="Loading..." />
      )}
      <Navbar />
      
      <IDEContainer>
        {/* LEFT PANE: Editor */}
        <div className="flex flex-col h-full relative">
          <EditorToolbar />
          <div className="flex-1 relative border-r border-ide-500/20">
            <MonacoEditor />
            
            {/* The Agent Popup floats over the bottom-right of the editor */}
            <AgentPopup />
          </div>
        </div>

        {/* RIGHT PANE: Output & Analysis */}
        {isRightPanelOpen && (
          <div className="flex flex-col h-full bg-ide-800">
            <OutputTabs />
            
            <div className="flex-1 overflow-hidden">
              {activeOutputTab === 'output' && <TerminalOutput />}
              {activeOutputTab === 'ai-solution' && <AITabPanel />}
              {activeOutputTab === 'complexity' && (
                <ComplexityPanel complexity={useEditorStore.getState().analysisResult?.complexity} />
              )}
            </div>
          </div>
        )}
      </IDEContainer>
    </div>
  )
}

export default App
