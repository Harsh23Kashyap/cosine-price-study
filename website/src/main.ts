import "@fontsource-variable/suse";
import "@fontsource-variable/jetbrains-mono";
import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { buildCase, regionLabel, splitScenario, type CaseResult, type Pick, type PriceData } from "./search";

const PREFS_KEY = "cosine-price-study:prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

interface Prefs { workload: string; budget: number; aws: string; azure: string }
const fallback: Prefs = { workload: "A", budget: 20000, aws: "aws-us-west-1", azure: "azure-eastus" };

const money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
const pct = (x: number) => `${(x * 100).toFixed(1)}%`;
const kLabel = (b: number) => `$${Math.round(b / 1000)}K`;
const LETTER: Record<string, string> = { LSM: "M", "B-tree": "B", LSH: "H" };
const MIX_NAMES: Record<string, string> = { lookup: "lookups", insert: "inserts", rmw: "read-modify-writes", blind_update: "blind updates", range: "range reads", empty_range: "empty range reads" };

let data: PriceData & StudyData;
let state: Prefs = { ...fallback };
let current: CaseResult | null = null;
let selected = 0;
let player: Playback | null = null;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function mixLine(w: string): string {
  const mix = data.workloads[w].mix as Record<string, number>;
  const parts = Object.entries(MIX_NAMES).filter(([k]) => mix[k] > 0).map(([k, name]) => `${mix[k]}% ${name}`);
  return `Workload ${w}: ${parts.join(", ")}${mix.skew ? ", skewed keys" : ", uniform keys"}.`;
}

function pickBody(card: HTMLElement, title: string, basis: string, pick: Pick | null, extra: [string, string][]): void {
  card.replaceChildren();
  card.append(el("h3", "pick__title", title), el("p", "pick__basis t-small muted", basis));
  if (!pick) {
    card.append(el("p", "pick__none", "No configuration fits this budget."));
    return;
  }
  const head = el("p", "pick__vm");
  head.append(document.createTextNode(`${pick.count} x `), el("code", undefined, pick.vm), document.createTextNode(` on ${pick.provider}`));
  const cls = el("p", "pick__class");
  const sw = el("span", "cw__swatch");
  sw.dataset.class = pick.design;
  cls.append(sw, document.createTextNode(`${pick.design} design`));
  const dl = el("dl", "pair-list pick__facts");
  for (const [k, v] of [["Monthly cost", `${money.format(pick.cost)} of ${money.format(state.budget)}`] as [string, string], ...extra]) {
    dl.append(el("dt", undefined, k), el("dd", undefined, v));
  }
  card.append(head, cls, dl);
}

function renderCards(): void {
  if (!current) return;
  const step = current.steps[selected];
  const [aws, azure] = [regionLabel(state.aws), regionLabel(state.azure)];
  pickBody(document.querySelector("#pick-2021")!, "Pick at the code's 2021 rates", "As the released VM_library.c prices it", step.base, []);
  const extra: [string, string][] = [];
  if (step.base && step.next) {
    const d = (step.next.latency - step.base.latency) / step.base.latency;
    extra.push(["Modelled latency", step.same ? "Same configuration" : `${d <= 0 ? "" : "+"}${pct(d)} against the 2021 pick`]);
  }
  if (step.baseAtNew !== null) extra.push(["The 2021 pick at these rates", `${money.format(step.baseAtNew)}${step.baseAtNew > state.budget ? `, ${pct(step.baseAtNew / state.budget - 1)} over budget` : ", still fits"}`]);
  pickBody(document.querySelector("#pick-2026")!, "Pick using saved 2026 regional ratios", `Code rates x 2026 regional ratios: AWS ${aws}, Azure ${azure}`, step.next, extra);
  renderPreview();
  const verdict = document.querySelector<HTMLElement>("#verdict")!;
  verdict.dataset.state = step.material ? "changed" : step.same ? "same" : "minor";
  verdict.textContent = step.material
    ? `Material change at ${kLabel(state.budget)}: a new pick, over 5% away in modelled latency.`
    : step.same
      ? `No change at ${kLabel(state.budget)}: the same pick.`
      : `Minor change at ${kLabel(state.budget)}: a new pick within 5% in modelled latency.`;
}

