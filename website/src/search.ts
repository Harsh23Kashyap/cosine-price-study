// The released search, repeated in the browser: the fastest dumped configuration whose monthly cost fits.
// build/project_data.py runs the same rule and asserts it agrees with the sealed run for every region pair.
import type { StudyData } from "./data";

export type Config = [number, number, number, number, number, number, string]; // provider, vm, count, storage, cost, latency, design

export interface PriceData {
  providers: string[];
  vm_names: string[];
  rates_2021: number[];
  hours_per_month: number;
  material_threshold: number;
  budgets: number[];
  workloads: Record<string, { mix: Record<string, number>; rate_s15: number; configs: Config[] }>;
  regional: { multipliers: Record<string, number[]>; per_scenario_mean: Record<string, number> };
}

export interface Pick { index: number; provider: string; vm: string; count: number; design: string; cost: number; latency: number }
export interface Step { budget: number; base: Pick | null; next: Pick | null; baseAtNew: number | null; same: boolean; material: boolean }
export interface CaseResult { workload: string; scenario: string; steps: Step[]; pooled: number }

function costOf(d: PriceData, c: Config, mult: number[] | null): number {
  const m = mult ? mult[c[1]] : 1;
  return c[3] + c[2] * d.hours_per_month * d.rates_2021[c[1]] * m;
}

function select(d: PriceData, rows: Config[], mult: number[] | null, budget: number): number | null {
  let best: number | null = null;
  for (let i = 0; i < rows.length; i++) {
    const r = rows[i];
    if (costOf(d, r, mult) > budget) continue;
    if (best === null) { best = i; continue; }
    const b = rows[best];
    // ties: lower latency, then lower 2021 cost, then lower VM index, then lower count
    if (r[5] < b[5] || (r[5] === b[5] && (r[4] < b[4] || (r[4] === b[4] && (r[1] < b[1] || (r[1] === b[1] && r[2] < b[2])))))) best = i;
  }
  return best;
}

function pick(d: PriceData, rows: Config[], i: number | null, mult: number[] | null): Pick | null {
  if (i === null) return null;
  const r = rows[i];
  return { index: i, provider: d.providers[r[0]], vm: d.vm_names[r[1]], count: r[2], design: r[6], cost: costOf(d, r, mult), latency: r[5] };
}

function isMaterial(d: PriceData, rows: Config[], a: number | null, b: number | null): boolean {
  if (a === null || b === null || a === b) return false;
  const l0 = rows[a][5], l1 = rows[b][5];
  return l0 > 0 ? Math.abs(l1 - l0) / l0 > d.material_threshold : l1 > 0;
}

export function buildCase(data: PriceData & StudyData, workload: string, scenario: string): CaseResult {
  const mult = data.regional.multipliers[scenario];
  const stepsFor = (w: string) => {
    const rows = data.workloads[w].configs;
    return data.budgets.map((budget) => {
      const a = select(data, rows, null, budget);
      const b = select(data, rows, mult, budget);
      return { budget, base: pick(data, rows, a, null), next: pick(data, rows, b, mult),
               baseAtNew: a === null ? null : costOf(data, rows[a], mult), same: a !== null && a === b, material: isMaterial(data, rows, a, b) };
    });
  };
  let hits = 0, cells = 0;
  for (const w of Object.keys(data.workloads)) {
    for (const s of stepsFor(w)) { hits += s.material ? 1 : 0; cells += 1; }
  }
  return { workload, scenario, steps: stepsFor(workload), pooled: Math.round((hits / cells) * 1e6) / 1e6 };
}

export function splitScenario(name: string): [string, string] {
  const [aws, azure] = name.split("+");
  return [aws, azure];
}

const AZURE: Record<string, string> = { centralus: "Central US", eastus: "East US", eastus2: "East US 2", eastus3: "East US 3", northcentralus: "North Central US",
  southcentralus: "South Central US", westcentralus: "West Central US", westus: "West US", westus2: "West US 2", westus3: "West US 3" };

export function regionLabel(id: string): string {
  if (id.startsWith("aws-")) return id.slice(4);
  const key = id.replace(/^azure-/, "");
  return AZURE[key] ?? key;
}
