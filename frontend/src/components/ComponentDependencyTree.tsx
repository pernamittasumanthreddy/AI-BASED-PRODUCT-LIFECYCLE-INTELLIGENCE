import { AlertTriangle } from "lucide-react";

export interface DependencyNode {
  id: string;
  name: string;
  component_type: string;
  health_score: number;
  is_hazardous: boolean;
  status: string;
  dependents: DependencyNode[];
}

function NodeItem({ node }: { node: DependencyNode }) {
  return (
    <li className="space-y-2">
      <div className="flex items-center justify-between gap-3 px-4 py-2.5 rounded-2xl bg-[#FCF9F4] dark:bg-[#0D1612] border border-[#1B3B2B]/15 dark:border-[#E4DAC7]/15">
        <div>
          <p className="text-sm font-medium text-[#11241B] dark:text-[#F7F3EC]">{node.name}</p>
          <p className="font-mono text-[10px] text-[#5C7365] dark:text-[#A8B8AC]">
            {node.component_type} · Health {Math.round(node.health_score)}/100
          </p>
        </div>
        <div className="flex items-center gap-2">
          {node.is_hazardous && (
            <span className="editorial-badge bg-[#FCE2E0] text-[#91221A] text-[10px]">
              <AlertTriangle className="w-3 h-3" /> Hazardous
            </span>
          )}
          <span className="font-mono text-[10px] uppercase text-[#5C7365]">{node.status}</span>
        </div>
      </div>
      {node.dependents?.length > 0 && (
        <ul className="pl-6 border-l-2 border-copper-400/40 space-y-2">
          {node.dependents.map((child) => (
            <NodeItem key={child.id} node={child} />
          ))}
        </ul>
      )}
    </li>
  );
}

export function ComponentDependencyTree({ tree }: { tree: DependencyNode[] }) {
  if (!tree.length) {
    return <p className="text-xs text-[#5C7365]">No component dependencies mapped yet.</p>;
  }
  return (
    <ul className="space-y-3">
      {tree.map((root) => (
        <NodeItem key={root.id} node={root} />
      ))}
    </ul>
  );
}
