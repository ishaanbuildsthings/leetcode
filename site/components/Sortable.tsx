"use client";

// A vertical list you reorder by dragging a handle. The dragged row lifts and follows the pointer, the others slide
// out of its way, and on release it settles into its new slot before the order is committed. Plain pointer events
// (mouse, touchpad, touch), no library. Lists can nest: each Sortable only moves its own rows.

import { useRef, useState, type ReactNode } from "react";

// step: how far the other rows move to make room (the dragged row's height plus the gap)
type Drag = { from: number; dy: number; to: number; settling: boolean; step: number };

const HANDLE = { "data-drag-handle": true } as const;

// while dragging: no text selection, and the grabbing cursor everywhere
const grabbing = (on: boolean) => {
  document.body.style.userSelect = on ? "none" : "";
  document.body.style.cursor = on ? "grabbing" : "";
};

export function Sortable<T>({
  items,
  id,
  onReorder,
  render,
  gap = 12,
}: {
  items: T[];
  id: (item: T) => number | string;
  onReorder: (items: T[]) => void;
  // handle: spread onto the element you drag by
  render: (item: T, handle: { "data-drag-handle": true }, index: number) => ReactNode;
  gap?: number; // px between rows
}) {
  const rows = useRef<(HTMLDivElement | null)[]>([]);
  const [drag, setDrag] = useState<Drag | null>(null);
  const live = useRef<Drag | null>(null);
  const set = (d: Drag | null) => {
    live.current = d;
    setDrag(d);
  };

  const start = (from: number, e: React.PointerEvent) => {
    if (live.current || e.button !== 0) return;
    e.preventDefault();
    e.stopPropagation(); // (the innermost list claims it, when lists nest)
    const heights = rows.current.slice(0, items.length).map((r) => r?.getBoundingClientRect().height ?? 0);
    const tops: number[] = [];
    heights.forEach((h, i) => tops.push(i ? tops[i - 1] + heights[i - 1] + gap : 0));
    const startY = e.clientY;
    // its slot: going down, past every row whose middle its bottom edge has passed; going up, past every row whose
    // middle its top edge has passed (so a tall row doesn't have to travel half its height first)
    const slot = (dy: number) => {
      const top = tops[from] + dy, bottom = top + heights[from];
      let to = from;
      for (let i = from + 1; i < items.length && bottom > tops[i] + heights[i] / 2; i++) to = i;
      for (let i = from - 1; i >= 0 && top < tops[i] + heights[i] / 2; i--) to = i;
      return to;
    };
    const step = heights[from] + gap;
    set({ from, dy: 0, to: from, settling: false, step });
    grabbing(true);
    const move = (ev: PointerEvent) => {
      const dy = ev.clientY - startY;
      set({ from, dy, to: slot(dy), settling: false, step });
    };
    const up = () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
      grabbing(false);
      const d = live.current;
      if (!d) return;
      // glide into the slot, then commit the new order with no transforms left
      set({ ...d, dy: tops[d.to] + (d.to > from ? heights[d.to] - heights[from] : 0) - tops[from], settling: true });
      setTimeout(() => {
        if (d.to !== from) {
          const next = [...items];
          next.splice(d.to, 0, next.splice(from, 1)[0]);
          onReorder(next);
        }
        set(null);
      }, 160);
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
  };

  // how far a row that isn't being dragged moves: one dragged row's height (plus the gap) up or down, or not at all
  const shift = (i: number) => {
    if (!drag || i === drag.from) return 0;
    if (drag.from < i && i <= drag.to) return -drag.step;
    if (drag.to <= i && i < drag.from) return drag.step;
    return 0;
  };

  return (
    <div className="flex flex-col" style={{ gap }}>
      {items.map((item, i) => {
        const dragged = drag?.from === i;
        return (
          <div
            key={id(item)}
            onPointerDown={(e) => {
              if ((e.target as HTMLElement).closest("[data-drag-handle]")?.closest("[data-sortable-row]") === e.currentTarget) start(i, e);
            }}
            data-sortable-row
            ref={(el) => {
              rows.current[i] = el;
            }}
            style={{
              transform: `translateY(${dragged ? drag!.dy : shift(i)}px)${dragged && !drag!.settling ? " scale(1.015)" : ""}`,
              transition: dragged && !drag!.settling ? "none" : drag ? "transform 160ms ease" : "none",
              position: "relative",
              zIndex: dragged ? 20 : undefined,
            }}
            className={dragged && !drag!.settling ? "rounded-md shadow-lg ring-1 ring-[hsl(var(--primary))]/40" : ""}
          >
            {render(item, HANDLE, i)}
          </div>
        );
      })}
    </div>
  );
}
