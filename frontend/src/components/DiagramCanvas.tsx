import React, { useCallback, useState, useEffect } from 'react';
import ReactFlow, {
  addEdge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  MarkerType,
  Handle,
  Position,
} from 'reactflow';
import type {
  Connection,
  Edge,
  Node,
  NodeTypes,
  NodeChange,
  EdgeChange,
} from 'reactflow';
import 'reactflow/dist/style.css';
import type { Block, Connection as DiagramConnection, BlockType } from '../types';

// Custom node components
function StartStopNode({ data }: { data: { label: string; type: string; onEdit: (id: string) => void; id: string } }) {
  const isStart = data.type === 'START';
  return (
    <div
      style={{
        background: isStart ? '#d1fae5' : '#fee2e2',
        border: `2px solid ${isStart ? '#059669' : '#dc2626'}`,
        borderRadius: '50%',
        padding: '10px 20px',
        minWidth: '80px',
        textAlign: 'center',
        fontWeight: 'bold',
        cursor: 'pointer',
      }}
      onDoubleClick={() => data.onEdit(data.id)}
    >
      {data.type !== 'START' && <Handle type="target" position={Position.Top} />}
      <div>{data.label || data.type}</div>
      {data.type !== 'STOP' && <Handle type="source" position={Position.Bottom} />}
    </div>
  );
}

