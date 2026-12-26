// Keep the end frame identical to the start after WebP delta compression.
// The last duration absorbs the encoder's millisecond rounding.
const fs = require("node:fs");
const webp = fs.readFileSync(process.argv[2]);
let first,
  last,
  duration = 0;
for (let i = 12; i < webp.length; ) {
  const tag = webp.toString("ascii", i, i + 4);
  const size = webp.readUInt32LE(i + 4);
  const end = i + 8 + size + (size & 1);
  if (tag === "ANMF") {
    if (!first) first = Buffer.from(webp.subarray(i, end));
    last = i;
    duration += webp.readUIntLE(i + 20, 3);
  }
  i = end;
}
if (!first || first.readUIntLE(14, 3) !== 959 || first.readUIntLE(17, 3) !== 539 || Math.abs(duration - 14000) > 2) {
  throw Error("Expected a 960 × 540 WebP lasting 14 seconds");
}
first.writeUIntLE(webp.readUIntLE(last + 20, 3) + 14000 - duration, 20, 3);
const result = Buffer.concat([webp.subarray(0, last), first]);
result.writeUInt32LE(result.length - 8, 4);
fs.writeFileSync(process.argv[3], result);
