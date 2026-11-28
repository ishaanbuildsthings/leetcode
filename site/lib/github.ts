export async function fetchGitHubStars(repo: string): Promise<number> {
  try {
    const res = await fetch(`https://api.github.com/repos/${repo}`, {
      next: { revalidate: 3600 },
    });
    if (!res.ok) return 0;
    const data = await res.json();
    return data.stargazers_count ?? 0;
  } catch {
    return 0;
  }
}

export type SolvedLeetcodeProblem = {
  number: number;
  // Title parsed from the first solution filename seen, e.g. "Two Sum"
  title: string;
  // All solution files for this number, relative to problems/Leetcode
  files: string[];
};

/**
 * Lists every Leetcode problem number that has a solution file in
 * problems/Leetcode (including subfolders like sql/, shell/) on GitHub main.
 * Filenames look like "1. Two Sum.js", "1001: Grid Illumination.py" or "731 My Calendar II.py".
 * One GitHub API call (git trees endpoint with a tree-ish path), cached for 5 minutes.
 * Returns problems sorted by number ascending. Throws if GitHub can't be reached.
 */
export async function fetchSolvedLeetcodeProblems(): Promise<SolvedLeetcodeProblem[]> {
  const url =
    "https://api.github.com/repos/ishaanbuildsthings/leetcode/git/trees/" +
    encodeURIComponent("main:problems/Leetcode") +
    "?recursive=1";
  const headers: Record<string, string> = { Accept: "application/vnd.github+json" };
  // Optional: unauthenticated GitHub calls are limited to 60/hour per IP
  if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;

  const res = await fetch(url, { headers, next: { revalidate: 300 } });
  if (!res.ok) {
    throw new Error(`GitHub tree fetch failed: ${res.status} ${res.statusText}`);
  }
  const data: { tree: Array<{ path: string; type: string }>; truncated: boolean } = await res.json();

  const byNumber = new Map<number, SolvedLeetcodeProblem>();
  for (const entry of data.tree) {
    if (entry.type !== "blob") continue;
    const fileName = entry.path.split("/").pop() ?? "";
    const match = fileName.match(/^(\d+)\s*[.:]?\s*(.*?)(\.[A-Za-z0-9]+)?$/);
    if (!match) continue;
    const number = Number(match[1]);
    const existing = byNumber.get(number);
    if (existing) {
      existing.files.push(entry.path);
    } else {
      byNumber.set(number, { number, title: match[2].trim(), files: [entry.path] });
    }
  }
  return [...byNumber.values()].sort((a, b) => a.number - b.number);
}
