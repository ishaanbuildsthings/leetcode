import pg from 'pg';
const { Client } = pg;
const conn = process.env.POSTGRES_URL_NON_POOLING.replace('?sslmode=require','?sslmode=no-verify');
const c = new Client({ connectionString: conn });
await c.connect();
const q = await c.query(`
  SELECT p.title, p.notes
  FROM problems p
  WHERE p.title IN (
    '1872. Stone Game VIII','486. Predict the Winner','877. Stone Game','Nim Game I')
`);
for (const r of q.rows) {
  console.log('==================', r.title, '==================');
  console.log(r.notes);
  console.log();
}
await c.end();
