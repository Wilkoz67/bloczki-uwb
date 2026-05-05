import React from 'react';
import type { ValidationResult } from '../types';

interface Props {
  result: ValidationResult | null;
  loading: boolean;
  onValidate: () => void;
}

export default function ValidationPanel({ result, loading, onValidate }: Props) {
  return (
    <div className="p-3">
      <div className="flex justify-between items-center mb-2">
        <span className="font-semibold text-sm">Walidacja</span>
        <button
          onClick={onValidate}
          disabled={loading}
          className="bg-orange-500 hover:bg-orange-600 text-white text-xs px-3 py-1 rounded disabled:opacity-50"
        >
          {loading ? 'Sprawdzam...' : 'Sprawdz'}
        </button>
      </div>
      {result && (
        <div>
          <div className={`text-sm font-bold mb-2 ${result.is_valid ? 'text-green-600' : 'text-red-600'}`}>
            {result.is_valid ? 'Diagram poprawny!' : `Znaleziono ${result.errors.length} blad(ow)`}
          </div>
          {result.errors.map((err, i) => (
            <div key={i} className="text-xs text-red-700 bg-red-50 border border-red-200 rounded p-2 mb-1">
              {i + 1}. {err}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