function cell(step: CaseResult["steps"][number], i: number, row: "base" | "next"): HTMLLIElement {
  const li = el("li");
  const pick = row === "base" ? step.base : step.next;
  const b = el("button", "rb__cell");
  b.type = "button";
  b.dataset.class = pick ? pick.design : "none";
  b.textContent = pick ? LETTER[pick.design] : "-";
  if (row === "next" && step.material) b.dataset.changed = "";
  b.setAttribute("aria-pressed", i === selected ? "true" : "false");
  b.tabIndex = i === selected ? 0 : -1;
  b.addEventListener("keydown", (e) => {
    const last = data.budgets.length - 1;
    const to = e.key === "ArrowRight" ? Math.min(last, i + 1) : e.key === "ArrowLeft" ? Math.max(0, i - 1) : e.key === "Home" ? 0 : e.key === "End" ? last : -1;
    if (to < 0) return;
    e.preventDefault();
    player?.pause();
    select(to, row);
  });
  const what = pick ? `${pick.design}, ${pick.count} x ${pick.vm} on ${pick.provider}` : "nothing fits";
  b.setAttribute("aria-label", `${kLabel(step.budget)} at ${row === "base" ? "2021" : "2026"} rates: ${what}${row === "next" && step.material ? ", material change" : ""}`);
  b.addEventListener("click", () => { player?.pause(); select(i, row); });
  li.append(b);
  return li;
}

function renderRibbons(): void {
  if (!current) return;
  const r21 = document.querySelector<HTMLOListElement>("#rb-2021")!;
  const r26 = document.querySelector<HTMLOListElement>("#rb-2026")!;
  r21.replaceChildren(...current.steps.map((s, i) => cell(s, i, "base")));
  r26.replaceChildren(...current.steps.map((s, i) => cell(s, i, "next")));
  const n = current.steps.filter((s) => s.material).length;
  const sealed = data.regional.per_scenario_mean[current.scenario];
  const pooled = current.pooled;
  const agree = Math.abs(pooled - sealed) < 1e-6 ? "the same rate the sealed run recorded" : "which differs from the sealed run";
  document.querySelector("#ribbon-count")!.textContent =
    `Workload ${state.workload}: ${n} of ${current.steps.length} budget steps change materially at this region pair. Across all ${Object.keys(data.workloads).length} workloads: ${pct(pooled)} of cells, ${agree}.`;
}

function select(i: number, focusRow: "base" | "next" | null = null): void {
  selected = i;
  state.budget = data.budgets[i];
  document.querySelector<HTMLSelectElement>("#budget")!.value = String(state.budget);
  renderCards();
  renderRibbons();
  if (focusRow) document.querySelector<HTMLButtonElement>(`#${focusRow === "base" ? "rb-2021" : "rb-2026"} li:nth-child(${i + 1}) button`)?.focus();
  writePrefs(PREFS_KEY, state);
}

function recompute(): void {
  player?.pause();
  const scenario = `${state.aws}+${state.azure}`;
  current = buildCase(data, state.workload, scenario);
  selected = Math.max(0, data.budgets.indexOf(state.budget));
  document.querySelector("#mix")!.textContent = mixLine(state.workload);
  document.querySelector("#rb-2026-label")!.textContent = "2026 rates";
  renderCards();
  renderRibbons();
  writePrefs(PREFS_KEY, state);
}

function option(value: string, label: string): HTMLOptionElement {
  const o = el("option", undefined, label);
  o.value = value;
  return o;
}

function buildControls(): void {
  const opts = document.querySelector<HTMLElement>("#workload-opts")!;
  opts.replaceChildren();
  for (const w of Object.keys(data.workloads)) {
    const label = el("label", "seg__opt");
    const input = el("input");
    input.type = "radio";
    input.name = "workload";
    input.value = w;
    input.checked = w === state.workload;
    input.addEventListener("change", () => { state.workload = w; recompute(); });
    label.append(input, el("span", undefined, w));
    opts.append(label);
  }
  const budget = document.querySelector<HTMLSelectElement>("#budget")!;
  budget.replaceChildren(...data.budgets.map((b) => option(String(b), `${money.format(b)} a month`)));
  budget.value = String(state.budget);
  budget.onchange = () => { player?.pause(); select(data.budgets.indexOf(Number(budget.value))); };
  const pairs = Object.keys(data.regional.multipliers).map(splitScenario);
  const awsSel = document.querySelector<HTMLSelectElement>("#aws-region")!;
  const azSel = document.querySelector<HTMLSelectElement>("#azure-region")!;
  awsSel.replaceChildren(...[...new Set(pairs.map((p) => p[0]))].map((r) => option(r, regionLabel(r))));
  azSel.replaceChildren(...[...new Set(pairs.map((p) => p[1]))].map((r) => option(r, regionLabel(r))));
  awsSel.value = state.aws;
  azSel.value = state.azure;
  awsSel.onchange = () => { state.aws = awsSel.value; recompute(); };
  azSel.onchange = () => { state.azure = azSel.value; recompute(); };
}

function setPlayState(s: "playing" | "paused" | "done" | "stopped"): void {
  const btn = document.querySelector<HTMLButtonElement>("#play")!;
  const label = document.querySelector<HTMLElement>("#playstate")!;
  btn.textContent = s === "playing" ? "Pause the steps" : s === "done" ? "Replay the budget steps" : "Step through budgets";
  btn.setAttribute("aria-pressed", s === "playing" ? "true" : "false");
  label.textContent = `Playback ${s}`;
}

