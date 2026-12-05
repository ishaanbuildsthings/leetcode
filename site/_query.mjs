import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();
const r = await c.query(`
  SELECT p.title, p.url, p.platform_difficulty AS rating, p.created_at
  FROM problems p JOIN platforms pl ON pl.id=p.platform_id
  WHERE pl.slug='codeforces'
    AND (p.title ~ '^C[0-9]?\\.' OR p.title ~ '^D[0-9]?\\.')
  ORDER BY p.created_at DESC
  LIMIT 80`);
import('fs').then(fs=>fs.writeFileSync('/private/tmp/claude-501/-Users-ishaanagrawal/68e8d897-7f9d-4104-affa-b078df359d0c/scratchpad/cf_cd.json', JSON.stringify(r.rows)));
console.log('rows:', r.rowCount);
for (const x of r.rows.slice(0,40)) {
  const letter = x.title[0];
  const m = x.url.match(/contest\/(\d+)|problem\/(\d+)/);
  const cid = m ? (m[1]||m[2]) : '?';
  console.log(`${x.created_at.toISOString().slice(0,10)} ${letter} r=${x.rating??'—'} c=${cid} ${x.title}`);
}
await c.end();
