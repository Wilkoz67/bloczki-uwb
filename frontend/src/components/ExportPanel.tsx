import React from 'react';

interface Props {
  onExport: (format: 'json' | 'pdf' | 'png') => void;
}

export default function ExportPanel({ onExport }: Props) {
  return (
    <div className="p-3 border-t border-gray-200">
      <div className="font-semibold text-sm mb-2">Eksport</div>
      <div className="flex gap-2">
        <button
          onClick={() => onExport('json')}
          className="flex-1 bg-gray-600 hover:bg-gray-700 text-white text-xs py-1 rounded"
        >JSON</button>
        <button
          onClick={() => onExport('pdf')}
          className="flex-1 bg-red-600 hover:bg-red-700 text-white text-xs py-1 rounded"
        >PDF</button>
        <button
          onClick={() => onExport('png')}
          className="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-xs py-1 rounded"
        >PNG</button>
      </div>
    </div>
  );
}
