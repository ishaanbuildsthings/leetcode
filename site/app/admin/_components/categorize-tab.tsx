"use client";

import { useState } from "react";
import Link from "next/link";
import { trpc } from "../../providers";

const leetcodeSearchUrl = (number: number) =>
  `https://leetcode.com/problemset/?search=${number}`;

export function CategorizeTab() {
  const { data, isLoading, error, refetch, isFetching } = trpc.problem.uncategorizedLeetcode.useQuery(
    undefined,
    { refetchOnWindowFocus: false }
  );
  const [copied, setCopied] = useState<string | null>(null);

  const copy = async (text: string, label: string) => {
    await navigator.clipboard.writeText(text);
    setCopied(label);
    setTimeout(() => setCopied(null), 1200);
  };

  if (isLoading) return <div className="text-gray-500">Loading solved problems from GitHub…</div>;
  if (error) return <div className="text-red-600">Error: {error.message}</div>;
  if (!data) return null;

  const { solvedCount, categorizedCount, notInDb, untagged } = data;
  const percent = solvedCount === 0 ? 0 : Math.round((categorizedCount / solvedCount) * 100);

  return (
    <div className="space-y-8">
      <div className="bg-white p-4 rounded-lg shadow">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-lg font-semibold text-gray-900">
              {categorizedCount} / {solvedCount} solved Leetcode problems categorized ({percent}%)
            </div>
            <div className="text-sm text-gray-500">
              Solved = has a solution file in problems/Leetcode on GitHub main (cached ~5 min, so push first).
            </div>
          </div>
          <button
            onClick={() => refetch()}
            disabled={isFetching}
            className="px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 text-white rounded-md disabled:opacity-50"
          >
            {isFetching ? "Refreshing…" : "Refresh"}
          </button>
        </div>
        <div className="mt-3 h-2 bg-gray-200 rounded">
          <div className="h-2 bg-green-500 rounded" style={{ width: `${percent}%` }} />
        </div>
      </div>

      <section>
        <div className="flex items-center gap-3 mb-3">
          <h2 className="text-xl font-bold text-gray-900">Not in DB yet ({notInDb.length})</h2>
          {notInDb.length > 0 && (
            <button
              onClick={() => copy(notInDb.map((p) => p.number).join(", "), "all")}
              className="text-sm text-blue-600 hover:text-blue-700"
            >
              {copied === "all" ? "Copied!" : "Copy all numbers"}
            </button>
          )}
        </div>
        {notInDb.length === 0 ? (
          <div className="text-green-700">Everything you&apos;ve solved is in the DB 🎉</div>
        ) : (
          <div className="bg-white rounded-lg shadow divide-y divide-gray-100">
            {notInDb.map((p) => (
              <div key={p.number} className="flex items-center gap-4 px-4 py-2 text-sm">
                <button
                  onClick={() => copy(String(p.number), String(p.number))}
                  title="Copy number"
                  className="w-16 text-left font-mono font-semibold text-gray-900 hover:text-blue-600"
                >
                  {copied === String(p.number) ? "✓" : p.number}
                </button>
                <span className="flex-1 text-gray-700 truncate">{p.title}</span>
                <span className="text-xs text-gray-400">
                  {p.files.map((f) => f.split(".").pop()).join(", ")}
                </span>
                <a
                  href={leetcodeSearchUrl(p.number)}
                  target="_blank"
                  rel="noreferrer"
                  className="text-blue-600 hover:text-blue-700"
                >
                  Leetcode ↗
                </a>
              </div>
            ))}
          </div>
        )}
      </section>

      {untagged.length > 0 && (
        <section>
          <h2 className="text-xl font-bold text-gray-900 mb-3">In DB but no tags ({untagged.length})</h2>
          <div className="bg-white rounded-lg shadow divide-y divide-gray-100">
            {untagged.map((p) => (
              <div key={p.id} className="flex items-center gap-4 px-4 py-2 text-sm">
                <span className="w-16 font-mono font-semibold text-gray-900">{p.number ?? "?"}</span>
                <span className="flex-1 text-gray-700 truncate">{p.title}</span>
                <Link href={`/admin/edit/${p.id}`} className="text-blue-600 hover:text-blue-700">
                  Edit
                </Link>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