function OperationNode({ data }: { data: { label: string; id: string; onEdit: (id: string) => void } }) {
  return (
    <div
      style={{
        background: '#dbeafe', border: '2px solid #2563eb',
        padding: '8px 12px', minWidth: '120px', textAlign: 'center',
        cursor: 'pointer',
      }}
      onDoubleClick={() => data.onEdit(data.id)}
    >
      <Handle type="target" position={Position.Top} />
      <div style={{ fontSize: '12px' }}>{data.label || 'operacja'}</div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}

function IONode({ data }: { data: { label: string; id: string; onEdit: (id: string) => void } }) {
  return (
    <div
      style={{
        background: '#fef3c7', border: '2px solid #d97706',
        padding: '8px 12px', minWidth: '140px', textAlign: 'center',
        transform: 'skewX(-10deg)',
        cursor: 'pointer',
      }}
      onDoubleClick={() => data.onEdit(data.id)}
    >
      <Handle type="target" position={Position.Top} />
      <div style={{ transform: 'skewX(10deg)', fontSize: '12px' }}>{data.label || 'I/O'}</div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}

function ConditionNode({ data }: { data: { label: string; id: string; onEdit: (id: string) => void } }) {
  return (
    <div
      style={{
        background: '#fce7f3', border: '2px solid #db2777',
        padding: '8px 12px', minWidth: '120px', textAlign: 'center',
        clipPath: 'polygon(50% 0%, 100% 50%, 50% 100%, 0% 50%)',
        height: '90px', display: 'flex', alignItems: 'center', justifyContent: 'center',
        cursor: 'pointer',
      }}
      onDoubleClick={() => data.onEdit(data.id)}
    >
      <Handle type="target" position={Position.Top} />
      <div style={{ fontSize: '11px', fontWeight: 'bold' }}>{data.label || 'warunek'}</div>
      <Handle type="source" position={Position.Bottom} id="tak" style={{ left: '25%' }} />
      <Handle type="source" position={Position.Bottom} id="nie" style={{ left: '75%' }} />
    </div>
  );
}

function LoopNode({ data }: { data: { label: string; type: string; id: string; onEdit: (id: string) => void } }) {
  const isFor = data.type === 'FOR';
  return (
    <div
      style={{
        background: isFor ? '#e0e7ff' : '#ede9fe',
        border: `2px solid ${isFor ? '#4f46e5' : '#7c3aed'}`,
        padding: '8px 12px', minWidth: '140px', textAlign: 'center',
        borderRadius: '8px 8px 0 0',
        cursor: 'pointer',
      }}
      onDoubleClick={() => data.onEdit(data.id)}
    >
      <Handle type="target" position={Position.Top} />
      <div style={{ fontSize: '11px', fontWeight: 'bold' }}>{isFor ? 'FOR' : 'WHILE'}</div>
      <div style={{ fontSize: '11px' }}>{data.label || 'warunek'}</div>
      <Handle type="source" position={Position.Bottom} id="tak" style={{ left: '30%' }} />
      <Handle type="source" position={Position.Bottom} id="nie" style={{ left: '70%' }} />
    </div>
  );
}

const nodeTypes: NodeTypes = {
  startStop: StartStopNode,
  operation: OperationNode,
  io: IONode,
  condition: ConditionNode,
  loop: LoopNode,
};

function blockTypeToNodeType(type: BlockType): string {
  switch (type) {
    case 'START': case 'STOP': return 'startStop';
    case 'OPERATION': return 'operation';
    case 'IO': return 'io';
    case 'CONDITION': return 'condition';
    case 'WHILE': case 'FOR': return 'loop';
    default: return 'operation';
  }
}

interface Props {
  blocks: Block[];
  connections: DiagramConnection[];
  onChange: (blocks: Block[], connections: DiagramConnection[]) => void;
  onAddBlock: (type: BlockType) => void;
}

export default function DiagramCanvas({ blocks, connections, onChange, onAddBlock }: Props) {
  const [editingNode, setEditingNode] = useState<{ id: string; content: string } | null>(null);

  const makeEditHandler = (currentBlocks: Block[]) => (id: string) => {
    const block = currentBlocks.find(b => b.id === id);
    if (block) setEditingNode({ id, content: block.content });
  };

  const blocksToNodes = (blks: Block[]): Node[] =>
    blks.map(b => ({
      id: b.id,
      type: blockTypeToNodeType(b.type),
      position: { x: b.position_x, y: b.position_y },
      data: {
        id: b.id,
        label: b.content,
        type: b.type,
        onEdit: makeEditHandler(blks),
      },
    }));

  const connectionsToEdges = (conns: DiagramConnection[]): Edge[] =>
    conns.map(c => ({
      id: c.id,
      source: c.from_block_id,
      target: c.to_block_id,
      label: c.label,
      markerEnd: { type: MarkerType.ArrowClosed },
      style: { stroke: c.label === 'TAK' ? '#16a34a' : c.label === 'NIE' ? '#dc2626' : '#374151' },
    }));

  const [nodes, setNodes, onNodesChange] = useNodesState(blocksToNodes(blocks));
  const [edges, setEdges, onEdgesChange] = useEdgesState(connectionsToEdges(connections));

  useEffect(() => {
    setNodes(blocksToNodes(blocks));
  }, [blocks]);

  useEffect(() => {
    setEdges(connectionsToEdges(connections));
  }, [connections]);

  const onConnect = useCallback(
    (params: Connection) => {
      const label = prompt('Etykieta polaczenia (TAK / NIE / puste):') || '';
      const normalizedLabel = label.toUpperCase() === 'TAK' ? 'TAK' : label.toUpperCase() === 'NIE' ? 'NIE' : label;
      const newEdge: Edge = {
        ...params,
        id: `e${Date.now()}`,
        label: normalizedLabel,
        markerEnd: { type: MarkerType.ArrowClosed },
        source: params.source!,
        target: params.target!,
      };
      setEdges(eds => addEdge(newEdge, eds));
      const newConn: DiagramConnection = {
        id: newEdge.id,
        from_block_id: params.source!,
        to_block_id: params.target!,
        label: normalizedLabel,
      };
      onChange(blocks, [...connections, newConn]);
    },
    [blocks, connections, onChange]
  );

  const onNodesChangeHandler = useCallback(
    (changes: NodeChange[]) => {
      onNodesChange(changes);
      const posChanges = changes.filter((c): c is NodeChange & { type: 'position'; position: { x: number; y: number } } =>
        c.type === 'position' && 'position' in c && c.position != null
      );
      if (posChanges.length > 0) {
        const updatedBlocks = blocks.map(b => {
          const change = posChanges.find(c => c.id === b.id);
          if (change && 'position' in change && change.position) {
            return { ...b, position_x: change.position.x, position_y: change.position.y };
          }
          return b;
        });
        onChange(updatedBlocks, connections);
      }
      const deleteChanges = changes.filter(c => c.type === 'remove');
      if (deleteChanges.length > 0) {
        const deletedIds = new Set(deleteChanges.map(c => c.id));
        const updatedBlocks = blocks.filter(b => !deletedIds.has(b.id));
        const updatedConns = connections.filter(c => !deletedIds.has(c.from_block_id) && !deletedIds.has(c.to_block_id));
        onChange(updatedBlocks, updatedConns);
      }
    },
    [blocks, connections, onChange, onNodesChange]
  );

  const onEdgesChangeHandler = useCallback(
    (changes: EdgeChange[]) => {
      onEdgesChange(changes);
      const deleteChanges = changes.filter(c => c.type === 'remove');
      if (deleteChanges.length > 0) {
        const deletedIds = new Set(deleteChanges.map(c => c.id));
        const updatedConns = connections.filter(c => !deletedIds.has(c.id));
        onChange(blocks, updatedConns);
      }
    },
    [blocks, connections, onChange, onEdgesChange]
  );

  const saveEdit = () => {
    if (!editingNode) return;
    const updatedBlocks = blocks.map(b =>
      b.id === editingNode.id ? { ...b, content: editingNode.content } : b
    );
    onChange(updatedBlocks, connections);
    setEditingNode(null);
  };

  return (
    <div style={{ width: '100%', height: '100%', position: 'relative' }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChangeHandler}
        onEdgesChange={onEdgesChangeHandler}
        onConnect={onConnect}
        nodeTypes={nodeTypes}
        fitView
        deleteKeyCode="Delete"
      >
        <Background />
        <Controls />
        <MiniMap />
      </ReactFlow>

      {editingNode && (
        <div style={{
          position: 'absolute', top: '50%', left: '50%',
          transform: 'translate(-50%, -50%)',
          background: 'white', padding: '20px', borderRadius: '8px',
          boxShadow: '0 4px 20px rgba(0,0,0,0.3)', zIndex: 1000, minWidth: '300px'
        }}>
          <div style={{ fontWeight: 'bold', marginBottom: '10px' }}>Edytuj tresc bloku</div>
          <input
            autoFocus
            style={{ width: '100%', padding: '8px', border: '1px solid #ccc', borderRadius: '4px', marginBottom: '10px' }}
            value={editingNode.content}
            onChange={e => setEditingNode({ ...editingNode, content: e.target.value })}
            onKeyDown={e => { if (e.key === 'Enter') saveEdit(); if (e.key === 'Escape') setEditingNode(null); }}
          />
          <div style={{ display: 'flex', gap: '8px', justifyContent: 'flex-end' }}>
            <button onClick={() => setEditingNode(null)}
              style={{ padding: '6px 14px', background: '#e5e7eb', borderRadius: '4px', cursor: 'pointer', border: 'none' }}>
              Anuluj
            </button>
            <button onClick={saveEdit}
              style={{ padding: '6px 14px', background: '#2563eb', color: 'white', borderRadius: '4px', cursor: 'pointer', border: 'none' }}>
              Zapisz
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
