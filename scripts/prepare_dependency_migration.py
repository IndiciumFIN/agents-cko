"""N04: reversible review waves from native FK metadata; no executable DDL."""
import re

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def dependency_plan(native, entities):
    graph={table:set() for table in native}
    external=[]
    edges=[]
    for table,row in sorted(native.items()):
        for c in row["constraints"]:
            if c["kind"]!="f":
                continue
            match=re.search(r"\bREFERENCES\s+([a-z_][a-z_0-9]*(?:\.[a-z_][a-z_0-9]*)?)\s*\(",c["definition"])
            require(match is not None,"unparsed FK: "+table)
            target=match[1]
            if "." not in target:
                target=table.split(".")[0]+"."+target
            edges.append({"from":table,"to":target,"definition":c["definition"]})
            if target in graph:
                graph[table].add(target)
            else:
                external.append({"from":table,"to":target})
    def reachable(start):
        seen=set()
        pending=[start]
        while pending:
            node=pending.pop()
            if node not in seen:
                seen.add(node)
                pending.extend(graph[node]-seen)
        return seen
    reach={n:reachable(n) for n in graph}
    remaining=set(graph)
    groups=[]
    while remaining:
        start=min(remaining)
        group=sorted(n for n in reach[start] if start in reach[n])
        remaining.difference_update(group)
        groups.append(group)
    index={table:i for i,g in enumerate(groups) for table in g}
    deps={i:{index[d] for t in g for d in graph[t] if index[d]!=i} for i,g in enumerate(groups)}
    waves=[]
    done=set()
    while len(done)<len(groups):
        ready=sorted(i for i in deps if i not in done and deps[i]<=done)
        require(bool(ready),"component graph cycle")
        waves.append([{"tables":groups[i],"cycle_or_self_reference":len(groups[i])>1 or any(t in graph[t] for t in groups[i]),
                       "entity_refs":sorted(e for e,t in entities.items() if t in groups[i]),
                       "state":"HOLD","required":["approved_identity_and_types","approved_data_backfill",
                       "backup_and_restore_evidence","independent_migration_approval"]} for i in ready])
        done.update(ready)
    flat=[t for wave in waves for group in wave for t in group["tables"]]
    require(len(flat)==len(set(flat))==len(native),"wave population drift")
    return {"scope":"DEPENDENCY_REVIEW_NOT_EXECUTABLE_DDL","tables":len(native),"edges":edges,
            "external_dependencies":external,"forward_review_waves":waves,
            "reverse_review_waves":list(reversed(waves)),
            "cycle_groups":sum(g["cycle_or_self_reference"] for w in waves for g in w),
            "migration_state":"HOLD","executable_ddl":False,"production_authorized":False,
            "rollback_state":"HOLD_RESTORE_REHEARSAL_REQUIRED"}
