// assets/*.glb -> assets/*.gltf.json (plain glTF with the buffer embedded as base64): the page host serves JSON but not .glb
const fs = require('fs'), d = __dirname + '/../assets/';
for (const f of fs.readdirSync(d).filter((f) => f.endsWith('.glb'))) {
  const b = fs.readFileSync(d + f), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), at = 20 + n, bin = b.subarray(at + 8, at + 8 + b.readUInt32LE(at));
  j.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.toString('base64');
  fs.writeFileSync(d + f.replace('.glb', '.gltf.json'), JSON.stringify(j)); fs.unlinkSync(d + f);
}