const strip = (p: Pick | null) => p && { provider: p.provider, vm: p.vm, count: p.count, design: p.design, monthly_cost_usd: p.cost, modelled_latency: p.latency };

function renderPreview(): void {
  if (!current) return;
  const step = current.steps[selected];
  const line = (p: Pick | null) => (p ? `${p.count} x ${p.vm} on ${p.provider}, ${p.design}, ${money.format(p.cost)}` : "nothing fits");
  const rows: [string, string][] = [
    ["Case", `Workload ${state.workload}, ${money.format(state.budget)} a month`],
    ["Region pair", `AWS ${regionLabel(state.aws)}, Azure ${regionLabel(state.azure)}`],
    ["2021 pick", line(step.base)],
    ["2026 pick", line(step.next)],
    ["Material change", step.material ? "yes" : "no"],
    ["Data hash", `${data.data_sha256.slice(0, 12)}...`],
  ];
  const dl = document.querySelector("#export-preview")!;
  dl.replaceChildren(...rows.flatMap(([k, v]) => [el("dt", undefined, k), el("dd", undefined, v)]));
}

function exportCase(): void {
  if (!current) return;
  const step = current.steps[selected];
  downloadJson(`cosine-comparison-${state.workload}-${state.budget}-${current.scenario}.json`, {
    case: { workload: state.workload, budget_usd: state.budget, scenario: current.scenario },
    multipliers: data.regional.multipliers[current.scenario],
    pick_2021: strip(step.base),
    pick_2026: strip(step.next),
    pick_2021_cost_at_2026_usd: step.baseAtNew,
    material_change: step.material,
    same_configuration: step.same,
    workload_material_steps: current.steps.filter((s) => s.material).length,
    scenario_pooled_rate: current.pooled,
  }, data, ["C2", "C13"]);
}

function render(d: StudyData): void {
  data = d as PriceData & StudyData;
  const saved = readPrefs<Prefs>(PREFS_KEY, fallback);
  const valid = data.workloads[saved.workload] && data.budgets.includes(saved.budget) && data.regional.multipliers[`${saved.aws}+${saved.azure}`];
  state = valid ? { workload: saved.workload, budget: saved.budget, aws: saved.aws, azure: saved.azure } : { ...fallback };
  buildControls();
  recompute();
  if (!player) {
    player = new Playback(data.budgets.length, 900, (i) => select(i), (s) => setPlayState(s));
    const play = document.querySelector<HTMLButtonElement>("#play")!;
    play.addEventListener("click", () => {
      if (play.getAttribute("aria-pressed") === "true") player!.pause();
      else { player!.jump(selected >= data.budgets.length - 1 ? 0 : selected); player!.play(); }
    });
    document.querySelector("#export")!.addEventListener("click", exportCase);
  }
  const hidePlay = () => { if (reducedMotion.matches) player?.pause(); document.querySelector<HTMLElement>("#play")!.hidden = reducedMotion.matches; document.querySelector<HTMLElement>("#playstate")!.hidden = reducedMotion.matches; };
  hidePlay();
  reducedMotion.addEventListener?.("change", hidePlay);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the saved configurations";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    for (const id of ["#export", "#play"]) document.querySelector<HTMLButtonElement>(id)!.disabled = false;
    status.setAttribute("aria-busy", "false");
    status.textContent = `Loaded: ${Object.keys(data.workloads).length} workloads, ${Object.keys(data.regional.multipliers).length} region pairs.`;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    app.hidden = true;
    errorBox.hidden = false;
    for (const id of ["#export", "#play"]) document.querySelector<HTMLButtonElement>(id)!.disabled = true;
    document.querySelector("#ribbon-count")!.textContent = "The saved configurations did not load, so the ribbon is empty; use Retry loading above.";
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
// The saved configurations sit below the first screen: fetch them shortly after the hero has finished entering
// (3 s at most), or at once when the explorer comes near the screen, so they never hold up the hero.
let started = false;
const startOnce = () => { if (!started) { started = true; void start(); } };
const hero = document.querySelector(".hero");
if (!hero || hero.classList.contains("is-entered")) startOnce();
else {
  new MutationObserver((_, obs) => { if (hero.classList.contains("is-entered")) { obs.disconnect(); window.setTimeout(startOnce, 600); } }).observe(hero, { attributes: true, attributeFilter: ["class"] });
  window.setTimeout(startOnce, 3000);
}
const near = new IntersectionObserver((entries) => { if (entries.some((e) => e.isIntersecting)) { near.disconnect(); startOnce(); } }, { rootMargin: "100% 0px" });
near.observe(document.querySelector("#explorer")!);
