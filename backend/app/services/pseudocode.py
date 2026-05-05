from typing import Dict, List, Optional, Tuple
from collections import defaultdict

def generate_pseudocode(blocks: list, connections: list) -> str:
    """Generate structured pseudocode from diagram blocks and connections."""
    block_map = {b["id"]: b for b in blocks}
    out_edges = defaultdict(list)   # block_id -> list of (target_id, label)

    for conn in connections:
        out_edges[conn["from_block_id"]].append((conn["to_block_id"], conn.get("label", "")))

    # Sort edges for determinism: TAK before NIE, then by target id
    for bid in out_edges:
        out_edges[bid].sort(key=lambda x: (x[1] != "TAK", x[1] != "", x[0]))

    starts = [b for b in blocks if b["type"] == "START"]
    if not starts:
        raise ValueError("Brak bloku START")

    start_id = starts[0]["id"]

    lines = []
    visited_for_loop_back = set()

    def traverse(block_id: str, indent: int, loop_end_id: Optional[str] = None):
        if block_id is None:
            return

        block = block_map.get(block_id)
        if not block:
            return

        btype = block["type"]
        content = block.get("content", "").strip()
        prefix = "  " * indent

        if btype == "START":
            lines.append("START")
            nexts = out_edges.get(block_id, [])
            if nexts:
                traverse(nexts[0][0], indent, loop_end_id)

        elif btype == "STOP":
            lines.append("STOP")

        elif btype == "OPERATION":
            lines.append(f"{prefix}{content if content else 'operacja'}")
            nexts = out_edges.get(block_id, [])
            if nexts:
                traverse(nexts[0][0], indent, loop_end_id)

        elif btype == "IO":
            lines.append(f"{prefix}{content if content else 'wejście/wyjście'}")
            nexts = out_edges.get(block_id, [])
            if nexts:
                traverse(nexts[0][0], indent, loop_end_id)

        elif btype == "CONDITION":
            lines.append(f"{prefix}jeśli {content if content else 'warunek'} wtedy")
            nexts = out_edges.get(block_id, [])
            tak_next = next((t for (t, l) in nexts if l.upper() == "TAK"), None)
            nie_next = next((t for (t, l) in nexts if l.upper() == "NIE"), None)

            # Find convergence point (where both branches meet)
            convergence = _find_convergence(tak_next, nie_next, block_map, out_edges)

            if tak_next and tak_next != convergence:
                traverse_until(tak_next, indent + 1, convergence, loop_end_id)

            if nie_next and nie_next != convergence:
                lines.append(f"{prefix}w przeciwnym razie")
                traverse_until(nie_next, indent + 1, convergence, loop_end_id)

            lines.append(f"{prefix}koniec jeśli")

            if convergence:
                traverse(convergence, indent, loop_end_id)

        elif btype == "WHILE":
            lines.append(f"{prefix}dopóki {content if content else 'warunek'} wykonuj")
            nexts = out_edges.get(block_id, [])
            tak_next = next((t for (t, l) in nexts if l.upper() == "TAK"), None)
            nie_next = next((t for (t, l) in nexts if l.upper() == "NIE"), None)

            if tak_next:
                traverse_until(tak_next, indent + 1, block_id, loop_end_id)

            lines.append(f"{prefix}koniec dopóki")

            if nie_next:
                traverse(nie_next, indent, loop_end_id)

        elif btype == "FOR":
            lines.append(f"{prefix}dla {content if content else 'i := 1 do n'} wykonuj")
            nexts = out_edges.get(block_id, [])
            tak_next = next((t for (t, l) in nexts if l.upper() == "TAK"), None)
            nie_next = next((t for (t, l) in nexts if l.upper() == "NIE"), None)

            if tak_next:
                traverse_until(tak_next, indent + 1, block_id, loop_end_id)

            lines.append(f"{prefix}koniec dla")

            if nie_next:
                traverse(nie_next, indent, loop_end_id)

    def traverse_until(block_id: str, indent: int, stop_at: Optional[str], loop_end_id: Optional[str]):
        """Traverse blocks until we hit stop_at block."""
        visited = set()
        current = block_id
        while current and current != stop_at:
            if current in visited:
                break
            visited.add(current)

            block = block_map.get(current)
            if not block:
                break

            btype = block["type"]
            content = block.get("content", "").strip()
            prefix = "  " * indent

            if btype == "STOP":
                lines.append("STOP")
                break
            elif btype == "OPERATION":
                lines.append(f"{prefix}{content if content else 'operacja'}")
                nexts = out_edges.get(current, [])
                current = nexts[0][0] if nexts else None
            elif btype == "IO":
                lines.append(f"{prefix}{content if content else 'wejście/wyjście'}")
                nexts = out_edges.get(current, [])
                current = nexts[0][0] if nexts else None
            elif btype == "CONDITION":
                lines.append(f"{prefix}jeśli {content if content else 'warunek'} wtedy")
                nexts = out_edges.get(current, [])
                tak_next = next((t for (t, l) in nexts if l.upper() == "TAK"), None)
                nie_next = next((t for (t, l) in nexts if l.upper() == "NIE"), None)

                convergence = _find_convergence(tak_next, nie_next, block_map, out_edges)
                actual_convergence = convergence if convergence != stop_at else stop_at

                if tak_next and tak_next != actual_convergence:
                    traverse_until(tak_next, indent + 1, actual_convergence, loop_end_id)
                if nie_next and nie_next != actual_convergence:
                    lines.append(f"{prefix}w przeciwnym razie")
                    traverse_until(nie_next, indent + 1, actual_convergence, loop_end_id)
                lines.append(f"{prefix}koniec jeśli")
                current = actual_convergence
            elif btype == "WHILE":
                lines.append(f"{prefix}dopóki {content if content else 'warunek'} wykonuj")
                nexts = out_edges.get(current, [])
                tak_next = next((t for (t, l) in nexts if l.upper() == "TAK"), None)
                nie_next = next((t for (t, l) in nexts if l.upper() == "NIE"), None)
                if tak_next:
                    traverse_until(tak_next, indent + 1, current, loop_end_id)
                lines.append(f"{prefix}koniec dopóki")
                current = nie_next
            elif btype == "FOR":
                lines.append(f"{prefix}dla {content if content else 'i := 1 do n'} wykonuj")
                nexts = out_edges.get(current, [])
                tak_next = next((t for (t, l) in nexts if l.upper() == "TAK"), None)
                nie_next = next((t for (t, l) in nexts if l.upper() == "NIE"), None)
                if tak_next:
                    traverse_until(tak_next, indent + 1, current, loop_end_id)
                lines.append(f"{prefix}koniec dla")
                current = nie_next
            else:
                nexts = out_edges.get(current, [])
                current = nexts[0][0] if nexts else None

    traverse(start_id, 0)
    return "\n".join(lines)


def _find_convergence(left: Optional[str], right: Optional[str], block_map: dict, out_edges: dict) -> Optional[str]:
    """Find the first common node after branching."""
    if not left or not right:
        return None

    def reachable(start: str) -> List[str]:
        """BFS order from start"""
        visited = []
        seen = set()
        stack = [start]
        while stack:
            node = stack.pop(0)
            if node in seen:
                continue
            seen.add(node)
            visited.append(node)
            for (nxt, _) in out_edges.get(node, []):
                stack.append(nxt)
        return visited

    left_reachable = reachable(left)
    right_set = set(reachable(right))

    for node in left_reachable:
        if node in right_set:
            return node
    return None
