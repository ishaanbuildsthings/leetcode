import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();

// 1) tags that look like "tricky sorting" / sorting
const tags = await c.query(`
  SELECT t.id, t.name, t.slug, COUNT(pt.problem_id) AS n
  FROM tags t LEFT JOIN problem_tags pt ON pt.tag_id=t.id
  WHERE t.name ILIKE '%sort%' OR t.slug ILIKE '%sort%' OR t.name ILIKE '%tricky%'
  GROUP BY t.id, t.name, t.slug
  ORDER BY t.name
`);
console.log('=== sorting/tricky tags ===');
for (const r of tags.rows) console.log(`  ${r.name} (slug=${r.slug}, id=${r.id}) -> ${r.n}`);

// 2) all problems under those tags
if (tags.rows.length) {
  const ids = tags.rows.map(r=>r.id);
  const probs = await c.query(`
    SELECT pl.slug AS platform, p.title, t.name AS tag, pt.role, p.drill_type::text AS drill
    FROM problem_tags pt
    JOIN problems p ON p.id=pt.problem_id
    JOIN platforms pl ON pl.id=p.platform_id
    JOIN tags t ON t.id=pt.tag_id
    WHERE pt.tag_id = ANY($1::uuid[])
    ORDER BY t.name, pl.slug, p.title
  `, [ids]);
  console.log('\n=== problems under those tags ===', probs.rowCount);
  for (const r of probs.rows) console.log(`  [${r.tag}] (${r.platform}) ${r.title}  {${r.role}${r.drill?','+r.drill:''}}`);
}

// 3) CSES problems whose notes look like this event/interval greedy + "earliest free day"/heap
const cses = await c.query(`
  SELECT p.title, p.notes
  FROM problems p JOIN platforms pl ON pl.id=p.platform_id
  WHERE pl.slug='cses' AND (
        p.notes ILIKE '%earliest%'
     OR p.notes ILIKE '%deadline%'
     OR p.notes ILIKE '%min heap%' OR p.notes ILIKE '%min-heap%' OR p.notes ILIKE '%priority queue%'
     OR p.title ILIKE '%room%' OR p.title ILIKE '%movie%' OR p.title ILIKE '%ticket%'
     OR p.title ILIKE '%task%' OR p.title ILIKE '%restaurant%' OR p.title ILIKE '%reading%'
  )
  ORDER BY p.title
`);
console.log('\n=== candidate CSES greedy/interval problems ===', cses.rowCount);
for (const r of cses.rows) {
  console.log('----', r.title);
  console.log('   ', (r.notes||'').slice(0,220).replace(/\n/g,' '));
}
await c.end();
