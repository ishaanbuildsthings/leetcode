"use client";

import { useState } from "react";
import { trpc } from "../../providers";

export function CategorizeTab() {
  const { data, isLoading, error, refetch, isFetching } = trpc.problem.missingLeetcodeNumbers.useQuery(
    undefined,
    { refetchOnWindowFocus: false }
  );
  const [copied, setCopied] = useState(false);
  const [copiedNumber, setCopiedNumber] = useState<number | null>(null);

  if (isLoading) return <div className="text-gray-500">Loading…</div>;
  if (error) return <div className="text-red-600">Error: {error.message}</div>;
  if (!data) return null;

  const { maxNumber, addedCount, missing } = data;

  const copyAll = async () => {
    await navigator.clipboard.writeText(missing.join(", "));
    setCopied(true);
    setTimeout(() => setCopied(false), 1200);
  };

  const copyNumber = async (number: number) => {
    await navigator.clipboard.writeText(String(number));
    setCopiedNumber(number);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-4">
        <h2 className="text-xl font-bold text-gray-900">
          Leetcode problems not in DB ({missing.length})
        </h2>
        {missing.length > 0 && (
          <button onClick={copyAll} className="text-sm text-blue-600 hover:text-blue-700">
            {copied ? "Copied!" : "Copy all numbers"}
          </button>
        )}
        <button
          onClick={() => refetch()}
          disabled={isFetching}
          className="ml-auto px-3 py-1.5 text-sm bg-gray-800 hover:bg-gray-700 text-white rounded-md disabled:opacity-50"
        >
          {isFetching ? "Refreshing…" : "Refresh"}
        </button>
      </div>
      <div className="text-sm text-gray-500">
        Every number from 1 to {maxNumber} (your highest in the DB) that has no Leetcode problem. {addedCount} added. Click a number to copy it.
      </div>
      <div className="bg-white rounded-lg shadow p-4 flex flex-wrap gap-2">
        {missing.map((number) => (
          <button
            key={number}
            onClick={() => copyNumber(number)}
            title="Copy number"
            className={`px-2 py-1 font-mono text-sm rounded ${
              copiedNumber === number
                ? "bg-green-100 text-green-700"
                : "bg-gray-100 hover:bg-blue-100 hover:text-blue-700"
            }`}
          >
            {number}
          </button>
        ))}
      </div>
    </div>
  );
}
