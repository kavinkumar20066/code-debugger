import { AnimatePresence, motion } from 'framer-motion'
import { Sparkles, X, ChevronRight } from 'lucide-react'
import useEditorStore from '@/store/editorStore'
import { useAIAnalysis } from '@/hooks/useAIAnalysis'

export default function AgentPopup() {
  const { isAgentPopupVisible, dismissAgent } = useEditorStore()
  const { startAnalysis } = useAIAnalysis()

  const handleAccept = () => {
    // 1. Hide the popup immediately
    useEditorStore.getState().hideAgentPopup()
    // 2. Trigger the backend RAG pipeline
    startAnalysis()
  }

  return (
    <AnimatePresence>
      {isAgentPopupVisible && (
        <motion.div
          initial={{ opacity: 0, y: 50, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 20, scale: 0.95 }}
          transition={{ type: "spring", stiffness: 400, damping: 25 }}
          className="absolute bottom-6 right-6 z-50 w-[360px]"
        >
          {/* Outer glowing border container */}
          <div className="relative rounded-2xl p-[1px] bg-gradient-to-br from-accent-500/50 via-ide-500/20 to-transparent shadow-popup">
            
            {/* Inner background */}
            <div className="bg-ide-800/95 backdrop-blur-xl rounded-2xl p-5 overflow-hidden relative">
              
              {/* Background accent glow */}
              <div className="absolute -top-10 -right-10 w-32 h-32 bg-accent-500/20 blur-3xl rounded-full" />

              {/* Close button */}
              <button 
                onClick={dismissAgent}
                className="absolute top-3 right-3 p-1.5 text-ide-400 hover:text-ide-200 hover:bg-ide-700/50 rounded-lg transition-colors z-10"
              >
                <X className="w-4 h-4" />
              </button>

              {/* Content */}
              <div className="relative z-10">
                <div className="flex items-center gap-3 mb-3">
                  <div className="w-10 h-10 rounded-xl bg-accent-500/20 flex items-center justify-center border border-accent-400/30 shadow-glow-blue relative">
                    <Sparkles className="w-5 h-5 text-accent-400 animate-pulse" />
                    {/* Ping animation behind icon */}
                    <div className="absolute inset-0 rounded-xl border border-accent-400/50 animate-ping opacity-20" />
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-ide-50 tracking-tight">
                      Error Detected
                    </h3>
                    <p className="text-xs text-accent-300 font-medium">
                      Proactive Agent
                    </p>
                  </div>
                </div>

                <p className="text-sm text-ide-200 leading-relaxed mb-5">
                  Your code threw an exception. I can analyze this using the knowledge base and suggest a fix.
                </p>

                {/* Actions */}
                <div className="flex gap-3">
                  <button
                    onClick={handleAccept}
                    className="flex-1 bg-accent-600 hover:bg-accent-500 text-white text-sm font-semibold py-2.5 rounded-lg shadow-glow-blue hover:scale-[1.02] active:scale-[0.98] transition-all flex items-center justify-center gap-2 group"
                  >
                    <span>Analyze Error</span>
                    <ChevronRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
                  </button>
                  <button
                    onClick={dismissAgent}
                    className="px-4 py-2.5 text-sm font-medium text-ide-300 hover:text-ide-100 bg-ide-700/50 hover:bg-ide-600 rounded-lg transition-colors active:scale-[0.98]"
                  >
                    Dismiss
                  </button>
                </div>
              </div>

            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
