import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();
const q = await c.query(`
  SELECT pl.slug AS platform, p.title, p.drill_type::text AS drill, length(p.notes) AS len,
         string_agg(DISTINCT t.name,', ' ORDER BY t.name) AS tags
  FROM problem_tags pt
  JOIN tags t ON t.id=pt.tag_id
  JOIN problems p ON p.id=pt.problem_id
  JOIN platforms pl ON pl.id=p.platform_id
  WHERE t.slug IN ('euler-tour-tree-path-queries','euler-tour-tree-subtree-queries','euler-tour','euler-tour-tree')
  GROUP BY pl.slug, p.title, p.drill_type, p.notes
  ORDER BY (p.drill_type IS NULL), p.drill_type::text, length(p.notes) DESC
`);
console.log('Euler Tour Tree family problems:', q.rowCount);
for (const r of q.rows) console.log(`  [${r.drill||'-'}] ${String(r.len||0).padStart(5)} (${r.platform}) ${r.title}  {${r.tags}}`);
await c.end();
