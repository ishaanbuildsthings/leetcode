"use client";

import {
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  costValue,
  formatCost,
  formatMemoryOf,
  memoryValue,
  TEMPLATE_LANG_LABELS,
  type MemoryBreakdown,
  type PickerOp,
  type PickerOpGroup,
  type PickerTemplate,
  type TemplateLang,
  type TierKind,
  tierOps,
  type Usage,
  type UsageParam,
} from "@/lib/template-picker";
import { type PrintOp, readMainClass, readPrintOps, readUsage } from "@/lib/template-usage";

// The picker pages, shown as tabs above each one.
const PICKER_PAGES = [
  { href: "/templates/range-queries", label: "Range queries" },
  { href: "/templates/range-queries-2d", label: "2D range queries" },
  { href: "/templates/sets", label: "Sets" },
  { href: "/templates/union-find", label: "Union find" },
  { href: "/templates/strings", label: "Strings" },
  { href: "/templates/tree-queries", label: "Tree queries" },
  { href: "/templates/trees", label: "Tree helpers" },
  { href: "/templates/graphs", label: "Graphs" },
  { href: "/templates/matrices", label: "Matrices" },
  { href: "/templates/math", label: "Math & Combinatorics" },
  { href: "/templates/primes", label: "Primes" },
  { href: "/templates/bitset", label: "Bit ops & Bitset" },
  { href: "/templates/geometry", label: "Geometry" },
  { href: "/templates/misc", label: "Misc." },
  { href: "/templates/golden-references", label: "Golden References" },
  { href: "/templates/visualizer", label: "Graph visualizer" },
  { href: "/templates/seg-viz", label: "Generic seg tree visualizer" },
  { href: "/templates/tracer", label: "DP debugger" },
  { href: "/templates/test-generator", label: "Test generator & shrinker" },
  { href: "/templates/strip", label: "Strip prints/debugs" },
  // (another site, opened in a new tab)
  { href: "https://yokoyama-midori.github.io/competitive-transpiler/", label: "Python transpiler" },
];

// the picker tabs, with the page's controls (children) at the right end of the same row
export function PickerTabs({ children }: { children?: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <nav
      className="mb-4 flex flex-wrap items-center gap-1 border-b border-border text-sm font-medium"
      aria-label="Template pickers"
    >
      {PICKER_PAGES.map((p) => {
        // (the 3D range queries live inside the 2D tab: a 2D / 3D switch on that page)
        const active = pathname === p.href || (p.href === "/templates/range-queries-2d" && pathname === "/templates/range-queries-3d");
        if (p.href.startsWith("http"))
          return (
            <a
              key={p.href}
              href={p.href}
              target="_blank"
              rel="noopener noreferrer"
              className="-mb-px border-b-2 border-transparent px-3 py-2 text-muted-foreground transition-colors hover:text-foreground"
            >
              {p.label}
            </a>
          );
        return (
          <Link
            key={p.href}
            href={p.href}
            aria-current={active ? "page" : undefined}
            className={`-mb-px border-b-2 px-3 py-2 transition-colors ${
              active
                ? "border-primary text-foreground"
                : "border-transparent text-muted-foreground hover:text-foreground"
            }`}
          >
            {p.label}
          </Link>
        );
      })}
      {children && (
        <div className="ml-auto flex flex-wrap items-center gap-2 pb-1">{children}</div>
      )}
    </nav>
  );
}

// The tabbed layout (catalog.pane): a frozen left column of groups, the other groups in tabs to its right. Each tab
// says how many of its ops are picked, and while searching how many match
function OpPane({
  pane,
  opGroups,
  renderGroup,
  active,
  query,
}: {
  pane: NonNullable<PickerCatalog<PickerTemplate>["pane"]>;
  opGroups: PickerOpGroup[];
  renderGroup: (group: PickerOpGroup) => React.ReactNode;
  active: ReadonlySet<string>;
  query: string;
}) {
  const [tab, setTab] = useState(pane.tabs[0].id);
  const byId = new Map(opGroups.map((g) => [g.id, g]));
  const groupsOf = (ids: string[]) => ids.flatMap((id) => byId.get(id) ?? []);
  const q = query.trim().toLowerCase();
  const current = pane.tabs.find((t) => t.id === tab) ?? pane.tabs[0];
  return (
    <div className="grid items-start gap-3 xl:grid-cols-3">
      <div>{groupsOf(pane.fixed).map(renderGroup)}</div>
      <div className="xl:col-span-2">
        <div role="tablist" className="mb-3 flex gap-1 border-b border-border">
          {pane.tabs.map((t) => {
            const ops = groupsOf(t.groups).flatMap((g) => g.tiers.flatMap(tierOps));
            const picked = ops.filter((o) => active.has(o.id)).length;
            const matches = q ? ops.filter((o) => `${o.signature} ${o.description}`.toLowerCase().includes(q)).length : null;
            const on = t.id === current.id;
            return (
              <button
                key={t.id}
                type="button"
                role="tab"
                aria-selected={on}
                onClick={() => setTab(t.id)}
                className={`-mb-px flex items-center gap-1.5 border-b-2 px-3 py-1.5 text-sm font-medium transition-colors ${
                  on ? "border-primary text-foreground" : "border-transparent text-muted-foreground hover:text-foreground"
                }`}
              >
                {t.label}
                {picked > 0 && (
                  <span className="rounded bg-primary/15 px-1.5 py-0.5 text-[11px] font-medium text-primary">{picked} selected</span>
                )}
                {matches !== null && (
                  <span className="text-[11px] font-normal text-muted-foreground">
                    {matches} {matches === 1 ? "match" : "matches"}
                  </span>
                )}
              </button>
            );
          })}
        </div>
        <div className="columns-1 gap-3 md:columns-2">{groupsOf(current.groups).map(renderGroup)}</div>
      </div>
    </div>
  );
}

// What the Fast mode panel says.
export type FastInfo = { how: string; drawbacks: string[]; noSanitize: { text: string; code?: string }[] };

// A template you fill in yourself (the generic seg trees): the file is at publicBase/<folder>/<file>.<lang>, and on
// GitHub at githubUrl + <file>.<lang>. ops: every op with its cost, in the catalog's cost format ("log(N) expected");
// note: a line under them. title: the description on its Misc tab card.
// An ops entry whose cost is "" is a section heading (e.g. ["Range operations", ""]), not an op.
export type FillIn = {
  label: string;
  title: string;
  folder: string;
  file: string;
  githubUrl: string;
  ops: [string, string][];
  note?: string;
  // (optional) a second line under the ops, shown with the C++ file only (the generic tree templates: fast mode)
  cppNote?: string;
  // the languages it comes in (both if left out): the drawer offers only these
  langs?: TemplateLang[];
  // the C++ file comes in three example levels (file.simple.cpp, file.cpp, file.complex.cpp): a selector picks one
  cppLevels?: boolean;
  // there's a version without rangeReverse (file[.level].norev.*): a checkbox, off by default, adds it back
  reverseToggle?: boolean;
  // (optional) what that checkbox says and its hover text, when it is not about rangeReverse (the generic tree
  // templates: "order matters on a path"), and its own stored flag
  reverseLabel?: string;
  reverseTitle?: string;
  reverseKey?: string;
  // there's a recursive version (file[.level].debug.*) the Generic seg tree visualizer tab can step through: a version option
  debugToggle?: boolean;
  // every version of the file has walks in blocks between marker lines (the generic seg trees: the ok stub you fill
  // in, and firstFailRight / firstFailLeft at the tree's end). A checkbox, unticked on every open (nothing remembered),
  // keeps them and lists these ops; unticked, the blocks are cut from the code shown and copied
  walks?: [string, string][];
  // (optional) the walks checkbox's hover text, when the walks are not firstFailRight / firstFailLeft
  walksTitle?: string;
  // there's a C++ fast version (file[.level][.norev].fast.cpp): a version option, and what its panel says
  fast?: FastInfo;
  // another version behind a checkbox, on the card and by the ops in its drawer (off on every page load, not
  // remembered): its label, hover text, the key the card and drawer share it by, and what changes while it's ticked
  // (e.g. the in-place next permutation)
  variant?: { label: string; title: string; storageKey: string; on: Partial<Pick<FillIn, "label" | "title" | "file" | "ops" | "usage">> };
  // rewrites the loaded file before it's shown and copied (the Eertree picker keeps only the ticked ops' code)
  transform?: (code: string) => string;
  // golden references to read alongside it: a button each under the drawer's title, opening it in a drawer on top
  references?: FillIn[];
  // (optional) hand-written usage code per language, shown as the drawer's "Usage" block (instead of the line read
  // from the class): for templates used through their own syntax, like the hash tables
  usage?: Partial<Record<TemplateLang, string>>;
  // (optional) the heading over that block, when "Usage" doesn't fit (interactive: "Start the interactive")
  usageLabel?: string;
};

// a section of a templates tab without a picker
// custom: shown under the cards instead of more cards (e.g. the Eertree op picker)
export type MiscSection = { title: string; items: FillIn[]; custom?: React.ReactNode };

// a remembered checkbox, the same everywhere it shows (writeStored tells every subscriber)
// a checkbox shared by every place it shows (a Misc card and its drawer) but not remembered: MiscTemplates clears
// these when the page mounts, so they start off on every visit
const pageFlags = new Map<string, boolean>();
function usePageFlag(key: string): [boolean, (on: boolean) => void] {
  const on = useSyncExternalStore(subscribeMode, () => !!key && pageFlags.get(key) === true, () => false);
  return [
    on,
    (v: boolean) => {
      pageFlags.set(key, v);
      modeListeners.forEach((notify) => notify());
    },
  ];
}

function useStoredFlag(key: string): [boolean, (on: boolean) => void] {
  const on = useSyncExternalStore(subscribeMode, () => !!key && readStored(key) === "1", () => false);
  return [on, (v: boolean) => writeStored(key, v ? "1" : "0")];
}

const withVariant = (f: FillIn, on: boolean): FillIn => (on && f.variant ? { ...f, ...f.variant.on } : f);

const REVERSE_STORAGE_KEY = "templatePicker.withReverse";

