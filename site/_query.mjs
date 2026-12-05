import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();

// The one problem tagged Ternary Masks
const tagged = await c.query(`
  SELECT pl.slug AS platform, p.title, p.url, p.notes, pt.role
  FROM problem_tags pt
  JOIN problems p ON p.id = pt.problem_id
  JOIN platforms pl ON pl.id = p.platform_id
  WHERE pt.tag_id = '7a311bc0-64ea-417d-b084-d18e793998b0'
`);
console.log('=== Problem(s) tagged "Ternary Masks" ===');
for (const r of tagged.rows) {
  console.log(`[${r.platform}] ${r.title}  (role=${r.role})`);
  console.log(`  url: ${r.url}`);
  console.log(`  notes: ${r.notes ? r.notes : '(none)'}`);
}

// Loose: notes containing the word "ternary" at all
const loose = await c.query(`
  SELECT pl.slug AS platform, p.title, p.notes
  FROM problems p JOIN platforms pl ON pl.id=p.platform_id
  WHERE p.notes ILIKE '%ternary%'
  ORDER BY pl.slug, p.title
`);
console.log('\n=== Notes mentioning "ternary" (any sense) ===', loose.rowCount);
for (const r of loose.rows) {
  console.log(`[${r.platform}] ${r.title}`);
  console.log(`  ${r.notes.slice(0,300)}`);
}
await c.end();
