import { createClient } from "@/lib/supabase/server";
import { prisma } from "@/lib/prisma";
import { Nav } from "@/components/Nav";
import { PickerTabs } from "@/components/TemplatePicker";
import { GraphVisualizer } from "@/components/GraphVisualizer";
import { AuthProvider } from "@/contexts/AuthContext";

export const metadata = {
  title: "Graph Visualizer — LeetGoat",
};

export default async function VisualizerPage() {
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
        <main className="mx-auto max-w-[1800px] px-6 pb-16 pt-16 font-[family-name:var(--font-dm-sans)]">
          <div className="sticky top-16 z-30 -mx-6 bg-background px-6 pt-2">
            <h1 className="sr-only">Graph visualizer</h1>
            <PickerTabs />
          </div>
          <GraphVisualizer />
        </main>
      </div>
    </AuthProvider>
  );
}