// a walks block (FillIn.walks): its start marker line through its end marker line, with the blank line before it
const WALKS_BLOCK = /\n\n?[ \t]*(?:#|\/\/) ---- walks: [\s\S]*?(?:#|\/\/) ---- end of walks ----\n/g;
const WALKS_MARKER = /^[ \t]*(?:#|\/\/) ---- (?:walks: .*|end of walks) ----\n/gm;
// the file with its walks (just the marker lines gone), or without them (both blocks gone)
// the condition a walk op tests, which you fill in at the top of the file: nodeOk / edgeOk on the trees, ok on the seg trees
const walkOk = (op: string) => (op.startsWith("node") ? "nodeOk(data, x)" : op.startsWith("edge") ? "edgeOk(data, x)" : "ok(node, x)");
const keepOrCutWalks = (code: string, keep: boolean) => (keep ? code.replace(WALKS_MARKER, "") : code.replace(WALKS_BLOCK, "\n"));

// the C++ example levels of a fill-in template, and the file each one is (basic is the plain file)
const CPP_LEVELS = [
  { id: "simple", label: "Simple types", title: "Plain types, no structs: e.g. using Node = long long; (a max)", suffix: ".simple" },
  { id: "basic", label: "Basic struct", title: "A struct with int fields, e.g. tot and mn", suffix: "" },
  { id: "complex", label: "Complex struct", title: "A struct holding an array (letter counts), = {} so it starts at 0, loops in combine", suffix: ".complex" },
] as const;
type CppLevel = (typeof CPP_LEVELS)[number]["id"];

// which version of a fill-in template to show; a template offers the ones it has (Python has no fast version)
const GENERIC_VERSIONS = [
  { id: "default", label: "Default", title: "The normal version" },
  { id: "debug", label: "Debug (recursive)", title: "A recursive version you can read and change, and step through in the Generic seg tree visualizer tab" },
  { id: "fast", label: "Fast", title: "C++ only. Sanitizers are skipped here and in what you fill in, so a bad access there goes unreported" },
] as const;
type GenericVersion = (typeof GENERIC_VERSIONS)[number]["id"];

// Everything a picker page decides for itself; the rest (op grid, matching, ranking, cards, code drawer with usage
// and memory) is shared.
// shown: false drops the generic "Optional: name (default ...)" lines (the catalog explains the argument its own way).
// example: the value written for it in the line showing how an optional argument is passed (without one, its name)
export type CtorNote = { py: string; cpp: string; inCall?: boolean; shown?: boolean; example?: { py: string; cpp: string } };

export interface PickerCatalog<V extends PickerTemplate> {
  title: string;
  opGroups: PickerOpGroup[];
  // (optional) instead of one grid: the `fixed` groups in a frozen left column, and the rest in tabs to its right
  // (tree queries: shape ops on the left, node / edge ops in tabs). Picks stay when you switch tabs
  pane?: { fixed: string[]; tabs: { id: string; label: string; groups: string[] }[] };
  // a short "still to add" list shown under the op columns
  planned?: string[];
  // (optional) pages shown as a switch at the start of the control row, e.g. 2D / 3D range queries
  siblings?: { href: string; label: string; current: boolean }[];
  // templates outside the op grid that you fill in yourself (range queries: the generic seg trees), one button each
  // in the toolbar: the file is at publicBase/<folder>/<file>.<lang>, and on GitHub at githubUrl + <file>.<lang>
  fillIns?: FillIn[];
  // what the toolbar menu listing them is called ("Generic seg trees" if left out)
  fillInsLabel?: string;
  // where the static copies live (fetched on click) and where the files are on GitHub
  publicBase: string;
  githubBase: string;
  // in production, fetch the code from here instead of publicBase (sets: raw GitHub, so the CDN doesn't carry thousands
  // of files); `next dev` always uses publicBase, the copies on disk, so it works offline
  remoteBase?: string;
  // data structure types, lightest constant factor first (a ranking tie-breaker)
  typeOrder: readonly string[];
  // a switch above the grid choosing which templates compete (range queries: sparse versions; sets: what you know)
  modes: {
    ariaLabel: string;
    storageKey: string;
    options: { mode: string; label: string; title: string }[];
    // the mode for a stored value (null: nothing stored)
    parse: (stored: string | null) => string;
    views: (mode: string) => V[];
  };
  // an optional checkbox next to the switch (sets: tuple values): when on, only templates passing keep compete and
  // the ops in disabledOps are greyed out and can't be picked
  flag?: {
    label: string;
    title: string;
    storageKey: string;
    keep: (t: V) => boolean;
    // (optional) what a template becomes while the box is ticked (range queries: its letters version), null = left out
    view?: (t: V) => V | null;
    disabledOps: ReadonlySet<string>;
    disabledTitle: string;
    // (optional) switch options hidden while the box is ticked, and the mode shown instead when one of them was picked
    hidesModes?: string[];
    fallbackMode?: string;
    // (optional) tie the box to the switch: ticked exactly in these modes; ticking picks the first, unticking offMode
    onInModes?: string[];
    offMode?: string;
    // (optional) while the box is ticked: how operation text reads, and what T is in the usage lines
    rename?: (text: string, lang?: TemplateLang) => string;
    elem?: string;
  };
  // another file of a template (sets: FastSet without duplicates, built in O(U/64)): the drawer has a checkbox next
  // to build that switches to it, and a card whose selected ops it covers shows both builds
  variant?: {
    file: string;
    label: string;
    title: string;
    of: (t: V) => Partial<V> | undefined;
  };
  // a harder-tuned second file of a template (sets: fast.cpp): the drawer has a toggle that switches to it, and
  // explain fills the panel shown while it's on
  fastMode?: {
    label: string;
    explain: (t: V) => FastInfo;
    title: string;
    has: (t: V) => boolean;
  };
  // a template may need a selected op before it is offered (range queries: mod-p templates)
  allowed?: (t: V, picked: string[]) => boolean;
  // per data structure type, show only variants that are a real trade-off, at most this many (sets: thousands of
  // variants would bury the other structures): one is left out only when a shown one of its type is no worse in every
  // way (see beats), the same rule the catalog checks use to call a template dominated
  perType?: number;
  // what else a shown template s must match to make template m pointless, beyond the selected ops' costs, memory and
  // build (range queries: needing every value up front, sparse indices; sets: values, key types, cached extras)
  noWorse?: (s: V, m: V) => boolean;
  kindLabel: (t: V) => string;
  memoryGroups: (t: V) => { id: "node" | "tags" | "other"; label: string }[];
  layoutLabel: (m: MemoryBreakdown) => string | null;
  // ops with nothing to read back (the usage panel calls them without binding a result)
  updateOps: ReadonlySet<string>;
  // usage panel: the variable name, notes per constructor argument name, comment lines before a constructor, a note
  // appended to a query's comment, and ops that return a pair to unpack
  // (a function when it depends on the template)
  varName: string | ((t: V) => string);
  // per constructor argument name; a function when they depend on the template (range queries: letters versions)
  // inCall: an optional argument shown in the example call anyway (e.g. the initial array), with "leave it out" in its note
  ctorNotes: Record<string, CtorNote> | ((t: V) => Record<string, CtorNote>);
  ctorComments?: (t: V, lang: TemplateLang) => string[];
  // true: ctorComments go after the argument notes (for example constructions), not before them
  ctorCommentsAfterArgs?: (t: V) => boolean;
  // true: ctorComments already show how to write the C++ type (deduced from arr, spelled out when starting empty), so
  // the generic "T is deduced" / "Starting empty" lines are left out
  ctorCommentsExplainType?: (t: V) => boolean;
  queryNote?: (t: V, op: string) => string;
  // ops whose result is shown with names in the usage lines, update ops included (cut -> piece; split -> left, right)
  pairResults?: Record<string, string[]>;
}

const opCost = (t: PickerTemplate, op: string) => t.complexities[op] ?? "?";

// A template file's URL, and its text fetched once per page: hovering a card starts the fetch, so the drawer usually
// opens on code that's already here. A failed fetch is forgotten, so the next open tries again.
function codeUrl(
  catalog: { publicBase: string; remoteBase?: string },
  folder: string,
  fileName: string,
) {
  const base =
    process.env.NODE_ENV !== "development" && catalog.remoteBase
      ? catalog.remoteBase
      : catalog.publicBase;
  return `${base}/${encodeURIComponent(folder)}/${fileName}`;
}
const texts = new Map<string, Promise<string>>();
function loadText(url: string): Promise<string> {
  let p = texts.get(url);
  if (!p) {
    p = fetch(url).then((res) =>
      res.ok ? res.text() : Promise.reject(res.status),
    );
    p.catch(() => texts.delete(url));
    texts.set(url, p);
  }
  return p;
}
// The free-text "note:" line under a template's @complexities (e.g. what a "†" cost depends on), if it has one: shown
// under the drawer's costs.
function readComplexityNote(code: string): string | null {
  let inBlock = false;
  for (const line of code.split("\n")) {
    const tag = line.match(/^\s*(?:#|\/\/) @([a-z-]+):/);
    if (tag) {
      inBlock = tag[1] === "complexities";
      continue;
    }
    if (!inBlock) continue;
    const note = line.match(/^\s*(?:#|\/\/)\s+note:\s*(.+?)\s*$/);
    if (note) return note[1];
    if (!/^\s*(?:#|\/\/)\s+[A-Za-z]\w*:/.test(line)) break;
  }
  return null;
}
// a cost without its amortized / expected / ? qualifiers: what a complexity cap compares
const baseCost = (cost: string) =>
  cost.replace(/ †$/, "").replace(/ \?$/, "").replace(/ (amortized expected|amortized|expected)$/, "");
// how sure a bound is: worst case beats amortized and expected, which don't compare but both beat amortized expected
// (and "?" is weaker still; a "†" bound, which only holds while a rule is kept, counts as "?" too)
const guarantee = (cost: string) =>
  `${/ amortized expected/.test(cost) ? "amortized expected" : / amortized/.test(cost) ? "amortized" : / expected/.test(cost) ? "expected" : "worst"}${/ \?( †)?$| †$/.test(cost) ? "?" : ""}`;
const noWeaker = (s: string, m: string) => {
  const a = guarantee(s), b = guarantee(m);
  return a === b || a === "worst" || (a.startsWith("worst") && b.endsWith("?")) || (!a.endsWith("?") && b.startsWith("amortized expected"));
};
const withinCaps = (t: PickerTemplate, caps: Record<string, number>) =>
  Object.entries(caps).every(([op, cap]) => costValue(opCost(t, op)) <= cap);

// The cost levels the given matches offer for op (cheapest first): the choices of op's complexity cap
function capChoices(matches: { template: PickerTemplate }[], op: string) {
  // O(1) is always offered, even when nothing reaches it (picking it then shows that no template does)
  const byValue = new Map<number, string>([[costValue("1"), "1"]]);
  for (const { template } of matches) {
    const cost = baseCost(opCost(template, op));
    byValue.set(costValue(cost), cost);
  }
  return [...byValue.entries()].sort((a, b) => a[0] - b[0]);
}
const tracked = (t: PickerTemplate) =>
  (t as { tracks?: string[] }).tracks?.length ?? 0;

// Templates covering every selected op, ranked by: slowest selected op, total cost of selected ops, fewest amortized /
// expected bounds, fewest cached extras, data structure type, memory, then fewest extra ops. Ops you didn't select
// don't count against a template.
function matchTemplates<V extends PickerTemplate>(
  catalog: PickerCatalog<V>,
  selected: Set<string>,
  mode: string,
  flagOn = false,
) {
  if (selected.size === 0) return [];
  const picked = [...selected];
  const flag = catalog.flag;
  return catalog.modes
    .views(mode)
    .map((t) => (flagOn && flag?.view ? flag.view(t) : t))
    .filter((t): t is V => t !== null)
    .filter((t) => !flagOn || (flag?.keep(t) ?? true))
    .filter(
      (t) =>
        picked.every((op) => t.operations.includes(op)) &&
        (catalog.allowed?.(t, picked) ?? true),
    )
    .map((t) => {
      const costs = picked.map((op) => ({
        op,
        cost: opCost(t, op),
        value: costValue(opCost(t, op)),
      }));
      const bottleneck = costs.reduce((a, b) => (b.value > a.value ? b : a));
      return {
        template: t,
        extra: t.operations.filter((op) => !selected.has(op)),
        costs,
        bottleneck,
        total: costs.reduce((sum, c) => sum + c.value, 0),
        weak: costs.filter((c) => !guarantee(c.cost).startsWith("worst")).length,
      };
    })
    .sort(
      // worst selected op first, then all selected ops together, and only then the structure's constant factor
      (a, b) =>
        a.bottleneck.value - b.bottleneck.value ||
        a.total - b.total ||
        // then fewer amortized / expected bounds among the selected ops (worst case first on a tie)
        a.weak - b.weak ||
        // then the variant that keeps less current on every update (sets: cached min / max, medians, mex)
        tracked(a.template) - tracked(b.template) ||
        catalog.typeOrder.indexOf(a.template.dataStructureType) -
          catalog.typeOrder.indexOf(b.template.dataStructureType) ||
        memoryValue(a.template.memory) - memoryValue(b.template.memory) ||
        a.extra.length - b.extra.length ||
        a.template.folder.localeCompare(b.template.folder) ||
        a.template.file.localeCompare(b.template.file),
    );
}

// "1 field" / "3 fields" / "none", for the drawer's memory lines.
function fieldCount(n: number): string {
  return n === 0 ? "none" : `${n} ${n === 1 ? "field" : "fields"}`;
}

function MemoryPanel<V extends PickerTemplate>({
  catalog,
  template,
  lang,
}: {
  catalog: PickerCatalog<V>;
  template: V;
  lang: TemplateLang;
}) {
  const { memory } = template;
  const layout = catalog.layoutLabel(memory);
  return (
    <div className="border-b border-border px-4 py-3 text-xs">
      <p className="mb-1.5 font-semibold text-foreground">
        Memory {formatMemoryOf(memory, memory.total)}
        {layout && (
          <span className="ml-2 font-normal text-muted-foreground">
            {layout}
          </span>
        )}
      </p>
      <div className="grid grid-cols-[auto_auto_1fr] gap-x-4 gap-y-1">
        {catalog.memoryGroups(template).map(({ id, label }) => {
          const { arrays, total } = memory[id];
          const uniform = arrays.every((a) => a.size === arrays[0].size);
          const count = arrays.length;
          return (
            <div key={id} className="contents">
              <span className="text-muted-foreground">
                {label}
                {count > 0 && id !== "other" && ` (${fieldCount(count)})`}
              </span>
              <span className="text-foreground">
                {count ? formatMemoryOf(memory, total) : "0"}
              </span>
              <span
                className={
                  count === 0 ? "text-muted-foreground" : "text-foreground"
                }
              >
                {count === 0
                  ? "none"
                  : arrays.map((a, k) => (
                      <span key={a.name}>
                        {k > 0 && ", "}
                        <code className="font-mono">{a.name}</code>
                        {!uniform && `: ${formatMemoryOf(memory, a.size)}`}
                      </span>
                    ))}
              </span>
            </div>
          );
        })}
      </div>
      {(memory.notes?.[lang] ?? memory.note) && (
        <p className="mt-1.5 text-muted-foreground">
          {memory.notes?.[lang] ?? memory.note}
        </p>
      )}
    </div>
  );
}


// Each picker's mode lives in localStorage so it survives reloads; useSyncExternalStore reads it without a server /
// client mismatch (the server renders the mode for "nothing stored").
const modeListeners = new Set<() => void>();
const subscribeMode = (onChange: () => void) => {
  modeListeners.add(onChange);
  return () => {
    modeListeners.delete(onChange);
  };
};
function readStored(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null;
  }
}
function writeStored(key: string, value: string) {
  try {
    window.localStorage.setItem(key, value);
  } catch {}
  modeListeners.forEach((notify) => notify());
}

function CodeDrawer<V extends PickerTemplate>({
  catalog,
  template: base,
  selected,
  flagOn,
  onClose,
}: {
  catalog: PickerCatalog<V>;
  template: V;
  selected: Set<string>;
  flagOn: boolean;
  onClose: () => void;
}) {
  const variant = catalog.variant?.of(base);
  const [useVariant, setUseVariant] = useState(false);
  const hasFast = catalog.fastMode?.has(base) ?? false;
  const [useFast, setUseFast] = useState(false);
  const fastInfo = useFast && hasFast ? catalog.fastMode!.explain(base) : null;
  const chosen = (
    useVariant && variant
      ? { ...base, ...variant, file: catalog.variant!.file }
      : base
  ) as V;
  const template = (
    useFast && hasFast
      ? {
          ...chosen,
          file: chosen.file === "template" ? "fast" : `${chosen.file}-fast`,
          langs: ["cpp"] as TemplateLang[],
        }
      : chosen
  ) as V;
  // every open starts in Python (when the template has it), nothing remembered
  const [preferred, chooseLang] = useState<TemplateLang>("py");
  const lang = template.langs.includes(preferred)
    ? preferred
    : template.langs[0];
  const [loaded, setLoaded] = useState<{
    key: string;
    code: string | null;
    failed: boolean;
  } | null>(null);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const fileName = `${template.file}.${lang}`;
  const path = `${template.folder}/${fileName}`;
  const code = loaded?.key === path ? loaded.code : null;
  const complexityNote = code ? readComplexityNote(code) : null;
  const failed = loaded?.key === path && loaded.failed;
  const copied = copiedKey === path;
  // (sets) no usage in the catalog: read it from the code, like the build script does
  const usage = useMemo(
    () =>
      template.usage?.[lang] ??
      (code === null
        ? undefined
        : (readUsage(code, lang, template.operations) ?? undefined)),
    [template.usage, template.operations, code, lang],
  );
  const url = codeUrl(catalog, template.folder, fileName);
  // (sets) print(ms) / printCollapseDupes: not operations, so listed after them, with the cost from their comment
  const varName = typeof catalog.varName === "function" ? catalog.varName(template) : catalog.varName;
  const printOps = useMemo(() => (code === null ? [] : readPrintOps(code, lang, varName)), [code, lang, varName]);

  useEffect(() => {
    let cancelled = false;
    loadText(url)
      .then(
        (text) =>
          !cancelled && setLoaded({ key: path, code: text, failed: false }),
      )
      .catch(
        () => !cancelled && setLoaded({ key: path, code: null, failed: true }),
      );
    return () => {
      cancelled = true;
    };
  }, [url, path]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const copy = async () => {
    if (code === null) return;
    await navigator.clipboard.writeText(code);
    setCopiedKey(path);
  };

  return (
    <div className="fixed inset-0 z-[60] flex justify-end font-[family-name:var(--font-dm-sans)]">
      <button
        type="button"
        aria-label="Close"
        onClick={onClose}
        className="absolute inset-0 bg-foreground/20"
      />
      <div className="relative flex h-full w-[min(900px,94vw)] flex-col border-l border-border bg-background shadow-2xl">
        <div className="flex items-start justify-between gap-4 border-b border-border p-4">
          <div className="min-w-0">
            <p className="text-sm font-semibold text-foreground">
              {catalog.kindLabel(template)}
            </p>
            <p className="mt-1 break-all font-mono text-xs text-muted-foreground">
              {template.folder}
            </p>
          </div>
          <div className="flex flex-shrink-0 items-center gap-2">
            <div
              className="flex overflow-hidden rounded-md border border-border text-xs"
              role="group"
              aria-label="Language"
            >
              {(["py", "cpp"] as const).map((l) => {
                const available = template.langs.includes(l);
                return (
                  <button
                    key={l}
                    type="button"
                    disabled={!available}
                    aria-pressed={lang === l}
                    onClick={() => chooseLang(l)}
                    title={
                      available
                        ? undefined
                        : `No ${TEMPLATE_LANG_LABELS[l]} version yet`
                    }
                    className={`px-2.5 py-1 ${
                      lang === l
                        ? "bg-primary text-primary-foreground"
                        : "text-foreground hover:bg-muted"
                    } disabled:cursor-not-allowed disabled:opacity-40`}
                  >
                    {TEMPLATE_LANG_LABELS[l]}
                  </button>
                );
              })}
            </div>
            {hasFast && (
              <label
                title={catalog.fastMode!.title}
                className="inline-flex cursor-pointer items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground"
              >
                <input
                  type="checkbox"
                  checked={useFast}
                  onChange={(e) => setUseFast(e.target.checked)}
                  className="accent-primary"
                />
                {catalog.fastMode!.label}
              </label>
            )}
            <button
              type="button"
              onClick={copy}
              disabled={code === null}
              className="rounded-md border border-border px-2.5 py-1 text-xs text-foreground hover:bg-muted disabled:opacity-50"
            >
              {copied ? "Copied" : "Copy"}
            </button>
            <a
              href={`${catalog.githubBase}${encodeURIComponent(template.folder)}/${fileName}`}
              target="_blank"
              rel="noopener noreferrer"
              className="rounded-md border border-border px-2.5 py-1 text-xs text-foreground hover:bg-muted"
            >
              GitHub ↗
            </a>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close"
              className="px-1.5 text-lg leading-none text-muted-foreground hover:text-foreground"
            >
              ×
            </button>
          </div>
        </div>
        {/* everything under the header scrolls together: a template with many ops can fill the drawer before the code */}
        <div className="min-h-0 flex-1 overflow-y-auto">
          {fastInfo && <FastPanel info={fastInfo} />}
          <div className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-0.5 border-b border-border px-4 py-3 text-xs">
            {/* the selected ops, then build (always paid, so always highlighted), then the rest */}
            {[
              ...template.operations
                .filter((op) => selected.has(op))
                .map((op) => [op, opCost(template, op), true] as const),
              ["build", template.build, true] as const,
              ...template.operations
                .filter((op) => !selected.has(op))
                .map((op) => [op, opCost(template, op), false] as const),
              ...printOps.map((p) => [p.label, p.cost, false] as const),
            ].map(([op, cost, on]) => (
              <div key={op} className="contents">
                <span
                  className={`font-mono ${on ? "font-medium text-primary" : "text-muted-foreground"}`}
                >
                  {op}
                </span>
                <span
                  className={on ? "text-foreground" : "text-muted-foreground"}
                >
                  {formatCost(cost)}
                  {op === "build" && variant && (
                    <label
                      title={catalog.variant!.title}
                      className="ml-3 inline-flex cursor-pointer items-center gap-1.5 text-muted-foreground hover:text-foreground"
                    >
                      <input
                        type="checkbox"
                        checked={useVariant}
                        onChange={(e) => setUseVariant(e.target.checked)}
                        className="accent-primary"
                      />
                      {catalog.variant!.label}
                    </label>
                  )}
                </span>
              </div>
            ))}
          </div>
          {complexityNote && (
            <p className="border-b border-border px-4 py-2 text-xs leading-5 text-muted-foreground">
              {complexityNote}
            </p>
          )}
          <UsagePanel
            catalog={catalog}
            template={template}
            usage={usage}
            selected={selected}
            flagOn={flagOn}
            lang={lang}
            printOps={printOps}
          />
          <MemoryPanel catalog={catalog} template={template} lang={lang} />
          <pre className="overflow-x-auto bg-card p-4 font-mono text-xs leading-relaxed text-foreground">
            {failed ? "Couldn't load this template." : (code ?? "Loading…")}
          </pre>
        </div>
      </div>
    </div>
  );
}

// Shown at the top of a drawer while fast mode is on.
function FastPanel({ info }: { info: FastInfo }) {
  return (
    <div className="grid gap-2 border-b border-border bg-muted/40 px-4 py-3 text-xs leading-5 text-muted-foreground">
      <p className="text-sm font-semibold text-foreground">Fast mode</p>
      <div>
        <p className="font-medium text-foreground">Why it&apos;s faster</p>
        <p>{info.how}</p>
      </div>
      <div>
        <p className="font-medium text-foreground">Drawbacks</p>
        <ul className="list-disc pl-4">
          {info.drawbacks.map((drawback) => (
            <li key={drawback}>{drawback}</li>
          ))}
        </ul>
      </div>
      <div>
        <p className="font-medium text-foreground">LEETCODE_NO_SANITIZE</p>
        {info.noSanitize.map(({ text, code }) => (
          <div key={text}>
            <p>{text}</p>
            {code && <pre className="overflow-x-auto font-mono">{code}</pre>}
          </div>
        ))}
      </div>
    </div>
  );
}

// One choice out of a few, as joined buttons with a label before them.
function ChoiceRow<T extends string>({
  label,
  options,
  value,
  onChoose,
}: {
  label: string;
  options: readonly { id: T; label: string; title: string }[];
  value: T;
  onChoose: (id: T) => void;
}) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-muted-foreground">{label}</span>
      <div className="flex overflow-hidden rounded-md border border-border" role="radiogroup" aria-label={label}>
        {options.map((option) => (
          <button
            key={option.id}
            type="button"
            role="radio"
            aria-checked={value === option.id}
            title={option.title}
            onClick={() => onChoose(option.id)}
            className={`px-2.5 py-1 ${
              value === option.id ? "bg-primary text-primary-foreground" : "text-foreground hover:bg-muted"
            }`}
          >
            {option.label}
          </button>
        ))}
      </div>
    </div>
  );
}

// A fill-in template (catalog.fillIns): just the file, in either language, with Copy and GitHub.
export function FillInDrawer({
  catalog,
  fillIn: base,
  onClose,
}: {
  catalog: { publicBase: string; remoteBase?: string };
  fillIn: FillIn;
  onClose: () => void;
}) {
  // every open starts the same, nothing remembered: Python (if it has one), the basic struct, the default version
  const [preferred, setLang] = useState<TemplateLang>("py");
  const langs = base.langs ?? (["py", "cpp"] as TemplateLang[]);
  const lang = langs.includes(preferred) ? preferred : langs[0];
  const [level, setLevel] = useState<CppLevel>("basic");
  const [withReverse, chooseReverse] = useStoredFlag(base.reverseKey ?? REVERSE_STORAGE_KEY);
  const [withWalks, chooseWalks] = useState(false);
  const [version, setVersion] = useState<GenericVersion>("default");
  const [variantOn, chooseVariant] = usePageFlag(base.variant?.storageKey ?? "");
  const fillIn = withVariant(base, variantOn);
  const levels = lang === "cpp" && fillIn.cppLevels;
  const suffix = levels ? CPP_LEVELS.find((l) => l.id === level)!.suffix : "";
  const noRev = fillIn.reverseToggle && !withReverse ? ".norev" : "";
  const versions = GENERIC_VERSIONS.filter(
    (v) =>
      v.id === "default" ||
      (v.id === "debug" && fillIn.debugToggle) ||
      (v.id === "fast" && fillIn.fast && lang === "cpp"),
  );
  const activeVersion = versions.some((v) => v.id === version) ? version : "default";
  const versionSuffix = activeVersion === "default" ? "" : `.${activeVersion}`;
  const fileName = `${fillIn.file}${suffix}${noRev}${versionSuffix}.${lang}`;
  const ops = [
    ...(noRev ? fillIn.ops.filter(([op]) => !op.startsWith("rangeReverse")) : fillIn.ops),
    ...(fillIn.walks && withWalks ? fillIn.walks : []),
  ];
  // under each run of walks that test the same condition, a quiet line naming it
  const walkNames = new Set(fillIn.walks && withWalks ? fillIn.walks.map(([op]) => op) : []);
  const okAfter = (i: number) =>
    walkNames.has(ops[i][0]) && !(i + 1 < ops.length && walkNames.has(ops[i + 1][0]) && walkOk(ops[i + 1][0]) === walkOk(ops[i][0]))
      ? walkOk(ops[i][0])
      : null;
  const url = codeUrl(catalog, fillIn.folder, fileName);
  const [loaded, setLoaded] = useState<{ url: string; code: string | null } | null>(null);
  const [copiedUrl, setCopiedUrl] = useState<string | null>(null);
  const raw = loaded?.url === url ? loaded.code : undefined;
  const shaped = raw && fillIn.walks ? keepOrCutWalks(raw, withWalks) : raw;
  const code = shaped && fillIn.transform ? fillIn.transform(shaped) : shaped;
  // how to construct it, read from the code on show (so every example level and version gets its own line)
  const construct = code ? fillInConstruct(code, lang, fillIn.ops) : null;
  const [reference, setReference] = useState<FillIn | null>(null);

  useEffect(() => {
    let cancelled = false;
    loadText(url)
      .then((text) => !cancelled && setLoaded({ url, code: text }))
      .catch(() => !cancelled && setLoaded({ url, code: null }));
    return () => {
      cancelled = true;
    };
  }, [url]);

  useEffect(() => {
    // (with a reference open on top, Escape closes only that one)
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && !reference && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose, reference]);

  const chooseLang = setLang;
  const chooseLevel = setLevel;
  const chooseVersion = setVersion;
  const copy = async () => {
    if (!code) return;
    await navigator.clipboard.writeText(code);
    setCopiedUrl(url);
  };

  return (
    <div className="fixed inset-0 z-[60] flex justify-end font-[family-name:var(--font-dm-sans)]">
      <button type="button" aria-label="Close" onClick={onClose} className="absolute inset-0 bg-foreground/20" />
      <div className="relative flex h-full w-[min(900px,94vw)] flex-col border-l border-border bg-background shadow-2xl">
        <div className="flex items-start justify-between gap-4 border-b border-border p-4">
          <div className="min-w-0">
            <p className="text-sm font-semibold text-foreground">{fillIn.label}</p>
            {base.references && base.references.length > 0 && (
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {base.references.map((r) => (
                  <button
                    key={`${r.folder}/${r.file}`}
                    type="button"
                    onClick={() => setReference(r)}
                    className="rounded-md border border-border px-2 py-0.5 text-xs text-foreground hover:bg-muted"
                  >
                    Golden reference: {r.label}
                  </button>
                ))}
              </div>
            )}
          </div>
          <div className="flex flex-shrink-0 items-center gap-2">
            <div className="flex overflow-hidden rounded-md border border-border text-xs" role="group" aria-label="Language">
              {langs.map((l) => (
                <button
                  key={l}
                  type="button"
                  aria-pressed={lang === l}
                  onClick={() => chooseLang(l)}
                  className={`px-2.5 py-1 ${
                    lang === l ? "bg-primary text-primary-foreground" : "text-foreground hover:bg-muted"
                  }`}
                >
                  {TEMPLATE_LANG_LABELS[l]}
                </button>
              ))}
            </div>
            <button
              type="button"
              onClick={copy}
              disabled={!code}
              className="rounded-md border border-border px-2.5 py-1 text-xs text-foreground hover:bg-muted disabled:opacity-50"
            >
              {copiedUrl === url ? "Copied" : "Copy"}
            </button>
            <a
              href={`${fillIn.githubUrl}${fileName}`}
              target="_blank"
              rel="noopener noreferrer"
              className="rounded-md border border-border px-2.5 py-1 text-xs text-foreground hover:bg-muted"
            >
              GitHub ↗
            </a>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close"
              className="px-1.5 text-lg leading-none text-muted-foreground hover:text-foreground"
            >
              ×
            </button>
          </div>
        </div>
        {(levels || versions.length > 1) && (
          <div className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b border-border px-4 py-2 text-xs">
            {levels && <ChoiceRow label="Examples:" options={CPP_LEVELS} value={level} onChoose={chooseLevel} />}
            {versions.length > 1 && (
              <ChoiceRow label="Version:" options={versions} value={activeVersion} onChoose={chooseVersion} />
            )}
          </div>
        )}
        <div className="min-h-0 flex-1 overflow-y-auto">
          {activeVersion === "fast" && <FastPanel info={fillIn.fast!} />}
          {activeVersion === "debug" && (
            <p className="border-b border-border px-4 py-2 text-xs text-muted-foreground">
              Same operations and answers as the default version, but recursive, so you can read and change it. Paste it
              (your Node and functions filled in) with your code into the{" "}
              <Link href="/templates/seg-viz" className="font-medium text-foreground underline">
                Generic seg tree visualizer
              </Link>{" "}
              to step through every node each operation visits.
            </p>
          )}
          {/* every op is there whatever you need, so all of them are highlighted (nothing to list: no box at all) */}
          {(ops.length > 0 || fillIn.reverseToggle || fillIn.walks || fillIn.variant || fillIn.note || (lang === "cpp" && fillIn.cppNote)) && (
          <div className="border-b border-border px-4 py-3 text-xs">
            <div className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-0.5">
              {ops.map(([op, cost], i) =>
                cost === "" ? (
                  // an entry with no cost is a section heading over the ops after it
                  <span
                    key={op}
                    className={`col-span-2 text-[11px] font-semibold uppercase tracking-wide text-muted-foreground ${i > 0 ? "mt-2 border-t border-border pt-2" : ""}`}
                  >
                    {op}
                  </span>
                ) : (
                  <div key={op} className="contents">
                    <span className="font-mono font-medium text-primary">{op}</span>
                    <span className="text-foreground">{formatCost(cost)}</span>
                    {okAfter(i) && (
                      <span className="col-span-2 mb-1 text-[11px] text-muted-foreground">
                        ↳ <span className="font-mono">{okAfter(i)}</span>: you fill it in at the top; these stop where it turns false
                      </span>
                    )}
                  </div>
                ),
              )}
            </div>
            {(fillIn.reverseToggle || fillIn.walks || fillIn.variant) && (
              <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1">
                {fillIn.reverseToggle && (
                  <label
                    title={fillIn.reverseTitle ?? "With rangeReverse the template also needs reverse(node), the node of a segment read backwards"}
                    className="flex w-fit cursor-pointer items-center gap-1.5 text-foreground"
                  >
                    <input type="checkbox" checked={withReverse} onChange={(e) => chooseReverse(e.target.checked)} className="accent-primary" />
                    {fillIn.reverseLabel ? <span>{fillIn.reverseLabel}</span> : <span className="font-mono">rangeReverse</span>}
                  </label>
                )}
                {fillIn.walks && (
                  <label
                    title={
                      fillIn.walksTitle ??
                      "Walks: firstFailRight(l, x) / firstFailLeft(r, x), the first index where ok(the combined Node of the range so far, x) turns false. You fill in ok at the top, like combine"
                    }
                    className="flex w-fit cursor-pointer items-center gap-1.5 text-foreground"
                  >
                    <input type="checkbox" checked={withWalks} onChange={(e) => chooseWalks(e.target.checked)} className="accent-primary" />
                    <span className="font-mono">firstFail walks</span>
                  </label>
                )}
                {base.variant && (
                  <label title={base.variant.title} className="flex w-fit cursor-pointer items-center gap-1.5 text-foreground">
                    <input type="checkbox" checked={variantOn} onChange={(e) => chooseVariant(e.target.checked)} className="accent-primary" />
                    {base.variant.label}
                  </label>
                )}
              </div>
            )}
            {fillIn.note && <p className="mt-2 text-muted-foreground">{fillIn.note}</p>}
            {lang === "cpp" && fillIn.cppNote && <p className="mt-2 text-muted-foreground">{fillIn.cppNote}</p>}
          </div>
          )}
          {fillIn.usage?.[lang] && (
            <div className="border-b border-border px-4 py-3 text-xs">
              <p className="mb-1.5 font-semibold text-foreground">{fillIn.usageLabel ?? "Usage"}</p>
              <pre className="overflow-x-auto rounded-md bg-card p-3 font-mono text-[11px] leading-relaxed text-foreground">
                {fillIn.usage[lang]}
              </pre>
            </div>
          )}
          {!fillIn.usage?.[lang] && construct && (
            <div className="border-b border-border px-4 py-3 text-xs">
              <p className="mb-1.5 font-semibold text-foreground">Usage</p>
              <pre className="overflow-x-auto rounded-md bg-card p-3 font-mono text-[11px] leading-relaxed text-foreground">
                {construct.comments.map((c) => (
                  <span key={c} className="text-muted-foreground">{`${lang === "cpp" ? "//" : "#"} ${c}\n`}</span>
                ))}
                {`${construct.code}\n`}
              </pre>
            </div>
          )}
          <pre className="overflow-x-auto bg-card p-4 font-mono text-xs leading-relaxed text-foreground">
            {code === null ? "Couldn't load this template." : (code ?? "Loading…")}
          </pre>
        </div>
      </div>
      {reference && <FillInDrawer catalog={catalog} fillIn={reference} onClose={() => setReference(null)} />}
    </div>
  );
}

// constructor arguments that hold the starting values
const STARTING_VALUES = ["a", "arr", "grid", "values"];

// A fill-in template's "Usage": the line that constructs its class (the class with the listed ops), with the comment
// above its constructor. null for a file with no such class (plain functions).
function fillInConstruct(code: string, lang: TemplateLang, ops: [string, string][]): { comments: string[]; code: string } | null {
  const cls = readMainClass(code, lang, ops.map(([op]) => op.split("(")[0]));
  if (!cls) return null;
  const cpp = lang === "cpp";
  const name = cls.className;
  const variable = /ModCalc|Stirling/.test(name)
    ? "calc"
    : /Seg/.test(name) ? "seg" : /Treap/.test(name) ? "treap" : /Table/.test(name) ? "table" : "ds";
  // the starting values are written in the call even when they can be left out
  const startsEmpty = (p: UsageParam) => p.default !== undefined && STARTING_VALUES.includes(p.name);
  const inCall = cls.ctor.filter((p) => p.default === undefined || startsEmpty(p));
  const args = inCall.map((p) => p.name);
  // Python passes the functions you filled in; C++ finds them by name
  const filled = cpp ? [] : args.filter((a) => new RegExp(`^def ${a}\\(`, "m").test(code));
  const comments = [
    ...(cls.ctorDoc ? [cls.ctorDoc] : []),
    ...inCall
      .filter((p) => STARTING_VALUES.includes(p.name))
      .map(
        (p) =>
          `${p.name}: ${cpp ? `${(p.type ?? "").replace(/^const\s+|\s*&$/g, "")}, ` : ""}the starting values` +
          (startsEmpty(p) ? " (optional: leave it out to start empty)" : ""),
      ),
    ...(filled.length ? [`${filled.join(", ")}: the functions you fill in above`] : []),
    ...cls.ctor
      .filter((p) => p.default !== undefined && !startsEmpty(p))
      .map((p) => `Optional: ${cpp ? "" : `${p.name}=`}${p.default}${cpp ? ` for ${p.name}` : ""} by default`),
  ];
  const type = `${name}${cls.plain || !cpp ? "" : "<long long>"}`;
  return {
    comments,
    code: cpp ? `${type} ${variable}${args.length ? `(${args.join(", ")})` : ""};` : `${variable} = ${name}(${args.join(", ")})`,
  };
}

// "Usage": construct, then one block per selected op. Every statement has its comment on the lines above it.
function UsagePanel<V extends PickerTemplate>({
  catalog,
  template,
  usage,
  selected,
  flagOn,
  lang,
  printOps = [],
}: {
  catalog: PickerCatalog<V>;
  template: V;
  usage: Usage | undefined;
  selected: Set<string>;
  flagOn: boolean;
  lang: TemplateLang;
  printOps?: PrintOp[];
}) {
  if (!usage) return null;
  const ops = template.operations.filter((op) => selected.has(op));
  const shown = ops.length ? ops : template.operations;
  const cpp = lang === "cpp";
  const cm = cpp ? "//" : "#";
  const notes = typeof catalog.ctorNotes === "function" ? catalog.ctorNotes(template) : catalog.ctorNotes;
  const flagged = flagOn ? catalog.flag : undefined;
  const reword = (text: string) => flagged?.rename?.(text, lang) ?? text;
  const elem = flagged?.elem ?? ((template as { chars?: boolean }).chars ? "char" : "long long"); // what T is in the usage lines
  const neededClasses = [
    ...new Set(shown.map((op) => usage.methods[op]!.cls)),
  ].sort((a, b) => a - b);
  const varOf = (k: number) =>
    neededClasses.length === 1
      ? (typeof catalog.varName === "function" ? catalog.varName(template) : catalog.varName)
      : usage.classes[k].className[0].toLowerCase() +
        usage.classes[k].className.slice(1);
  const typeOf = (ret = "") =>
    // (any other capitalized name, like U64 or Z, is private to the struct: the caller can't write it)
    /\b(?!T\b|S\b)[A-Z]\w*\b/.test(ret) ? "auto" : ret.replace(/\bT\b/g, elem).replace(/\bS\b/g, "long long");

  const blocks: { comments: string[]; code: string }[] = [];
  for (const k of neededClasses) {
    const cls = usage.classes[k];
    const shownOptional = (p: { name: string; default?: string }) => p.default !== undefined && !!notes[p.name]?.inCall;
    const requiredParams = cls.ctor.filter((p) => p.default === undefined || shownOptional(p));
    const required = requiredParams.map((p) => p.name);
    const optional = cls.ctor.filter((p) => p.default !== undefined && !shownOptional(p));
    // C++17 deduces T from a vector argument (vector<T>, vector<pair<long long, T>>), unless a scalar T argument
    // (e.g. a literal 3, an int) could disagree with it; then, or when T appears in no argument, write it out.
    const deducible =
      requiredParams.some((p) => /vector<.*\bT\b/.test(p.type ?? "")) &&
      !requiredParams.some((p) => /^(const\s+)?T\s*&?$/.test(p.type ?? ""));
    // the call with one optional argument given: by name in Python; by position in C++, so every argument before it is
    // written too (an optional one as its default), and T is spelled out (a scalar argument could disagree with the
    // vector it would be deduced from)
    const callWith = (p: UsageParam, value: string) => {
      const before = cls.ctor.slice(0, cls.ctor.indexOf(p)).map((q) => (requiredParams.includes(q) ? q.name : q.default ?? q.name));
      return cpp
        ? `${cls.className}${cls.plain ? "" : `<${elem}>`} ${varOf(k)}(${[...before, value].join(", ")});`
        : `${varOf(k)} = ${cls.className}(${[...required, `${p.name}=${value}`].join(", ")})`;
    };
    const extraComments = catalog.ctorComments?.(template, lang) ?? [];
    const afterArgs = catalog.ctorCommentsAfterArgs?.(template) ?? false;  // (example constructions read best after the argument notes)
    const explainsType = catalog.ctorCommentsExplainType?.(template) ?? false;
    const comments = [
      ...(afterArgs ? [] : extraComments),
      ...requiredParams.flatMap((p) =>
        notes[p.name]?.[lang] && !["mod", "bits"].includes(p.name)
          ? [notes[p.name][lang] + (shownOptional(p) ? " (optional: leave it out to start empty)" : "")]
          : [],
      ),
      ...optional
        .filter((p) => notes[p.name]?.shown !== false)
        // what it is, then the call that passes it (an optional argument is not in the call below)
        .flatMap((p) => [
          `Optional: ${p.name} (default ${p.default})${notes[p.name]?.[lang] ? `, ${notes[p.name][lang]}` : ""}.`,
          `  Pass it like this: ${callWith(p, notes[p.name]?.example?.[lang] ?? p.name)}`,
        ]),
      ...(afterArgs ? extraComments : []),
      ...(cpp && !cls.plain && !explainsType
        ? [
            deducible
              ? `T is deduced from the vector (vector<${elem}> gives T = ${elem}).`
              : `T = ${elem}${elem === "long long" ? " (int works too)" : ""}.`,
          ]
        : []),
      // an LCM capped by a "cap" argument: what -1 means, that removing values recovers, and the one line with a cap
      ...(() => {
        const cap = cls.ctor.find((p) => p.name === "cap");
        if (!cap) return [];
        const example = callWith(cap, cpp ? "1000000000LL" : "10**9");
        return [
          `The LCM answers -1 once it passes cap, so it never overflows (cap defaults to the largest ${cpp ? elem : "long long"}).`,
          "Removing values brings it back: once the values that pushed it past cap are gone, the LCM is exact again.",
          `With your own cap: ${example}`,
        ];
      })(),
      // the only vectors T comes from are optional: left out, nothing is left to deduce it from, so say how to write it
      ...(cpp && !cls.plain && !explainsType && deducible &&
      requiredParams.filter((p) => /vector<.*\bT\b/.test(p.type ?? "")).every(shownOptional)
        ? [`Starting empty, there is nothing to deduce T from, so write it: ${cls.className}<${elem}> ${varOf(k)};`]
        : []),
    ];
    const type = `${cls.className}${deducible || cls.plain ? "" : `<${elem}>`}`;
    blocks.push({
      comments: comments.map(reword),
      // (no arguments: "Name<long long> x;", since "x()" would declare a function)
      code: cpp
        ? `${type} ${varOf(k)}${required.length ? `(${required.join(", ")})` : ""};`
        : `${varOf(k)} = ${cls.className}(${required.join(", ")})`,
    });
  }
  // result names already taken: cut and copy both make a "piece", so the second one is piece2
  const taken = new Set<string>();
  const fresh = (name: string) => {
    let out = name;
    for (let k = 2; taken.has(out); k++) out = `${name}${k}`;
    taken.add(out);
    return out;
  };
  for (const op of shown) {
    const m = usage.methods[op]!;
    const call = `${varOf(m.cls)}.${op}(${m.params.map(reword).join(", ")})`;
    const pair = catalog.pairResults?.[op]?.map(fresh);
    let code: string;
    if (pair?.length === 1) code = cpp ? `auto ${pair[0]} = ${call};` : `${pair[0]} = ${call}`;
    else if (pair)
      code = cpp
        ? `auto [${pair.join(", ")}] = ${call};`
        : `${pair.join(", ")} = ${call}`;
    else if (catalog.updateOps.has(op)) code = cpp ? `${call};` : call;
    else
      code = cpp
        ? `${typeOf(m.returns) || "auto"} ${op} = ${call};`
        : `${op} = ${call}`;
    const doc = [
      m.doc,
      catalog.updateOps.has(op)
        ? ""
        : (catalog.queryNote?.(template, op) ?? ""),
    ]
      .filter(Boolean)
      .join("; ");
    blocks.push({ comments: doc ? [reword(doc)] : [], code });
  }
  for (const p of printOps) blocks.push({ comments: [p.doc], code: p.code });

  return (
    <div className="border-b border-border px-4 py-3 text-xs">
      <p className="mb-1.5 font-semibold text-foreground">Usage</p>
      <pre className="overflow-x-auto rounded-md bg-card p-3 font-mono text-[11px] leading-relaxed text-foreground">
        {blocks.map((b, i) => (
          <span key={i}>
            {i > 0 && "\n"}
            {b.comments.map((c, j) => (
              <span key={j} className="text-muted-foreground">
                {c === "" ? "\n" : `${cm} ${c}\n`}
              </span>
            ))}
            {`${b.code}\n`}
          </span>
        ))}
      </pre>
    </div>
  );
}

const opName = (op: PickerOp) => op.signature.split("(")[0];
const opArgs = (op: PickerOp) => op.signature.slice(opName(op).length);

const TIER_STYLES: Record<TierKind, { label: string; badge: string }> = {
  common: {
    label: "Common",
    badge: "border-stone-300 bg-stone-100 text-stone-600",
  },
  uncommon: {
    label: "Uncommon",
    badge: "border-emerald-200 bg-emerald-50 text-emerald-700",
  },
  rare: { label: "Rare", badge: "border-amber-200 bg-amber-50 text-amber-700" },
  mod: { label: "% MOD", badge: "border-sky-200 bg-sky-50 text-sky-700" },
  bitOps: {
    label: "Bit ops",
    badge: "border-violet-200 bg-violet-50 text-violet-700",
  },
  topic: { label: "", badge: "border-stone-200 bg-white text-stone-500" },
};

function TierBadge({
  kind,
  label: labelOverride,
}: {
  kind: TierKind;
  label?: string;
}) {
  const { label: kindLabel, badge } = TIER_STYLES[kind];
  const label = labelOverride ?? kindLabel;
  return (
    <span
      className={`inline-flex items-center rounded-full border px-1.5 font-[family-name:var(--font-dm-sans)] text-[9px] font-bold uppercase leading-[14px] tracking-wider ${badge}`}
    >
      {label}
    </span>
  );
}

export function TemplatePicker<V extends PickerTemplate>({
  catalog,
}: {
  catalog: PickerCatalog<V>;
}) {
  const [selected, setSelected] = useState<Set<string>>(new Set());
  // per selected op, the most it may cost (a cost value); templates over any cap are left out
  const [caps, setCaps] = useState<Record<string, number>>({});
  const [openTemplate, setOpenTemplate] = useState<V | null>(null);
  const [openFillIn, setOpenFillIn] = useState<FillIn | null>(null);
  const [fillInMenu, setFillInMenu] = useState(false); // the "Generic seg trees" menu is open
  const [expanded, setExpanded] = useState<Set<string>>(new Set()); // collapsible groups clicked open
  const [sectionOf, setSectionOf] = useState<Record<string, string>>({}); // sectioned groups: the section shown
  const [openTypes, setOpenTypes] = useState<Map<string, number>>(new Map()); // result type -> left-out variants shown
  const [query, setQuery] = useState(""); // the search box: only ops whose name or description contains it
  // the bottom sheet (selection + templates) and its current height
  const sheetRef = useRef<HTMLElement>(null);
  const [sheetHeight, setSheetHeight] = useState(0);
  const [sheetHidden, setSheetHidden] = useState(false); // closed with its x; picking an op opens it again
  const sheetOpen = selected.size > 0 && !sheetHidden;
  useEffect(() => {
    const el = sheetRef.current;
    if (!sheetOpen || !el) return;
    const ro = new ResizeObserver(() => setSheetHeight(el.offsetHeight + 24));
    ro.observe(el);
    return () => ro.disconnect();
  }, [sheetOpen]);
  const { modes } = catalog;
  const storedMode = useSyncExternalStore(
    subscribeMode,
    () => modes.parse(readStored(modes.storageKey)),
    () => modes.parse(null),
  );
  const { flag } = catalog;
  const storedFlag = useSyncExternalStore(
    subscribeMode,
    () => !!flag && readStored(flag.storageKey) === "1",
    () => false,
  );
  // a box tied to the switch (2D: "(x, y) points" = every mode but the small grid) is on exactly in those modes
  const flagOn = flag?.onInModes ? flag.onInModes.includes(storedMode) : storedFlag;
  // a mode the ticked box rules out (2D: the small grid, under "(x, y) points") gives way to the box's own fallback
  const modeOff = (m: string) => flagOn && !!flag?.hidesModes?.includes(m);
  const mode = modeOff(storedMode) ? (flag?.fallbackMode ?? storedMode) : storedMode;
  const isDisabled = (id: string) => flagOn && !!flag?.disabledOps.has(id);
  const reword = (text: string) => (flagOn && flag?.rename ? flag.rename(text) : text);

  const toggle = (id: string) => {
    if (isDisabled(id)) return;
    setSheetHidden(false);
    if (selected.has(id)) setCap(id, null);
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  // the "with fixed MOD" checkbox under an op: selects the mod variant in place of the op (or back)
  const swapMod = (op: PickerOp, toMod: boolean) => {
    const v = op.modVariant;
    if (!v) return;
    const [from, to] = toMod ? [op.id, v.id] : [v.id, op.id];
    setSheetHidden(false);
    setCap(from, null);
    setSelected((prev) => {
      const next = new Set(prev);
      next.delete(from);
      next.add(to);
      return next;
    });
  };

  const allOps = catalog.opGroups.flatMap((g) => g.tiers.flatMap(tierOps));
  // ops the checkbox disabled stay remembered but drop out of the selection while it is on
  const active = new Set([...selected].filter((id) => !isDisabled(id)));
  const selectedOps = allOps.filter((op) => active.has(op.id));
  const activeCaps = Object.fromEntries(
    Object.entries(caps).filter(([op]) => active.has(op)),
  );
  const uncapped = matchTemplates(catalog, active, mode, flagOn);
  const capped = uncapped.filter((m) => withinCaps(m.template, activeCaps));
  // matches come best first; each type's left-out variants are counted on its first card: those a shown one beats,
  // and real trade-offs past the per-type limit
  const hidden = new Map<string, number>();
  const overflow = new Map<string, number>();
  const shownOf = new Map<string, typeof capped>();
  const kept = catalog.perType
    ? capped.filter((m) => {
        const type = m.template.dataStructureType;
        const shown = shownOf.get(type) ?? [];
        // s beats m: no slower on a selected op (with as sure a bound), no more memory or build, and nothing else m
        // is better at
        const covered = shown.some(
          (s) =>
            s.costs.every((c, k) => c.value <= m.costs[k].value && noWeaker(c.cost, m.costs[k].cost)) &&
            memoryValue(s.template.memory) <= memoryValue(m.template.memory) &&
            costValue(s.template.build) <= costValue(m.template.build) &&
            (catalog.noWorse?.(s.template, m.template) ?? true),
        );
        if (covered || shown.length >= catalog.perType!) {
          const into = covered ? hidden : overflow;
          into.set(type, (into.get(type) ?? 0) + 1);
          return false;
        }
        shownOf.set(type, [...shown, m]);
        return true;
      })
    : capped;
  // a type clicked open shows the variants it left out, MORE_STEP more per click, right after its last shown card
  // (best first)
  const MORE_STEP = 10;
  const keptSet = new Set(kept);
  const lastShown = new Map([...shownOf].map(([type, shown]) => [type, shown[shown.length - 1]]));
  const leftOut = (type: string) => capped.filter((x) => x.template.dataStructureType === type && !keptSet.has(x));
  const matches = kept.flatMap((m) => {
    const type = m.template.dataStructureType;
    if (!openTypes.has(type) || lastShown.get(type) !== m) return [m];
    return [m, ...leftOut(type).slice(0, openTypes.get(type))];
  });
  const fullView = openTypes.size > 0;
  const showMore = (type: string) =>
    setOpenTypes((prev) => new Map(prev).set(type, (prev.get(type) ?? 0) + MORE_STEP));
  const showFewer = (type: string) =>
    setOpenTypes((prev) => {
      const next = new Map(prev);
      next.delete(type);
      return next;
    });
  // the "+N more" / "Show fewer" links of a type: under its first card, or at the bottom of its column in the full view
  const moreLinks = (type: string) => {
    const total = (hidden.get(type) ?? 0) + (overflow.get(type) ?? 0);
    const left = total - Math.min(openTypes.get(type) ?? 0, total);
    if (total === 0) return null;
    const step = Math.min(MORE_STEP, left);
    const link = "block text-left text-[11px] leading-snug text-primary hover:underline";
    return (
      <span className="mt-1 flex flex-wrap gap-x-3">
        {left > 0 && (
          <button type="button" onClick={() => showMore(type)} className={link}>
            +{step} more {step === 1 ? "variant" : "variants"}
            {left > step && ` (${left} left)`}
          </button>
        )}
        {openTypes.has(type) && (
          <button type="button" onClick={() => showFewer(type)} className={link}>
            Show fewer
          </button>
        )}
      </span>
    );
  };
  const firstOfType = (t: V) =>
    shownOf.get(t.dataStructureType)?.[0]?.template === t;
  // an op's choices come from the templates the other ops' caps allow, so every choice changes the result
  const choicesFor = (op: string) =>
    capChoices(
      uncapped.filter((m) =>
        withinCaps(
          m.template,
          Object.fromEntries(
            Object.entries(activeCaps).filter(([o]) => o !== op),
          ),
        ),
      ),
      op,
    );
  const setCap = (op: string, cap: number | null) =>
    setCaps((prev) => {
      const next = { ...prev };
      if (cap === null) delete next[op];
      else next[op] = cap;
      return next;
    });

  // one result card (i: its rank among all matches, 0 = best)
  const renderCard = ({ template, extra, costs }: (typeof matches)[number], i: number) => {
    const layout = catalog.layoutLabel(template.memory);
    return (
      <li
        key={`${template.folder}/${template.file}`}
        className="flex w-[26rem] flex-shrink-0 flex-col"
      >
        <button
          type="button"
          onClick={() => setOpenTemplate(template)}
          // start fetching its code (in the language the drawer will show) before the click
          onMouseEnter={() => {
            const pref: TemplateLang = "py";
            const l = template.langs.includes(pref)
              ? pref
              : template.langs[0];
            loadText(
              codeUrl(
                catalog,
                template.folder,
                `${template.file}.${l}`,
              ),
            ).catch(() => {});
          }}
          className="flex w-full flex-1 flex-col justify-start rounded-lg border border-border bg-background px-2.5 py-1.5 text-left transition-colors hover:border-primary/50"
        >
          <span className="flex items-start justify-between gap-2">
            <span className="text-xs font-medium text-foreground">
              {catalog.kindLabel(template)}
            </span>
            {i === 0 && (
              <span className="shrink-0 whitespace-nowrap rounded-full bg-primary/15 px-1.5 py-0.5 text-[10px] font-semibold text-primary">
                Best match
              </span>
            )}
          </span>
          {/* costs as one wrapped line of "op cost" pairs */}
          <span className="mt-1 flex flex-wrap gap-x-3 text-[11px] leading-snug">
            {costs.map((c) => (
              <span key={c.op}>
                <span className="font-mono text-muted-foreground">
                  {c.op}
                </span>{" "}
                <span className="text-foreground">
                  {formatCost(c.cost)}
                </span>
              </span>
            ))}
            <span>
              <span className="font-mono text-muted-foreground">
                build
              </span>{" "}
              <span className="text-foreground">
                {formatCost(template.build)}
                {(() => {
                  const alt = catalog.variant?.of(template);
                  return alt?.build &&
                    [...active].every((op) =>
                      alt.operations?.includes(op),
                    )
                    ? ` / ${formatCost(alt.build)}`
                    : "";
                })()}
              </span>
            </span>
          </span>
          {/* memory on one line: the total, then each group's arrays */}
          <span className="mt-1 block text-[11px] leading-snug text-muted-foreground">
            Memory{" "}
            <span className="text-foreground">
              {formatMemoryOf(
                template.memory,
                template.memory.total,
              )}
            </span>
            {layout && ` (${layout})`}
            {catalog
              .memoryGroups(template)
              .map(
                ({ id, label }) =>
                  ` · ${label}: ${
                    template.memory[id].arrays
                      .map((a) => a.name)
                      .join(", ") || "none"
                  }`,
              )
              .join("")}
          </span>
          {extra.length > 0 && (
            <span
              title={extra.join(", ")}
              className="mt-1 line-clamp-2 text-[11px] leading-snug text-muted-foreground"
            >
              Also: {extra.join(", ")}
            </span>
          )}
        </button>
        {!fullView && firstOfType(template) && moreLinks(template.dataStructureType)}
      </li>
    );
  };
  // once a type is clicked open the sheet fills the screen: one column per type (in rank order), each scrolling down
  const columns = [...new Set(matches.map((m) => m.template.dataStructureType))].map((type) =>
    matches.filter((m) => m.template.dataStructureType === type),
  );

  // one op group's card (shared by the plain grid and the tabbed pane)
  const renderGroup = (group: PickerOpGroup) => {
      // while searching: only the matching ops, groups without one hidden, collapsed groups open
      const q = query.trim().toLowerCase();
      const tiers = q
        ? group.tiers
            .map((t) => ({
              ...t,
              ops: t.ops.filter((op) =>
                `${op.signature} ${op.description}`
                  .toLowerCase()
                  .includes(q),
              ),
            }))
            .filter((t) => t.ops.length > 0)
        : group.tiers;
      if (q && tiers.length === 0) return null;
      const closed = !q && group.collapsible && !expanded.has(group.id);
      // tiers with a section go behind a switch (one section at a time); tiers without one always show, above it. While
      // searching, every match shows, headed by its section
      const sections = [...new Set(group.tiers.flatMap((t) => (t.section ? [t.section] : [])))];
      const section = sectionOf[group.id] ?? sections[0];
      const always = tiers.filter((t) => !t.section);
      const shownTiers = [
        ...always,
        ...(q
          ? tiers
              .filter((t) => t.section)
              .map((t) => ({
                ...t,
                kind: t.kind === "common" ? ("topic" as const) : t.kind,
                label: t.label ? `${t.section} · ${t.label}` : t.section,
              }))
          : tiers.filter((t) => t.section && t.section === section)),
      ];
      const sectionSwitch =
        sections.length > 0 && !q ? (
          <div key="section-switch" role="tablist" className={`col-span-3 flex flex-wrap gap-1 px-2 pb-1 ${always.length ? "mt-3" : ""}`}>
            {sections.map((s) => {
              const n = group.tiers
                .filter((t) => t.section === s)
                .reduce((k, t) => k + tierOps(t).filter((o) => active.has(o.id)).length, 0);
              const on = s === section;
              return (
                <button
                  key={s}
                  type="button"
                  role="tab"
                  aria-selected={on}
                  onClick={() => setSectionOf((prev) => ({ ...prev, [group.id]: s }))}
                  className={`rounded-md border px-2 py-0.5 text-xs font-medium transition-colors ${
                    on ? "border-primary bg-primary/10 text-foreground" : "border-border text-muted-foreground hover:text-foreground"
                  }`}
                >
                  {s}
                  {n > 0 && <span className="ml-1.5 rounded bg-primary/15 px-1 text-[10px] text-primary">{n} selected</span>}
                </button>
              );
            })}
          </div>
        ) : null;
      const picked = group.tiers.reduce(
        (n, t) => n + tierOps(t).filter((op) => active.has(op.id)).length,
        0,
      );
      const heading = (
        <>
          <h2 className="flex items-center gap-1.5 text-sm font-semibold text-foreground">
            {group.collapsible && (
              <span
                aria-hidden
                className={`inline-block text-[10px] text-muted-foreground transition-transform ${closed ? "" : "rotate-90"}`}
              >
                ▶
              </span>
            )}
            {group.title}
            {group.note && <span className="text-xs font-normal text-muted-foreground">{reword(group.note)}</span>}
            {closed && picked > 0 && (
              <span className="rounded bg-primary/15 px-1.5 py-0.5 text-[11px] font-medium text-primary">
                {picked} selected
              </span>
            )}
          </h2>
        </>
      );
      return (
        <section
          key={group.id}
          className="mb-3 break-inside-avoid rounded-xl border border-border bg-card px-3 py-2.5"
        >
          {group.collapsible ? (
            <button
              type="button"
              aria-expanded={!closed}
              onClick={() =>
                setExpanded((prev) => {
                  const next = new Set(prev);
                  if (next.has(group.id)) next.delete(group.id);
                  else next.add(group.id);
                  return next;
                })
              }
              className={`flex w-full items-baseline justify-between gap-3 text-left ${closed ? "" : "mb-1.5"}`}
            >
              {heading}
            </button>
          ) : (
            <div className="mb-1.5 flex items-baseline justify-between gap-3">
              {heading}
            </div>
          )}
          {!closed && (
            <div className="-mx-2 grid grid-cols-[auto_auto_minmax(0,1fr)]">
              {shownTiers.flatMap((tier, tierIdx) => {
                // a collapsible tier is just its header until clicked open (always open while searching)
                const tierKey = `${group.id}/${tier.section ?? ""}/${tier.label ?? tier.kind}`;
                const tierClosed = !q && !!tier.collapsible && !expanded.has(tierKey);
                const tierPicked = tierClosed ? tierOps(tier).filter((op) => active.has(op.id)).length : 0;
                return [
                tierIdx === always.length ? sectionSwitch : null,
                // a "topic" tier with no label is just the group's list: no header
                // the "common" tier is just the top of the list (no header); a "topic" tier with no label too
                tier.kind === "common" ||
                (tier.kind === "topic" && !tier.label) ? null : tier.collapsible && !q ? (
                  <h3 key={tier.label ?? tier.kind} className={`col-span-3 px-2 ${tierIdx === 0 ? "" : "mt-1.5"}`}>
                    <button
                      type="button"
                      aria-expanded={!tierClosed}
                      onClick={() =>
                        setExpanded((prev) => {
                          const next = new Set(prev);
                          if (next.has(tierKey)) next.delete(tierKey);
                          else next.add(tierKey);
                          return next;
                        })
                      }
                      className="flex w-full items-center gap-2 text-left"
                    >
                      <span
                        aria-hidden
                        className={`inline-block text-[9px] text-muted-foreground transition-transform ${tierClosed ? "" : "rotate-90"}`}
                      >
                        ▶
                      </span>
                      <TierBadge kind={tier.kind} label={tier.label} />
                      {tierPicked > 0 && (
                        <span className="rounded bg-primary/15 px-1.5 text-[10px] font-medium text-primary">{tierPicked} selected</span>
                      )}
                      <span aria-hidden className="h-px flex-1 bg-gradient-to-r from-border to-transparent" />
                    </button>
                  </h3>
                ) : (
                  <h3
                    key={tier.label ?? tier.kind}
                    className={`col-span-3 flex items-center gap-2 px-2 ${tierIdx === 0 ? "" : "mt-1.5"}`}
                  >
                    <TierBadge kind={tier.kind} label={tier.label} />
                    <span
                      aria-hidden
                      className="h-px flex-1 bg-gradient-to-r from-border to-transparent"
                    />
                  </h3>
                ),
                ...(tierClosed ? [] : tier.ops).flatMap((base, opIdx, tierList) => {
                  // with a mod variant, the row stands for whichever of the two is picked (the checkbox says which)
                  const modOn = !!base.modVariant && selected.has(base.modVariant.id);
                  const op = modOn ? base.modVariant! : base;
                  const off = isDisabled(op.id);
                  const isOn = active.has(op.id);
                  const row = (
                    <button
                      key={op.id}
                      type="button"
                      aria-pressed={isOn}
                      disabled={off}
                      onClick={() => toggle(op.id)}
                      title={off ? flag?.disabledTitle : op.signature}
                      className={`relative col-span-3 grid grid-cols-subgrid items-baseline gap-x-2 rounded-md py-0.5 pr-2 text-left transition-colors ${base.indent ? "pl-6" : "pl-2"} ${
                        off
                          ? "cursor-not-allowed opacity-35"
                          : isOn
                            ? "bg-primary/15"
                            : "hover:bg-muted"
                      }`}
                    >
                      <span
                        aria-hidden
                        className={`relative top-0.5 flex h-3.5 w-3.5 items-center justify-center self-start rounded-sm border text-[9px] leading-none ${
                          isOn
                            ? "border-primary bg-primary text-primary-foreground"
                            : "border-border bg-background"
                        }`}
                      >
                        {isOn ? "✓" : ""}
                      </span>
                      {tierList[opIdx + 1]?.indent && (
                        // a thin dashed elbow from this checkbox down to the indented op's checkbox under it
                        <span
                          aria-hidden
                          className="pointer-events-none absolute left-[15px] top-[19px] -bottom-[11px] w-[9px] rounded-bl-sm border-b border-l border-dashed border-muted-foreground/50"
                        />
                      )}
                      <span
                        className={`whitespace-nowrap font-mono text-xs ${isOn ? "font-medium text-primary" : "text-foreground"}`}
                      >
                        {opName(op)}
                        <span className="font-normal text-muted-foreground">
                          {reword(opArgs(op))}
                        </span>
                      </span>
                      <span className="min-w-0 text-[11px] leading-snug text-muted-foreground">
                        {reword(op.description)}
                      </span>
                    </button>
                  );
                  if (!base.modVariant) return [row];
                  return [
                    row,
                    <label
                      key={`${base.id}-mod`}
                      className="col-span-3 -mt-0.5 mb-0.5 flex w-fit cursor-pointer items-center gap-1.5 pl-[30px] text-[11px] text-muted-foreground hover:text-foreground"
                    >
                      <input
                        type="checkbox"
                        checked={modOn}
                        onChange={(e) => swapMod(base, e.target.checked)}
                        className="h-3 w-3 accent-primary"
                      />
                      with fixed MOD
                    </label>,
                  ];
                }),
                ];
              })}
            </div>
          )}
        </section>
      );
  };

  return (
    <main className="mx-auto max-w-[1800px] px-6 pb-16 pt-16 font-[family-name:var(--font-dm-sans)]">
      {/* the tab row and the selection stay put; only the operations scroll */}
      <div className="sticky top-16 z-30 -mx-6 bg-background px-6 pt-2">
        <h1 className="sr-only">{catalog.title}</h1>
        <PickerTabs>
          <>
            {catalog.siblings && (
              <div className="flex overflow-hidden rounded-md border border-border text-xs font-medium" role="group" aria-label="Dimensions">
                {catalog.siblings.map((s) => (
                  <Link
                    key={s.href}
                    href={s.href}
                    aria-current={s.current ? "page" : undefined}
                    className={`px-3 py-1.5 transition-colors ${s.current ? "bg-primary text-primary-foreground" : "text-foreground hover:bg-muted"}`}
                  >
                    {s.label}
                  </Link>
                ))}
              </div>
            )}
            {catalog.fillIns && catalog.fillIns.length > 0 && (
              <div className="relative">
                <button
                  type="button"
                  aria-expanded={fillInMenu}
                  onClick={() => setFillInMenu((o) => !o)}
                  className="rounded-md border border-border px-3 py-1.5 text-xs font-medium text-foreground transition-colors hover:bg-muted"
                >
                  {catalog.fillInsLabel ?? "Generic seg trees"} ▾
                </button>
                {fillInMenu && (
                  <>
                    <button
                      type="button"
                      aria-label="Close menu"
                      onClick={() => setFillInMenu(false)}
                      className="fixed inset-0 z-40 cursor-default"
                    />
                    <ul className="absolute right-0 z-50 mt-1 w-60 overflow-hidden rounded-md border border-border bg-background py-1 shadow-lg">
                      {catalog.fillIns.map((f) => (
                        <li key={f.file}>
                          <button
                            type="button"
                            onClick={() => {
                              setOpenFillIn(f);
                              setFillInMenu(false);
                            }}
                            className="block w-full px-3 py-2 text-left hover:bg-muted"
                          >
                            <span className="block text-xs font-medium text-foreground">{f.label}</span>
                          </button>
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </div>
            )}
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search operations…"
              aria-label="Search operations"
              className="w-56 rounded-md border border-border bg-background px-3 py-1.5 text-xs text-foreground placeholder:text-muted-foreground focus:border-primary focus:outline-none"
            />
            {flag && (
              <label
                title={flag.title}
                className="flex cursor-pointer items-center gap-1.5 rounded-md border border-border px-3 py-1.5 text-xs font-medium text-foreground hover:bg-muted"
              >
                <input
                  type="checkbox"
                  checked={flagOn}
                  onChange={(e) =>
                    flag.onInModes
                      ? writeStored(modes.storageKey, e.target.checked ? flag.onInModes[0] : (flag.offMode ?? storedMode))
                      : writeStored(flag.storageKey, e.target.checked ? "1" : "0")
                  }
                  className="accent-primary"
                />
                {flag.label}
              </label>
            )}
            {/* (a single option is no choice: the switch is left out) */}
            {modes.options.length > 1 && (
            <div
              className="flex overflow-hidden rounded-md border border-border text-xs font-medium"
              role="radiogroup"
              aria-label={modes.ariaLabel}
            >
              {modes.options.filter((o) => !modeOff(o.mode)).map((o) => (
                <button
                  key={o.mode}
                  type="button"
                  role="radio"
                  aria-checked={mode === o.mode}
                  title={o.title}
                  onClick={() => writeStored(modes.storageKey, o.mode)}
                  className={`px-3 py-1.5 transition-colors ${
                    mode === o.mode
                      ? "bg-primary text-primary-foreground"
                      : "text-foreground hover:bg-muted"
                  }`}
                >
                  {o.label}
                </button>
              ))}
            </div>
            )}
            <button
              type="button"
              onClick={() => setSelected(new Set())}
              disabled={selectedOps.length === 0}
              className="rounded-md border border-border px-3 py-1.5 text-xs font-medium text-foreground transition-colors hover:bg-muted disabled:cursor-default disabled:opacity-40 disabled:hover:bg-transparent"
            >
              Unselect all
            </button>
          </>
        </PickerTabs>
      </div>

      {catalog.pane ? (
        <OpPane pane={catalog.pane} opGroups={catalog.opGroups} renderGroup={renderGroup} active={active} query={query} />
      ) : (
        <div className="columns-1 gap-3 md:columns-2 xl:columns-3">{catalog.opGroups.map(renderGroup)}</div>
      )}

      {catalog.planned && catalog.planned.length > 0 && (
        <p className="mt-4 text-xs text-muted-foreground">
          <span className="font-medium">Still to add:</span> {catalog.planned.join(" · ")}
        </p>
      )}

      {/* room below the content for the bottom sheet, so it can always be scrolled clear of it */}
      {sheetOpen && <div aria-hidden style={{ height: sheetHeight }} />}
      {selected.size > 0 && sheetHidden && (
        <button
          type="button"
          onClick={() => setSheetHidden(false)}
          className="fixed bottom-0 left-1/2 z-40 -translate-x-1/2 rounded-t-lg border border-b-0 border-border bg-card px-4 py-1.5 text-xs font-medium text-foreground shadow-[0_-4px_16px_rgba(0,0,0,0.10)] hover:bg-muted"
        >
          ▲ {selectedOps.length} selected · {matches.length} template
          {matches.length === 1 ? "" : "s"}
        </button>
      )}
      {sheetOpen && (
        <section
          ref={sheetRef}
          className={`fixed inset-x-3 bottom-0 z-40 mx-auto max-w-[1760px] rounded-t-xl border border-b-0 border-border bg-card px-4 pb-3 pt-3 shadow-[0_-8px_30px_rgba(0,0,0,0.12)] ${
            fullView ? "top-20 flex flex-col overflow-hidden" : "max-h-[45vh] overflow-y-auto"
          }`}
        >
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
            <h2 className="text-sm font-semibold text-foreground">
              Selection
              {selectedOps.length > 0 && (
                <span className="ml-1.5 font-normal text-muted-foreground">
                  {selectedOps.length}
                </span>
              )}
            </h2>
            {selectedOps.length > 0 && (
              <ul className="flex flex-wrap gap-2">
                {selectedOps.map((op) => {
                  const cap = activeCaps[op.id];
                  let choices = choicesFor(op.id);
                  // (a cap the other caps have since ruled out stays listed, so the dropdown still shows it)
                  if (cap !== undefined && !choices.some(([v]) => v === cap))
                    choices = [
                      ...choices,
                      capChoices(uncapped, op.id).find(([v]) => v === cap) ?? [
                        cap,
                        "?",
                      ],
                    ].sort((a, b) => a[0] - b[0]);
                  return (
                    <li
                      key={op.id}
                      className="inline-flex items-center gap-2 rounded-md border border-border bg-background px-2 py-1"
                    >
                      <code className="font-mono text-xs text-foreground">
                        {reword(op.signature)}
                      </code>
                      {(choices.length > 1 || op.id in activeCaps) && (
                        <select
                          value={activeCaps[op.id] ?? ""}
                          onChange={(e) =>
                            setCap(
                              op.id,
                              e.target.value === ""
                                ? null
                                : Number(e.target.value),
                            )
                          }
                          aria-label={`Most ${opName(op)} may cost`}
                          className={`flex-shrink-0 rounded border border-border bg-background px-1 py-0.5 font-mono text-[11px] ${
                            op.id in activeCaps
                              ? "text-foreground"
                              : "text-muted-foreground"
                          }`}
                        >
                          <option value="">any cost</option>
                          {choices.map(([value, cost]) => (
                            <option key={value} value={value}>
                              ≤ {formatCost(cost)}
                            </option>
                          ))}
                        </select>
                      )}
                      <button
                        type="button"
                        onClick={() => toggle(op.id)}
                        aria-label={`Remove ${opName(op)}`}
                        className="flex-shrink-0 text-sm leading-none text-muted-foreground hover:text-foreground"
                      >
                        ×
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
            {selectedOps.length > 0 && (
              <button
                type="button"
                onClick={() => {
                  setSelected(new Set());
                  setCaps({});
                }}
                className="text-xs text-muted-foreground underline-offset-4 hover:text-foreground hover:underline"
              >
                Clear
              </button>
            )}
            {fullView && (
              <button
                type="button"
                onClick={() => setOpenTypes(new Map())}
                title="Back to the short row of best variants"
                className="ml-auto rounded-md border border-border px-2.5 py-1 text-xs text-foreground hover:bg-muted"
              >
                Collapse all
              </button>
            )}
            <button
              type="button"
              onClick={() => setSheetHidden(true)}
              aria-label="Close the templates panel"
              title="Close (pick an op to open it again)"
              className={`${fullView ? "" : "ml-auto "}flex h-8 w-8 items-center justify-center rounded-md text-2xl leading-none text-muted-foreground transition-colors hover:bg-muted hover:text-foreground`}
            >
              ×
            </button>
          </div>

          <div className={`mt-2 border-t border-border pt-2 ${fullView ? "flex min-h-0 flex-1 flex-col" : ""}`}>
            <h2 className="text-sm font-semibold text-foreground">
              Templates
              {matches.length > 0 && (
                <span className="ml-1.5 font-normal text-muted-foreground">
                  {matches.length}
                  {capped.length > matches.length &&
                    ` (best of ${capped.length} variants)`}
                </span>
              )}
            </h2>
            {selected.size === 0 ? (
              <p className="mt-1 text-xs text-muted-foreground">
                Pick operations to see templates that cover them.
              </p>
            ) : matches.length === 0 ? (
              <p className="mt-1 text-xs text-muted-foreground">
                No template covers this selection yet.
              </p>
            ) : (
              fullView ? (
                <div className="mt-2 flex min-h-0 flex-1 items-start gap-3 overflow-auto pb-2">
                  {columns.map((col) => (
                    <div key={col[0].template.dataStructureType} className="flex flex-shrink-0 flex-col">
                      <ul className="flex flex-col gap-3">{col.map((m) => renderCard(m, matches.indexOf(m)))}</ul>
                      {moreLinks(col[0].template.dataStructureType)}
                    </div>
                  ))}
                </div>
              ) : (
                <ul className="mt-2 flex gap-3 overflow-x-auto pb-2">{matches.map(renderCard)}</ul>
              )
            )}
          </div>
        </section>
      )}

      {openTemplate && (
        <CodeDrawer
          key={`${openTemplate.folder}/${openTemplate.file}`}
          catalog={catalog}
          template={openTemplate}
          selected={selected}
          flagOn={flagOn}
          onClose={() => setOpenTemplate(null)}
        />
      )}
      {openFillIn && (
        <FillInDrawer
          key={openFillIn.file}
          catalog={catalog}
          fillIn={openFillIn}
          onClose={() => setOpenFillIn(null)}
        />
      )}
    </main>
  );
}

// A templates tab without a picker (Misc., Golden References): sections of cards, each opening the same drawer as the
// pickers' fill-ins, and a "still to add" note under them.
export function MiscTemplates({
  title,
  sections,
  publicBase,
  planned = [],
}: {
  title: string;
  sections: MiscSection[];
  publicBase: string;
  planned?: string[];
}) {
  const [open, setOpen] = useState<FillIn | null>(null);
  useState(() => pageFlags.clear()); // once per visit, before the cards render: every checkbox starts off
  return (
    <main className="mx-auto max-w-[1800px] px-6 pb-16 pt-16 font-[family-name:var(--font-dm-sans)]">
      <div className="sticky top-16 z-30 -mx-6 bg-background px-6 pt-2">
        <h1 className="sr-only">{title}</h1>
        <PickerTabs />
      </div>
      {sections.map((section) => (
        <section key={section.title} className="mb-6">
          <h2 className="mb-2 text-sm font-semibold text-foreground">{section.title}</h2>
          <div className="flex flex-wrap gap-3">
            {section.items.map((f) => (
              <MiscCard key={`${f.folder}/${f.file}/${f.label}`} item={f} onOpen={() => setOpen(f)} />
            ))}
          </div>
          {section.custom && <div className={section.items.length ? "mt-3" : ""}>{section.custom}</div>}
        </section>
      ))}
      {planned.length > 0 && (
        <p className="mt-4 text-xs text-muted-foreground">
          <span className="font-medium">Still to add:</span> {planned.join(" · ")}
        </p>
      )}
      {open && <FillInDrawer key={open.file} catalog={{ publicBase }} fillIn={open} onClose={() => setOpen(null)} />}
    </main>
  );
}

// a Misc card: its label (the variant's while ticked), opening the drawer; a card with a variant shows its checkbox
function MiscCard({ item, onOpen }: { item: FillIn; onOpen: () => void }) {
  const [on, choose] = usePageFlag(item.variant?.storageKey ?? "");
  const f = withVariant(item, on);
  return (
    <div className="rounded-lg border border-border bg-card transition-colors hover:border-primary">
      <button type="button" onClick={onOpen} className="block w-full p-3 text-left">
        <span className="block text-sm font-medium text-foreground">{f.label}</span>
        {f.title && <span className="mt-1 block text-xs leading-snug text-muted-foreground">{f.title}</span>}
      </button>
      {item.variant && (
        <label title={item.variant.title} className="-mt-1 flex w-fit cursor-pointer items-center gap-1.5 px-3 pb-2.5 text-xs text-muted-foreground">
          <input type="checkbox" checked={on} onChange={(e) => choose(e.target.checked)} className="accent-primary" />
          {item.variant.label}
        </label>
      )}
    </div>
  );
}
