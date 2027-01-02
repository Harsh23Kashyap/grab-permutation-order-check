import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Method = "rr" | "grab" | "so";
interface Seed {
  seed: number;
  D: number;
  train_loss: Record<Method, number>;
  test_acc: Record<Method, number>;
  max_prefix_norm: Record<Method, number>;
}
interface Primary { mean_D: number; ci95: [number, number]; seeds_D_positive: number; sign_test_p_two_sided: number }
type Data = StudyData & { seeds: Seed[]; primary: Primary; n_seeds: number };

const NAMES: Record<Method, string> = { rr: "Random reshuffling", grab: "GraB", so: "Shuffle once" };
const PREF_KEY = "study-051-bench";
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const f4 = (x: number) => x.toFixed(4);
const f1 = (x: number) => x.toFixed(1);
const pct = (x: number) => (x * 100).toFixed(2) + "%";

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

// The walk ledger: largest prefix-sum norm per method, bars from zero on a scale shared by every seed.
function ledger(host: HTMLElement, s: Seed, methods: Method[], scaleMax: number): void {
  host.replaceChildren();
  const list = el("div", undefined, "ledger-rows");
  for (const m of methods) {
    const row = el("div", undefined, "ledger-row");
    row.append(el("span", NAMES[m], "ledger-name"));
    const track = el("span", undefined, "ledger-track");
    const bar = el("span", undefined, `ledger-bar bar-${m}`);
    bar.style.width = `${(100 * s.max_prefix_norm[m]) / scaleMax}%`;
    track.append(bar);
    row.append(track, el("span", f1(s.max_prefix_norm[m]), "ledger-value num"));
    list.append(row);
  }
  host.append(list);
}

