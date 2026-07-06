import { useCallback } from 'react'
import { executeCode } from '@/services/api'
import useEditorStore from '@/store/editorStore'

export function useCodeExecution() {
  const {
    code,
    language,
    setIsRunning,
    setExecutionResult,
    setRightPanelOpen,
    setActiveOutputTab,
    showAgentPopup,
    agentDismissed,
    clearAnalysis,
  } = useEditorStore()

  const runCode = useCallback(async () => {
    if (!code.trim()) return

    setIsRunning(true)
    clearAnalysis()   // Clear previous AI results on every new run

    try {
      const result = await executeCode(code, language)
      setExecutionResult(result)

      if (result.has_error) {
        setRightPanelOpen(true)
        setActiveOutputTab('ai-solution')
      }

      // If there's an error AND the user hasn't dismissed the agent for this session,
      // show the AI popup after a short delay (so the user can read the error first)
      if (result.has_error && !agentDismissed) {
        setTimeout(() => {
          showAgentPopup()
        }, 800)
      }
    } catch (err) {
      // Network error, backend down, etc.
      setExecutionResult({
        stdout: '',
        stderr: `Failed to connect to the backend:\n${err.message}\n\nIs the FastAPI server running on http://localhost:8000?`,
        exit_code: -1,
        has_error: true,
        execution_time_ms: 0,
        language,
      })
    } finally {
      setIsRunning(false)
    }
  }, [code, language, agentDismissed, setIsRunning, setExecutionResult, showAgentPopup, clearAnalysis])

  return { runCode }
}
