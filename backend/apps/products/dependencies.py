"""Cycle-safe builder for hierarchical product component dependency trees."""


def build_dependency_tree(components) -> list[dict]:
    items = list(components)
    by_id = {}
    children_map: dict[str, list[str]] = {}
    roots = []

    for c in items:
        cid = str(c.id)
        by_id[cid] = {
            "id": cid,
            "name": c.name,
            "component_type": c.component_type,
            "part_number": c.part_number,
            "health_score": float(c.health_score),
            "is_hazardous": bool(c.is_hazardous),
            "status": c.status,
            "replacement_cost_usd": float(c.replacement_cost_usd),
            "dependents": [],
        }
        if c.depends_on_id:
            children_map.setdefault(str(c.depends_on_id), []).append(cid)
        else:
            roots.append(cid)

    def attach(node_id: str, visited: set[str]) -> dict:
        node = dict(by_id[node_id])
        node["dependents"] = [
            attach(child_id, visited | {node_id})
            for child_id in children_map.get(node_id, [])
            if child_id in by_id and child_id not in visited
        ]
        return node

    return [attach(rid, set()) for rid in roots]
