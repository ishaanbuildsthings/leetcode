import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();
const q = await c.query(`
  SELECT p.title, p.notes
  FROM problems p
  WHERE p.title IN ('4077. Minimize Inversions in a Prefix Tree','2141. Maximum Running Time of N Computers')
`);
for (const r of q.rows) {
  console.log('==================', r.title, '==================');
  console.log(r.notes);
  console.log();
}
await c.end();
