export type BlockType = 'START' | 'STOP' | 'OPERATION' | 'IO' | 'CONDITION' | 'WHILE' | 'FOR';

export interface Block {
  id: string;
  type: BlockType;
  content: string;
  position_x: number;
  position_y: number;
  diagram_id?: number;
}

export interface Connection {
  id: string;
  from_block_id: string;
  to_block_id: string;
  label: string;
  diagram_id?: number;
}

export interface Diagram {
  id: number;
  name: string;
  description: string;
  created_at: string;
  updated_at: string;
  blocks: Block[];
  connections: Connection[];
}

export interface ValidationResult {
  is_valid: boolean;
  errors: string[];
}
