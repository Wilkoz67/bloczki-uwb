import axios from 'axios';
import type { Diagram, Block, Connection, ValidationResult } from '../types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({ baseURL: API_BASE });

export async function listDiagrams(): Promise<Diagram[]> {
  const r = await api.get('/diagrams');
  return r.data;
}

export async function getDiagram(id: number): Promise<Diagram> {
  const r = await api.get(`/diagrams/${id}`);
  return r.data;
}

export async function createDiagram(name: string, description: string): Promise<Diagram> {
  const r = await api.post('/diagrams', { name, description });
  return r.data;
}

export async function saveDiagram(id: number, blocks: Block[], connections: Connection[]): Promise<Diagram> {
  const r = await api.put(`/diagrams/${id}`, { blocks, connections });
  return r.data;
}

export async function deleteDiagram(id: number): Promise<void> {
  await api.delete(`/diagrams/${id}`);
}

export async function validateDiagram(id: number): Promise<ValidationResult> {
  const r = await api.post(`/diagrams/${id}/validate`);
  return r.data;
}

export async function generatePseudocode(id: number): Promise<string> {
  const r = await api.post(`/diagrams/${id}/generate`);
  return r.data.pseudocode;
}

export async function exportDiagram(id: number, format: 'json' | 'pdf' | 'png'): Promise<void> {
  const r = await api.post(`/diagrams/${id}/export?format=${format}`, {}, { responseType: 'blob' });
  const url = URL.createObjectURL(r.data);
  const a = document.createElement('a');
  a.href = url;
  a.download = `diagram_${id}.${format}`;
  a.click();
  URL.revokeObjectURL(url);
}
