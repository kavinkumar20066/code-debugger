import { useCallback } from 'react'
import { analyzeError } from '@/services/api'
import useEditorStore from '@/store/editorStore'

export function useAIAnalysis() {
  const {
    code,
    language,
    executionResult,
    setIsAnalyzing,
    setAnalysisResult,
    setActiveOutputTab,
    setRightPanelOpen,
  } = useEditorStore()

  const startAnalysis = useCallback(async () => {
    if (!code || !executionResult?.has_error) return

    setIsAnalyzing(true)
    setRightPanelOpen(true)
    // Open the AI solution tab preemptively while it loads
    setActiveOutputTab('ai-solution')

    try {
      const result = await analyzeError(code, executionResult.stderr, language)
      setAnalysisResult(result)
    } catch (err) {
      setAnalysisResult({
        solution: `### Analysis Failed\n\nUnable to reach the AI agent backend.\n\nError: ${err.message}`,
        explanation: 'The request to the Cache-First RAG pipeline failed.',
        complexity: {
          time_complexity: 'O(?)',
          space_complexity: 'O(?)',
          explanation: 'Analysis failed.',
          max_loop_depth: 0,
          has_recursion: false,
        },
        source: 'unavailable',
        analysis_time_ms: 0,
      })
    } finally {
      setIsAnalyzing(false)
    }
  }, [code, language, executionResult, setIsAnalyzing, setAnalysisResult, setActiveOutputTab, setRightPanelOpen])

  return { startAnalysis }
}
