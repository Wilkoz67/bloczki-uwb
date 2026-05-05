import React, { useState, useEffect, useCallback } from 'react';
import DiagramList from './components/DiagramList';
import BlockPalette from './components/BlockPalette';
import DiagramCanvas from './components/DiagramCanvas';
import ValidationPanel from './components/ValidationPanel';
import PseudocodePanel from './components/PseudocodePanel';
import ExportPanel from './components/ExportPanel';
import {
  listDiagrams, getDiagram, createDiagram, saveDiagram,
  deleteDiagram, validateDiagram, generatePseudocode, exportDiagram
} from './api/client';
import type { Diagram, Block, Connection, BlockType, ValidationResult } from './types';

export default function App() {
  const [diagrams, setDiagrams] = useState<Diagram[]>([]);
  const [activeDiagram, setActiveDiagram] = useState<Diagram | null>(null);
  const [blocks, setBlocks] = useState<Block[]>([]);
  const [connections, setConnections] = useState<Connection[]>([]);
  const [validationResult, setValidationResult] = useState<ValidationResult | null>(null);
  const [pseudocode, setPseudocode] = useState('');
  const [pseudocodeError, setPseudocodeError] = useState<string | null>(null);
  const [validating, setValidating] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveTimeout, setSaveTimeout] = useState<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    loadDiagrams();
  }, []);

  async function loadDiagrams() {
    try {
      const data = await listDiagrams();
      setDiagrams(data);
    } catch (e) {
      console.error(e);
    }
  }

  async function handleSelectDiagram(id: number) {
    try {
      const diagram = await getDiagram(id);
      setActiveDiagram(diagram);
      setBlocks(diagram.blocks);
      setConnections(diagram.connections);
      setValidationResult(null);
      setPseudocode('');
      setPseudocodeError(null);
    } catch (e) {
      console.error(e);
    }
  }

  async function handleCreateDiagram(name: string) {
    try {
      const diagram = await createDiagram(name, '');
      await loadDiagrams();
      handleSelectDiagram(diagram.id);
    } catch (e) {
      console.error(e);
    }
  }

  async function handleDeleteDiagram(id: number) {
    if (!confirm('Usunac diagram?')) return;
    try {
      await deleteDiagram(id);
      if (activeDiagram?.id === id) {
        setActiveDiagram(null);
        setBlocks([]);
        setConnections([]);
      }
      await loadDiagrams();
    } catch (e) {
      console.error(e);
    }
  }

  const handleDiagramChange = useCallback((newBlocks: Block[], newConnections: Connection[]) => {
    setBlocks(newBlocks);
    setConnections(newConnections);
    // Auto-save with debounce
    if (saveTimeout) clearTimeout(saveTimeout);
    if (activeDiagram) {
      const t = setTimeout(async () => {
        try {
          setSaving(true);
          await saveDiagram(activeDiagram.id, newBlocks, newConnections);
        } catch (e) {
          console.error(e);
        } finally {
          setSaving(false);
        }
      }, 1000);
      setSaveTimeout(t);
    }
  }, [activeDiagram, saveTimeout]);

  function handleAddBlock(type: BlockType) {
    if (!activeDiagram) return;
    const newBlock: Block = {
      id: `block_${Date.now()}`,
      type,
      content: type === 'START' ? 'START' : type === 'STOP' ? 'STOP' : '',
      position_x: 200 + Math.random() * 300,
      position_y: 200 + Math.random() * 200,
    };
    const newBlocks = [...blocks, newBlock];
    handleDiagramChange(newBlocks, connections);
  }

  async function handleValidate() {
    if (!activeDiagram) return;
    setValidating(true);
    try {
      // Save first
      await saveDiagram(activeDiagram.id, blocks, connections);
      const result = await validateDiagram(activeDiagram.id);
      setValidationResult(result);
    } catch (e) {
      console.error(e);
    } finally {
      setValidating(false);
    }
  }

  async function handleGenerate() {
    if (!activeDiagram) return;
    setGenerating(true);
    setPseudocodeError(null);
    setPseudocode('');
    try {
      await saveDiagram(activeDiagram.id, blocks, connections);
      const code = await generatePseudocode(activeDiagram.id);
      setPseudocode(code);
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: { errors?: string[] } } }; message?: string };
      const detail = err?.response?.data?.detail;
      if (detail?.errors) {
        setPseudocodeError('Walidacja nie powiodla sie:\n' + detail.errors.join('\n'));
      } else {
        setPseudocodeError(String(err?.message || 'Blad generowania'));
      }
    } finally {
      setGenerating(false);
    }
  }

  async function handleExport(format: 'json' | 'pdf' | 'png') {
    if (!activeDiagram) return;
    try {
      await saveDiagram(activeDiagram.id, blocks, connections);
      await exportDiagram(activeDiagram.id, format);
    } catch (e) {
      alert('Blad eksportu');
    }
  }

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Left sidebar: diagram list */}
      <DiagramList
        diagrams={diagrams}
        activeDiagramId={activeDiagram?.id ?? null}
        onSelect={handleSelectDiagram}
        onCreate={handleCreateDiagram}
        onDelete={handleDeleteDiagram}
      />

      {/* Block palette */}
      {activeDiagram && (
        <BlockPalette onAddBlock={handleAddBlock} />
      )}

      {/* Main canvas */}
      <div style={{ flex: 1, position: 'relative', overflow: 'hidden' }}>
        {activeDiagram ? (
          <>
            <div style={{
              position: 'absolute', top: 8, left: 8, right: 8, zIndex: 10,
              display: 'flex', justifyContent: 'space-between', alignItems: 'center',
              pointerEvents: 'none'
            }}>
              <div style={{
                background: 'rgba(255,255,255,0.9)', padding: '4px 12px',
                borderRadius: '6px', fontWeight: 'bold', fontSize: '14px',
                boxShadow: '0 1px 4px rgba(0,0,0,0.1)'
              }}>
                {activeDiagram.name}
              </div>
              {saving && (
                <div style={{
                  background: 'rgba(255,255,255,0.9)', padding: '4px 12px',
                  borderRadius: '6px', fontSize: '12px', color: '#6b7280'
                }}>
                  Zapisuje...
                </div>
              )}
            </div>
            <DiagramCanvas
              blocks={blocks}
              connections={connections}
              onChange={handleDiagramChange}
              onAddBlock={handleAddBlock}
            />
          </>
        ) : (
          <div style={{
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            height: '100%', color: '#9ca3af', fontSize: '18px'
          }}>
            Wybierz lub utworz diagram z listy po lewej
          </div>
        )}
      </div>

      {/* Right panel: validation, pseudocode, export */}
      {activeDiagram && (
        <div style={{
          width: '280px', borderLeft: '1px solid #e5e7eb',
          background: 'white', overflowY: 'auto', display: 'flex', flexDirection: 'column'
        }}>
          <div style={{ padding: '8px', background: '#f9fafb', borderBottom: '1px solid #e5e7eb', fontSize: '12px', color: '#6b7280' }}>
            Bloki: {blocks.length} | Polaczenia: {connections.length}
          </div>
          <ValidationPanel
            result={validationResult}
            loading={validating}
            onValidate={handleValidate}
          />
          <div style={{ borderTop: '1px solid #e5e7eb' }}>
            <PseudocodePanel
              pseudocode={pseudocode}
              loading={generating}
              error={pseudocodeError}
              onGenerate={handleGenerate}
            />
          </div>
          <div style={{ marginTop: 'auto' }}>
            <ExportPanel onExport={handleExport} />
          </div>
        </div>
      )}
    </div>
  );
}
