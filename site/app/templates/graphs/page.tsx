import { createClient } from "@/lib/supabase/server";
import { prisma } from "@/lib/prisma";
import { Nav } from "@/components/Nav";
import { MiscTemplates } from "@/components/TemplatePicker";
import { BFS, BIPARTITE, CUTS, CYCLE_CHECKS, DIJKSTRA, EULER, FLOYD_WARSHALL, FUNCTIONAL_GRAPH, MST, SCC, TOPO_SORT, UNDIRECTED_COMPONENTS, ZERO_ONE_BFS } from "@/lib/graphs";
import { AuthProvider } from "@/contexts/AuthContext";

export const metadata = {
  title: "Graph Templates — LeetGoat",
};

export default async function GraphTemplatesPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();

  let userId: string | null = null;
  let isAdmin = false;

  if (user) {
    userId = user.id;
    const dbUser = await prisma.users.findUnique({ where: { id: user.id } });
    isAdmin = dbUser?.is_admin ?? false;
  }

  const isDev = process.env.NODE_ENV === "development";

  return (
    <AuthProvider value={{ userId, isAdmin }}>
      <div className="min-h-screen bg-background">
        <Nav isDev={isDev} />
        <MiscTemplates title="Graph templates" sections={[
            { title: "Connected Components", items: UNDIRECTED_COMPONENTS },
            { title: "Cycle Checks", items: CYCLE_CHECKS },
            { title: "Bipartite", items: BIPARTITE },
            { title: "Bridges & Articulation Points", items: CUTS },
            { title: "Minimum Spanning Tree", items: MST },
            { title: "Shortest Paths", items: [...BFS, ...ZERO_ONE_BFS, ...DIJKSTRA] },
            { title: "All-Pairs Shortest Paths", items: FLOYD_WARSHALL },
            { title: "Strongly Connected Components", items: SCC },
            { title: "Functional Graphs", items: FUNCTIONAL_GRAPH },
            { title: "Topological Sort", items: TOPO_SORT },
            { title: "Euler Paths & Circuits", items: EULER },
          ]} publicBase="/range-query-templates" />
      </div>
    </AuthProvider>
  );
}
