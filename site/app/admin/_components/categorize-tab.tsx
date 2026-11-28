"use client";

import { useState } from "react";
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

  const { solvedCount, categorizedCount, notInDb } = data;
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
          <h2 className="text-xl font-bold text-gray-900">In problems/Leetcode but not in DB ({notInDb.length})</h2>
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
          <div className="bg-white rounded-lg shadow p-4 flex flex-wrap gap-2">
            {notInDb.map((p) => (
              <a
                key={p.number}
                href={leetcodeSearchUrl(p.number)}
                target="_blank"
                rel="noreferrer"
                title={p.title}
                className="px-2 py-1 font-mono text-sm bg-gray-100 hover:bg-blue-100 hover:text-blue-700 rounded"
              >
                {p.number}
              </a>
            ))}
          </div>
        )}
      </section>

    </div>
  );
}
