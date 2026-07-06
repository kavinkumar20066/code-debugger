// =============================================================================
// frontend/src/store/editorStore.js
// =============================================================================
// Zustand global state store — the single source of truth for the IDE.
// =============================================================================

import { create } from 'zustand'

const DEFAULT_CODE = {
  python: `# Proactive Coding Agent IDE — Python
# Write your code below and click "Run Code"

def find_element(arr, target):
    """Find target in array — has a bug! Can you spot it?"""
    for i in range(len(arr) + 1):  # Bug: off-by-one error
        if arr[i] == target:
            return i
    return -1

my_list = [1, 2, 3, 4, 5]
result = find_element(my_list, 3)
print(f"Found at index: {result}")
`,

  javascript: `// Proactive Coding Agent IDE — JavaScript
// Write your code below and click "Run Code"

function findDuplicates(arr) {
  const seen = {};
  const duplicates = [];
  
  for (let i = 0; i <= arr.length; i++) {  // Bug: off-by-one
    if (seen[arr[i]]) {
      duplicates.push(arr[i]);
    }
    seen[arr[i]] = true;
  }
  return duplicates;
}

const numbers = [1, 2, 3, 2, 4, 3, 5];
console.log(findDuplicates(numbers));
`,

  java: `// Proactive Coding Agent IDE — Java
public class Main {
    public static int factorial(int n) {
        if (n == 0) return 1;
        return n * factorial(n - 1);
    }
    
    public static void main(String[] args) {
        System.out.println("5! = " + factorial(5));
        System.out.println("Negative: " + factorial(-1)); // Bug: infinite recursion
    }
}
`,

  cpp: `// Proactive Coding Agent IDE — C++
#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> arr = {1, 2, 3, 4, 5};
    
    // Bug: accessing out-of-bounds index
    for (int i = 0; i <= arr.size(); i++) {
        cout << arr[i] << " ";
    }
    cout << endl;
    return 0;
}
`,

  typescript: `// Proactive Coding Agent IDE — TypeScript
interface User {
  name: string;
  age: number;
}

function greetUser(user: User | null): string {
  // Bug: no null check before accessing properties
  return \`Hello, \${user.name}! You are \${user.age} years old.\`;
}

const user = null;
console.log(greetUser(user));
`,
}

const useEditorStore = create((set, get) => ({
  // ===========================================================================
  // EDITOR STATE
  // ===========================================================================
  code: DEFAULT_CODE.python,
  language: 'python',
  fontSize: 14,
  theme: 'vs-dark',

  setCode: (code) => set({ code }),
  setLanguage: (language) => set({
    language,
    code: DEFAULT_CODE[language] || `// Write your ${language} code here\n`,
  }),
  setFontSize: (fontSize) => set({ fontSize }),

  // ===========================================================================
  // EXECUTION STATE
  // ===========================================================================
  isRunning: false,
  executionResult: null,

  setIsRunning: (isRunning) => set({ isRunning }),
  setExecutionResult: (executionResult) => set({ executionResult }),
  clearOutput: () => set({ executionResult: null }),

  // ===========================================================================
  // AI AGENT STATE
  // ===========================================================================
  isAgentPopupVisible: false,
  agentDismissed: false,
  isAnalyzing: false,
  analysisResult: null,

  showAgentPopup: () => set({ isAgentPopupVisible: true, agentDismissed: false }),
  hideAgentPopup: () => set({ isAgentPopupVisible: false }),
  dismissAgent: () => set({ isAgentPopupVisible: false, agentDismissed: true }),
  setIsAnalyzing: (isAnalyzing) => set({ isAnalyzing }),
  setAnalysisResult: (analysisResult) => set({ analysisResult }),
  clearAnalysis: () => set({ analysisResult: null, isAgentPopupVisible: false }),

  // ===========================================================================
  // UI STATE
  // ===========================================================================
  activeOutputTab: 'output',   // 'output' | 'ai-solution' | 'complexity'
  isRightPanelOpen: true,
  backendStatus: 'unknown',    // 'healthy' | 'degraded' | 'unhealthy' | 'unknown'

  setActiveOutputTab: (activeOutputTab) => set({ activeOutputTab }),
  setRightPanelOpen: (isRightPanelOpen) => set({ isRightPanelOpen }),
  setBackendStatus: (backendStatus) => set({ backendStatus }),

  // ===========================================================================
  // COMPUTED HELPERS
  // ===========================================================================
  hasError: () => {
    const { executionResult } = get()
    return executionResult?.has_error === true
  },
}))

export default useEditorStore
