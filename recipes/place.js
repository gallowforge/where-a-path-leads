const fs = require('node:fs');

function place(p) {
  try { return fs.realpathSync.native(p); } catch (e) { if (e.code !== 'ENOENT') throw e; }
  const cut = p.lastIndexOf('/'), name = p.slice(cut + 1);   // not path.dirname with path.join: join would remove "link/.."
  if (name === '' || name === '.' || name === '..') throw new Error('no name');
  const out = fs.realpathSync.native(p.slice(0, cut + 1)) + '/' + name;
  if (fs.lstatSync(out, { throwIfNoEntry: false })) throw new Error('something is there');   // and lstatSync throws when it cannot look
  return out;
}

const s = fs.readFileSync(process.argv[3], 'utf8').split('\n').slice(0, -1).map((p, i) => {
  try { return `${i}\tO\t${place(p)}\n`; } catch (e) { return `${i}\tE\t${e.code ?? e.message}\n`; }
});
fs.writeFileSync(1, s.join(''));
