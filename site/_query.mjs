import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require', '?sslmode=no-verify');
const c = new Client({ connectionString: conn, connectionTimeoutMillis: 12000 });
await c.connect();

const { rows } = await c.query(`
  SELECT p.id, pl.slug AS platform, p.title, p.drill_type::text AS drill, p.notes
  FROM problems p
  JOIN platforms pl ON pl.id = p.platform_id
  WHERE p.notes ~* 'xor'
    AND (
      p.notes ~* 'block'
      OR p.notes ~* 'period'
      OR p.notes ~* 'group(s)? of (four|4)'
      OR p.notes ~* 'every (four|4)'
      OR p.notes ~* '0\\s*\\^?\\s*1\\s*\\^?\\s*2\\s*\\^?\\s*3'
      OR p.notes ~* '4k|% ?4|mod ?4'
      OR p.notes ~* 'prefix xor'
    )
  ORDER BY length(p.notes) DESC
`);

console.log('MATCHES:', rows.length);
for (const r of rows) {
  console.log('\n==================================================');
  console.log(`[${r.id}] ${r.platform} | ${r.title} | drill=${r.drill}`);
  console.log('--------------------------------------------------');
  console.log(r.notes);
}

await c.end();
