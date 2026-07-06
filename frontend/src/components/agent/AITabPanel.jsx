import { motion } from 'framer-motion'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism'
import { Sparkles, Zap, Check, FileCheck2, Lightbulb } from 'lucide-react'
import useEditorStore from '@/store/editorStore'

export default function AITabPanel() {
  const { isAnalyzing, analysisResult } = useEditorStore()

  // ---------------------------------------------------------------------------
  // LOADING STATE
  // ---------------------------------------------------------------------------
  if (isAnalyzing) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-6 p-8 text-center bg-ide-900">
        <div className="relative">
          {/* Pulsing ring */}
          <div className="absolute inset-0 rounded-full border-2 border-accent-500/30 animate-ping" />
          <div className="relative w-16 h-16 rounded-full bg-accent-900 border border-accent-500/50 flex items-center justify-center shadow-glow-blue">
            <Sparkles className="w-8 h-8 text-accent-400 animate-pulse" />
          </div>
        </div>
        
        <div className="space-y-2 max-w-[280px]">
          <h3 className="text-lg font-bold text-ide-50">Analyzing Error</h3>
          <p className="text-sm text-ide-400 leading-relaxed">
            Querying pgvector cache and LLM to find the root cause...
          </p>
        </div>

        {/* Loading skeleton lines */}
        <div className="w-full max-w-sm space-y-3 mt-4">
          <div className="h-2 w-full skeleton rounded-full" />
          <div className="h-2 w-5/6 skeleton rounded-full" />
          <div className="h-2 w-4/6 skeleton rounded-full" />
        </div>
      </div>
    )
  }

  // ---------------------------------------------------------------------------
  // EMPTY STATE
  // ---------------------------------------------------------------------------
  if (!analysisResult) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-4 text-ide-500 bg-ide-900 p-8 text-center">
        <div className="w-16 h-16 rounded-full bg-ide-800 flex items-center justify-center border border-ide-500/20">
          <Sparkles className="w-8 h-8 text-ide-600" />
        </div>
        <div className="space-y-1 max-w-[250px]">
          <h3 className="text-sm font-semibold text-ide-300">AI Assistant Ready</h3>
          <p className="text-xs leading-relaxed">
            Run your code. If an error occurs, the AI agent will analyze it here.
          </p>
        </div>
      </div>
    )
  }

  // ---------------------------------------------------------------------------
  // RESULT STATE
  // ---------------------------------------------------------------------------
  const {
    solution,
    explanation,
    source,
    cache_similarity,
    analysis_time_ms,
  } = analysisResult

  const isCacheHit = source === 'cache'
  const isUnavailable = source === 'unavailable'
  const hasCodeSolution = solution && solution.includes('```')

  return (
    <div className="flex flex-col h-full bg-ide-900 overflow-y-auto">
      
      {/* ── Metadata Header ── */}
      <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 bg-ide-850 border-b border-ide-500/20 sticky top-0 z-10 backdrop-blur-md">
        
        {/* Source Badge */}
        <div className="flex items-center gap-2">
          {isCacheHit ? (
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-success-900/50 border border-success-500/30 text-success-300 shadow-glow-green">
              <Zap className="w-3.5 h-3.5" />
              <span className="text-xs font-bold uppercase tracking-wider">Cache Hit</span>
            </div>
          ) : isUnavailable ? (
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-danger-900/50 border border-danger-500/30 text-danger-300">
              <Lightbulb className="w-3.5 h-3.5" />
              <span className="text-xs font-bold uppercase tracking-wider">AI Unavailable</span>
            </div>
          ) : (
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-warning-900/50 border border-warning-500/30 text-warning-300">
              <Sparkles className="w-3.5 h-3.5" />
              <span className="text-xs font-bold uppercase tracking-wider">LLM Generation</span>
            </div>
          )}
        </div>

        {/* Stats */}
        <div className="flex items-center gap-4 text-xxs font-mono text-ide-400">
          {isCacheHit && cache_similarity && (
            <div className="flex items-center gap-1.5" title="Cosine Similarity Score">
              <Check className="w-3.5 h-3.5 text-success-400" />
              <span>Match: {(cache_similarity * 100).toFixed(1)}%</span>
            </div>
          )}
          <div className="flex items-center gap-1.5">
            <span className="text-ide-500">Speed:</span>
            <span className="text-ide-300 font-semibold">{analysis_time_ms.toFixed(0)}ms</span>
          </div>
        </div>
      </div>

      {/* ── Content Body ── */}
      <motion.div 
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="p-5 space-y-6"
      >
        
        {/* Explanation Section */}
        <section className="space-y-3">
          <div className="flex items-center gap-2 text-ide-100">
            <Lightbulb className="w-4 h-4 text-accent-400" />
            <h2 className="text-sm font-bold uppercase tracking-wider">Root Cause</h2>
          </div>
          <div className="glass-card p-4 text-sm text-ide-200 leading-relaxed">
            <ReactMarkdown className="prose prose-invert prose-p:my-1 prose-a:text-accent-400">
              {explanation}
            </ReactMarkdown>
          </div>
        </section>

        {/* Code Solution Section - Only show if AI mode is 'full' */}
        {hasCodeSolution && (
          <section className="space-y-3">
            <div className="flex items-center gap-2 text-ide-100">
              <FileCheck2 className="w-4 h-4 text-success-400" />
              <h2 className="text-sm font-bold uppercase tracking-wider">Fixed Code</h2>
            </div>
            
            <div className="border border-ide-500/20 rounded-xl overflow-hidden shadow-panel">
              <ReactMarkdown
                className="prose-ide"
                remarkPlugins={[remarkGfm]}
                components={{
                  code({ node, inline, className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || '')
                    return !inline && match ? (
                      <SyntaxHighlighter
                        {...props}
                        children={String(children).replace(/\n$/, '')}
                        style={vscDarkPlus}
                        language={match[1]}
                        PreTag="div"
                        customStyle={{
                          margin: 0,
                          padding: '1rem',
                          backgroundColor: 'transparent',
                          fontSize: '0.85rem',
                          lineHeight: '1.5',
                        }}
                      />
                    ) : (
                      <code {...props} className={className}>
                        {children}
                      </code>
                    )
                  }
                }}
              >
                {solution}
              </ReactMarkdown>
            </div>
          </section>
        )}

      </motion.div>
    </div>
  )
}
