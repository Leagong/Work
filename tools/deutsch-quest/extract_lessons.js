// Liest den LESSONS-Datenblock aus source.html und gibt ihn als JSON aus.
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const a = src.indexOf('const LESSONS = [];');
const b = src.indexOf('//  ROLES');
const block = src.slice(a, src.lastIndexOf('// ====', b));
const fn = new Function(block + '\nreturn LESSONS;');
process.stdout.write(JSON.stringify(fn()));
