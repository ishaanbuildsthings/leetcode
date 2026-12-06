import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();

const q = await c.query(`
  SELECT pl.slug AS platform, p.title, p.drill_type::text AS drill, p.notes
  FROM problems p JOIN platforms pl ON pl.id=p.platform_id
  WHERE p.notes ~ '\\mLIS\\M'
     OR p.notes ILIKE '%increasing subsequence%'
     OR p.notes ILIKE '%rollbacklis%'
  ORDER BY pl.slug, p.title
`);
for (const r of q.rows) {
  const n = r.notes.toLowerCase();
  const lcs = /\blcs\b|common subsequence|longest common/.test(n);
  console.log('========================================================');
  console.log(`[${r.platform}] ${r.title}  | drill=${r.drill||'none'} | ${lcs?'*** MENTIONS LCS ***':''} | len=${r.notes.length}`);
  console.log(r.notes);
}
await c.end();
