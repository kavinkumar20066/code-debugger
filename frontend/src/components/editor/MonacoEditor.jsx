import Editor from '@monaco-editor/react'
import useEditorStore from '@/store/editorStore'

export default function MonacoEditor() {
  const { code, language, theme, fontSize, setCode } = useEditorStore()

  // Monaco editor configuration options
  const editorOptions = {
    minimap: { enabled: false },
    fontSize: fontSize,
    fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
    fontLigatures: true,
    padding: { top: 20 },
    scrollBeyondLastLine: false,
    smoothScrolling: true,
    cursorBlinking: 'smooth',
    cursorSmoothCaretAnimation: 'on',
    formatOnPaste: true,
    bracketPairColorization: { enabled: true },
    guides: { bracketPairs: true },
    lineHeight: 1.6,
  }

  return (
    <div className="w-full h-full absolute inset-0">
      <Editor
        height="100%"
        language={language}
        theme={theme}
        value={code}
        onChange={(value) => setCode(value || '')}
        options={editorOptions}
        loading={
          <div className="flex items-center justify-center h-full text-ide-400">
            Loading Editor...
          </div>
        }
      />
    </div>
  )
}
