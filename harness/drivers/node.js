const fs = require('node:fs'), path = require('node:path');
const f = { 'path.resolve': (p) => path.resolve(p), 'fs.realpathSync': (p) => fs.realpathSync(p), 'fs.realpathSync.native': (p) => fs.realpathSync.native(p) }[process.argv[2]];
const all = fs.readFileSync(process.argv[3], 'utf8').split('\n').slice(0, -1);
for (let i = +process.argv[4]; i < all.length; i++) {
  let s;
  try { s = `${i}\tO\t${f(all[i])}\n`; } catch (e) { s = `${i}\tE\t${e.code}\n`; }
  fs.writeSync(1, s);
}
