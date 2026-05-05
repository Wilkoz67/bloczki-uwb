import React from 'react';
import type { BlockType } from '../types';

const BLOCK_TYPES: { type: BlockType; label: string; color: string; desc: string }[] = [
  { type: 'START', label: 'START', color: 'bg-green-200 border-green-600', desc: 'Poczatek' },
  { type: 'STOP', label: 'STOP', color: 'bg-red-200 border-red-600', desc: 'Koniec' },
  { type: 'OPERATION', label: 'OPERACJA', color: 'bg-blue-200 border-blue-600', desc: 'Przypisanie / obliczenie' },
  { type: 'IO', label: 'WEJSCIE/WYJSCIE', color: 'bg-yellow-200 border-yellow-600', desc: 'Wczytaj / Wypisz' },
  { type: 'CONDITION', label: 'WARUNEK (if)', color: 'bg-pink-200 border-pink-600', desc: 'Decyzja TAK/NIE' },
  { type: 'WHILE', label: 'PETLA (while)', color: 'bg-purple-200 border-purple-600', desc: 'Petla warunkowa' },
  { type: 'FOR', label: 'PETLA (for)', color: 'bg-indigo-200 border-indigo-600', desc: 'Petla zliczajaca' },
];

interface Props {
  onAddBlock: (type: BlockType) => void;
}

export default function BlockPalette({ onAddBlock }: Props) {
  return (
    <div className="w-48 bg-gray-100 border-r border-gray-300 flex flex-col">
      <div className="p-2 font-semibold text-sm text-gray-700 border-b border-gray-300">Palette blokow</div>
      <div className="flex-1 overflow-y-auto p-2 space-y-2">
        {BLOCK_TYPES.map(({ type, label, color, desc }) => (
          <button
            key={type}
            onClick={() => onAddBlock(type)}
            className={`w-full p-2 rounded border-2 text-xs font-medium text-left ${color} hover:opacity-80 transition-opacity`}
            title={desc}
          >
            <div className="font-bold">{label}</div>
            <div className="text-gray-600">{desc}</div>
          </button>
        ))}
      </div>
    </div>
  );
}