function render(raw: StudyData): void {
  const data = raw as Data;
  const seeds = data.seeds;
  const scaleMax = Math.max(...seeds.flatMap((s) => [s.max_prefix_norm.rr, s.max_prefix_norm.so, s.max_prefix_norm.grab]));
  const p = data.primary;

  document.querySelector("#lead-finding")!.textContent =
    `GraB's training loss was lower than random reshuffling's on ${p.seeds_D_positive} of ${data.n_seeds} sealed seeds; mean gap ${f4(p.mean_D)}, 95% interval ${f4(p.ci95[0])} to ${f4(p.ci95[1])}.`;

  const saved = seeds[0];
  document.querySelector("#ledger-title")!.textContent = `seed ${saved.seed}, largest prefix-sum norm of centered gradients in epoch 10`;
  ledger(document.querySelector("#ledger")!, saved, ["rr", "so", "grab"], scaleMax);
  document.querySelector("#ledger-note")!.textContent =
    `A shorter bar means every prefix of the epoch stayed closer to the full gradient. Training loss at epoch 10 for this seed: GraB ${f4(saved.train_loss.grab)}, random reshuffling ${f4(saved.train_loss.rr)}.`;

  const prefs = readPrefs(PREF_KEY, { seed: saved.seed, compare: "rr" as Method });
  let current = seeds.find((s) => s.seed === prefs.seed) ?? saved;
  let compare: Method = prefs.compare === "so" ? "so" : "rr";

  const list = document.querySelector<HTMLElement>("#seed-list")!;
  const buttons = seeds.map((s) => {
    const b = el("button", `Seed ${s.seed}`, "button seed");
    b.type = "button";
    b.dataset.seed = String(s.seed);
    b.addEventListener("click", () => { playback.pause(); select(s); });
    list.append(b);
    return b;
  });
  const compareButtons = [...document.querySelectorAll<HTMLButtonElement>("[data-compare]")];
  compareButtons.forEach((b) => b.addEventListener("click", () => { compare = b.dataset.compare as Method; update(); }));

  function select(s: Seed): void { current = s; update(); }

  function update(): void {
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === current.seed)));
    compareButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.compare === compare)));
    writePrefs(PREF_KEY, { seed: current.seed, compare });
    document.querySelector("#sheet-title")!.textContent = `Evidence for seed ${current.seed}, epoch 10`;
    const table = el("table");
    const head = el("tr");
    ["Measure", "GraB", NAMES[compare], "GraB minus other"].forEach((h) => { const th = el("th", h); th.scope = "col"; head.append(th); });
    table.append(el("thead"), el("tbody"));
    table.tHead!.append(head);
    const rows: [string, number, number, (x: number) => string][] = [
      ["Training loss", current.train_loss.grab, current.train_loss[compare], f4],
      ["Test accuracy", current.test_acc.grab, current.test_acc[compare], pct],
      ["Largest prefix-sum norm", current.max_prefix_norm.grab, current.max_prefix_norm[compare], f1],
    ];
    for (const [label, g, o, fmt] of rows) {
      const tr = el("tr");
      const th = el("th", label); th.scope = "row";
      const diff = g - o;
      tr.append(th, el("td", fmt(g), "num"), el("td", fmt(o), "num"), el("td", (diff >= 0 ? "+" : "") + fmt(diff).replace("%", " pts"), "num"));
      table.tBodies[0].append(tr);
    }
    document.querySelector("#sheet")!.replaceChildren(table);
    const lower = current.train_loss.grab < current.train_loss[compare];
    document.querySelector("#verdict")!.textContent = lower
      ? `GraB's training loss is lower than ${NAMES[compare].toLowerCase()}'s on seed ${current.seed}.`
      : `GraB's training loss is not lower than ${NAMES[compare].toLowerCase()}'s on seed ${current.seed}.`;
    ledger(document.querySelector("#sheet-ledger")!, current, [compare, "grab"], scaleMax);
    drawChart();
  }

  const compactGap = matchMedia("(max-width: 740px)");
  compactGap.onchange = drawChart;
  function drawChart(): void {
    const host = document.querySelector<HTMLElement>("#chart")!;
    const compact = compactGap.matches;
    const rowH = compact ? 30 : 24, top = 12, W = compact ? 260 : 640;
    const padL = compact ? 84 : 88, padR = 24;
    const H = top + rowH * seeds.length + 36;
    const hi = Math.max(...seeds.map((s) => s.D)) * 1.1;
    const x = (v: number) => padL + (v / hi) * (W - padL - padR);
    const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, class: compact ? "compact-gap" : "", role: "img", "aria-label": `Gap D for ${seeds.length} seeds; mean ${f4(p.mean_D)}, interval ${f4(p.ci95[0])} to ${f4(p.ci95[1])}; every dot is above zero` });
    const bottom = top + rowH * seeds.length;
    root.append(svg("rect", { x: x(p.ci95[0]), y: top - 4, width: x(p.ci95[1]) - x(p.ci95[0]), height: bottom - top + 8, class: "ci" }));
    root.append(svg("line", { x1: x(0), x2: x(0), y1: top - 4, y2: bottom + 4, class: "zero" }));
    root.append(svg("line", { x1: x(p.mean_D), x2: x(p.mean_D), y1: top - 4, y2: bottom + 4, class: "mean" }));
    seeds.forEach((s, i) => {
      const y = top + rowH * i + rowH / 2;
      const on = s.seed === current.seed;
      const name = svg("text", { x: 0, y: y + 4, class: on ? "axis on" : "axis" }); name.textContent = `seed ${s.seed}`; root.append(name);
      root.append(svg("line", { x1: x(0), x2: x(s.D), y1: y, y2: y, class: "stem" }));
      const c = svg("circle", { cx: x(s.D), cy: y, r: on ? 6 : 4, class: on ? "dot on" : "dot" });
      const t = document.createElementNS(SVG, "title"); t.textContent = `Seed ${s.seed}: D = ${f4(s.D)}`; c.append(t);
      root.append(c);
    });
    const label = (v: number, txt: string, anchor: string) => { const t = svg("text", { x: x(v), y: bottom + 24, "text-anchor": anchor, class: "axis" }); t.textContent = txt; root.append(t); };
    label(0, "0", "middle");
    if (!compact) label(p.mean_D, `mean ${f4(p.mean_D)}`, "middle");
    const wrap = el("div", undefined, "scroll-region");
    wrap.setAttribute("role", "region"); wrap.setAttribute("aria-label", "Gap chart"); wrap.tabIndex = 0;
    wrap.append(root);
    const legend = el("p", `Dots: the ${seeds.length} seeds, the chosen seed larger. Band: 95% interval ${f4(p.ci95[0])} to ${f4(p.ci95[1])}. Mean: ${f4(p.mean_D)}. Line at zero: no gap. Chosen seed ${current.seed}: D = ${f4(current.D)}.`, "note");
    host.replaceChildren(wrap, legend);
  }

  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(seeds.length, 1200, (i) => select(seeds[i]), (s) => { playState.textContent = s; });
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const syncMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { playback.reset(); playback.play(); });
  pause.addEventListener("click", () => playback.pause());

  document.querySelector("#export")!.addEventListener("click", () => {
    downloadJson(`grab-seed-${current.seed}-vs-${compare}.json`, {
      setting: "MNIST logistic regression, epoch 10, NumPy reimplementation",
      seed: current.seed,
      methods: ["grab", compare],
      train_loss: { grab: current.train_loss.grab, [compare]: current.train_loss[compare] },
      test_acc: { grab: current.test_acc.grab, [compare]: current.test_acc[compare] },
      max_prefix_norm: { grab: current.max_prefix_norm.grab, [compare]: current.max_prefix_norm[compare] },
      grab_loss_lower: current.train_loss.grab < current.train_loss[compare],
    }, data, compare === "rr" ? ["C1", "C3", "C4"] : ["C5"]);
  });

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray((data as Data).seeds) || !(data as Data).primary) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
