import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();

// Notes mentioning both a clock-ish idea AND gcd
const both = await c.query(`
  SELECT pl.slug AS platform, p.title, p.notes
  FROM problems p JOIN platforms pl ON pl.id=p.platform_id
  WHERE (p.notes ILIKE '%gcd%' OR p.notes ILIKE '%greatest common%')
    AND (p.notes ~* 'clock')
  ORDER BY pl.slug, p.title
`);
console.log('BOTH clock & gcd:', both.rowCount);
for (const r of both.rows) {
  console.log('========');
  console.log(`[${r.platform}] ${r.title}`);
  console.log(r.notes);
}

// Also surface where the literal word "clock" (not clockwise/block) appears, trimmed context
const clk = await c.query(`
  SELECT pl.slug AS platform, p.title, p.notes
  FROM problems p JOIN platforms pl ON pl.id=p.platform_id
  WHERE p.notes ~* '\\mclock'
  ORDER BY pl.slug, p.title
`);
console.log('\n\n==== notes with standalone word "clock" ====', clk.rowCount);
for (const r of clk.rows) {
  const m = r.notes.match(/.{0,120}clock.{0,120}/i);
  console.log(`[${r.platform}] ${r.title}: ...${m?m[0]:''}...`);
}
await c.end();
