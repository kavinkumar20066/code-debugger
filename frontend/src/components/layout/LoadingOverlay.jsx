import React from 'react'

export default function LoadingOverlay({ message = 'Starting backend — please wait...' }) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-80 text-white">
      <div className="flex flex-col items-center gap-4">
        <svg className="h-12 w-12 animate-spin text-white" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"></path>
        </svg>
        <div className="text-lg font-semibold">{message}</div>
        <div className="text-sm text-ide-400">This may take 10–60s on first run (downloading models).</div>
      </div>
    </div>
  )
}
