import { createClient } from "@/lib/supabase/server";
import { prisma } from "@/lib/prisma";
import { Nav } from "@/components/Nav";
import { MiscTemplates } from "@/components/TemplatePicker";
import { OpPicker } from "@/components/OpPicker";
import { CEIL_DIV, CHICKEN_MCNUGGET_GROUPS, FIBONACCI_GROUPS, MATH_GITHUB, MODCALC_GROUPS, STIRLING_GROUPS } from "@/lib/math-pickers";
import { AuthProvider } from "@/contexts/AuthContext";

export const metadata = {
  title: "Math & Combinatorics Templates — LeetGoat",
};

export default async function MathTemplatesPage() {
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
        <MiscTemplates title="Math & combinatorics templates" sections={[
            { title: "Division", items: CEIL_DIV },
            {
              title: "Counting (ModCalc)",
              items: [],
              custom: (
                <OpPicker
                  key="modcalc"
                  title="ModCalc"
                  folder="_combinatorics"
                  file="ModCalc"
                  githubUrl={MATH_GITHUB}
                  groups={MODCALC_GROUPS}
                  note="Mod 10^9 + 7 unless you pass another. The factorial tables grow on demand: no size to pick."
                  publicBase="/range-query-templates"
                />
              ),
            },
            {
              title: "Stirling",
              items: [],
              custom: (
                <OpPicker
                  key="stirling"
                  title="Stirling numbers (distinct items, no empty buckets)"
                  folder="_combinatorics"
                  file="Stirling"
                  githubUrl={MATH_GITHUB}
                  groups={STIRLING_GROUPS}
                  note="Mod 10^9 + 7 unless you pass another."
                  publicBase="/range-query-templates"
                />
              ),
            },
            {
              title: "Fibonacci",
              items: [],
              custom: (
                <OpPicker
                  key="fibonacci"
                  title="Fibonacci"
                  folder="_combinatorics"
                  file="Fibonacci"
                  githubUrl={MATH_GITHUB}
                  groups={FIBONACCI_GROUPS}
                  publicBase="/range-query-templates"
                />
              ),
            },
            {
              title: "Mod Clock Stuff / Chicken McNugget",
              items: [],
              custom: (
                <OpPicker
                  key="chicken-mcnugget"
                  title="Mod Clock Stuff / Chicken McNugget"
                  folder="_combinatorics"
                  file="ChickenMcNugget"
                  githubUrl={MATH_GITHUB}
                  groups={CHICKEN_MCNUGGET_GROUPS}
                  note="Which amounts can you make by adding up copies of some positive numbers? 0 copies is fine, so 0 can always be made."
                  publicBase="/range-query-templates"
                />
              ),
            },
          ]} publicBase="/range-query-templates" />
      </div>
    </AuthProvider>
  );
}
