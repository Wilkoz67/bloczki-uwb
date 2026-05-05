import React, { useState } from 'react';

interface Props {
  pseudocode: string;
  loading: boolean;
  error: string | null;
  onGenerate: () => void;
}

export default function PseudocodePanel({ pseudocode, loading, error, onGenerate }: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(pseudocode);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="p-3">
      <div className="flex justify-between items-center mb-2">
        <span className="font-semibold text-sm">Pseudokod</span>
        <div className="flex gap-1">
          {pseudocode && (
            <button
              onClick={handleCopy}
              className="bg-gray-500 hover:bg-gray-600 text-white text-xs px-2 py-1 rounded"
            >
              {copied ? 'Skopiowano!' : 'Kopiuj'}
            </button>
          )}
          <button
            onClick={onGenerate}
            disabled={loading}
            className="bg-green-600 hover:bg-green-700 text-white text-xs px-3 py-1 rounded disabled:opacity-50"
          >
            {loading ? 'Generuje...' : 'Generuj'}
          </button>
        </div>
      </div>
      {error && (
        <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded p-2 mb-2">
          {error}
        </div>
      )}
      {pseudocode && (
        <pre className="text-xs bg-gray-900 text-green-400 p-3 rounded overflow-auto max-h-64 font-mono whitespace-pre">
          {pseudocode}
        </pre>
      )}
    </div>
  );
}
