import useEditorStore from '@/store/editorStore'
import { clsx } from 'clsx'

export default function IDEContainer({ children }) {
  const { isRightPanelOpen } = useEditorStore()

  return (
    <main 
      className={clsx(
        "flex-1 w-full grid transition-all duration-300 ease-in-out",
        isRightPanelOpen ? "grid-cols-[1fr_minmax(400px,45%)]" : "grid-cols-1"
      )}
    >
      {children}
    </main>
  )
}
