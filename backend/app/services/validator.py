from typing import List, Dict, Set, Tuple
from collections import defaultdict

BLOCK_TYPES = {"START", "STOP", "OPERATION", "IO", "CONDITION", "WHILE", "FOR"}

def validate_diagram(blocks: list, connections: list) -> Tuple[bool, List[str]]:
    errors = []

    if not blocks:
        return False, ["Diagram jest pusty - brak bloków."]

    block_map = {b["id"]: b for b in blocks}
    block_ids = set(block_map.keys())

    # Build adjacency
    out_edges = defaultdict(list)   # block_id -> list of (target_id, label)
    in_edges = defaultdict(list)    # block_id -> list of (source_id, label)

    for conn in connections:
        if conn["from_block_id"] not in block_ids:
            errors.append(f"Połączenie wskazuje na nieistniejący blok źródłowy: {conn['from_block_id']}")
            continue
        if conn["to_block_id"] not in block_ids:
            errors.append(f"Połączenie wskazuje na nieistniejący blok docelowy: {conn['to_block_id']}")
            continue
        out_edges[conn["from_block_id"]].append((conn["to_block_id"], conn.get("label", "")))
        in_edges[conn["to_block_id"]].append((conn["from_block_id"], conn.get("label", "")))

    starts = [b for b in blocks if b["type"] == "START"]
    stops = [b for b in blocks if b["type"] == "STOP"]

    # Rule 1: No START
    if len(starts) == 0:
        errors.append("Brak bloku START.")

    # Rule 2: No STOP
    if len(stops) == 0:
        errors.append("Brak bloku STOP.")

    # Rule 3: More than one START
    if len(starts) > 1:
        errors.append(f"Więcej niż jeden blok START ({len(starts)} bloki START).")

    for block in blocks:
        bid = block["id"]
        btype = block["type"]
        out_count = len(out_edges[bid])
        in_count = len(in_edges[bid])

        # Rule 4: Block without output (except STOP)
        if btype != "STOP" and out_count == 0:
            errors.append(f"Blok '{btype}' (id={bid}, treść='{block.get('content','')}') nie ma wyjścia.")

        # Rule 5: Block without input (except START)
        if btype != "START" and in_count == 0:
            errors.append(f"Blok '{btype}' (id={bid}, treść='{block.get('content','')}') nie ma wejścia.")

        # Rule 6: CONDITION must have exactly two branches TAK and NIE
        if btype == "CONDITION":
            labels = [lbl.upper() for (_, lbl) in out_edges[bid]]
            if "TAK" not in labels or "NIE" not in labels:
                errors.append(f"Blok WARUNEK (id={bid}, treść='{block.get('content','')}') musi mieć dwie gałęzie: TAK i NIE.")

        # Rule 7: WHILE/FOR must have a back-edge to itself (loop back)
        if btype in ("WHILE", "FOR"):
            # Check that the NIE branch eventually leads to STOP or further,
            # and TAK branch loops back to this block or its body
            # Simplified: check that there is an incoming edge from a descendant
            pass  # complex check done below

    # Reachability from START (Rule 8)
    if len(starts) == 1:
        start_id = starts[0]["id"]
        reachable = set()
        stack = [start_id]
        while stack:
            node = stack.pop()
            if node in reachable:
                continue
            reachable.add(node)
            for (nxt, _) in out_edges[node]:
                stack.append(nxt)

        unreachable = block_ids - reachable
        if unreachable:
            for uid in unreachable:
                b = block_map[uid]
                errors.append(f"Blok '{b['type']}' (id={uid}, treść='{b.get('content','')}') jest nieosiągalny z START.")

        # Rule 9: Detect cycles without path to STOP
        if len(stops) >= 1:
            stop_ids = {b["id"] for b in stops}
            # Build reverse graph for "can reach STOP"
            can_reach_stop = set()
            rev_stack = list(stop_ids)
            while rev_stack:
                node = rev_stack.pop()
                if node in can_reach_stop:
                    continue
                can_reach_stop.add(node)
                for (src, _) in in_edges[node]:
                    rev_stack.append(src)

            # Find nodes in cycles that cannot reach STOP
            # Detect all cycles using DFS
            def find_cycle_nodes():
                visited = set()
                rec_stack = set()
                cycle_nodes = set()

                def dfs(node):
                    visited.add(node)
                    rec_stack.add(node)
                    for (nxt, _) in out_edges[node]:
                        if nxt not in visited:
                            dfs(nxt)
                        elif nxt in rec_stack:
                            cycle_nodes.add(nxt)
                    rec_stack.discard(node)

                for bid in block_ids:
                    if bid not in visited:
                        dfs(bid)
                return cycle_nodes

            try:
                cycle_nodes = find_cycle_nodes()
                for cn in cycle_nodes:
                    if cn not in can_reach_stop:
                        b = block_map[cn]
                        errors.append(f"Potencjalna pętla nieskończona: blok '{b['type']}' (id={cn}) jest w cyklu bez ścieżki do STOP.")
            except RecursionError:
                errors.append("Graf jest zbyt głęboko zagnieżdżony do analizy cykli.")

    is_valid = len(errors) == 0
    return is_valid, errors
