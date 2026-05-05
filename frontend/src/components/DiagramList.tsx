import React, { useState } from 'react';
import type { Diagram } from '../types';

interface Props {
  diagrams: Diagram[];
  activeDiagramId: number | null;
  onSelect: (id: number) => void;
  onCreate: (name: string) => void;
  onDelete: (id: number) => void;
}

export default function DiagramList({ diagrams, activeDiagramId, onSelect, onCreate, onDelete }: Props) {
  const [newName, setNewName] = useState('');

  const handleCreate = () => {
    if (newName.trim()) {
      onCreate(newName.trim());
      setNewName('');
    }
  };

  return (
    <div className="w-56 bg-gray-800 text-white flex flex-col h-full">
      <div className="p-3 font-bold text-lg border-b border-gray-600">Bloczki UWB</div>
      <div className="p-3 border-b border-gray-600">
        <input
          className="w-full p-1 text-sm text-black rounded mb-2"
          placeholder="Nazwa diagramu..."
          value={newName}
          onChange={e => setNewName(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleCreate()}
        />
        <button
          onClick={handleCreate}
          className="w-full bg-blue-600 hover:bg-blue-700 py-1 rounded text-sm"
        >
          + Nowy diagram
        </button>
      </div>
      <div className="flex-1 overflow-y-auto">
        {diagrams.map(d => (
          <div
            key={d.id}
            className={`p-3 cursor-pointer border-b border-gray-700 flex justify-between items-center
              ${activeDiagramId === d.id ? 'bg-blue-700' : 'hover:bg-gray-700'}`}
            onClick={() => onSelect(d.id)}
          >
            <div>
              <div className="text-sm font-medium truncate">{d.name}</div>
              <div className="text-xs text-gray-400">{d.blocks.length} bloków</div>
            </div>
            <button
              onClick={e => { e.stopPropagation(); onDelete(d.id); }}
              className="text-red-400 hover:text-red-300 ml-2 text-xs"
            >&#x2715;</button>
          </div>
        ))}
      </div>
    </div>
  );
}
