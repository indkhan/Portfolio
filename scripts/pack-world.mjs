// node scripts/pack-world.mjs <bake dir>: compress Blender output into public/world
import { NodeIO } from "@gltf-transform/core";
import { EXTMeshoptCompression } from "@gltf-transform/extensions";
import { dedup, prune, reorder, weld } from "@gltf-transform/functions";
import { MeshoptEncoder } from "meshoptimizer";
import sharp from "sharp";
import { existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

/** Fill the empty atlas texels from their neighbours, so mipmaps never pull black into an edge. */
async function filled(path) {
  const { data, info } = await sharp(path)
    .removeAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });
  let size = info.width;
  const levels = [
    { size, px: Float32Array.from(data), w: new Float32Array(size * size) },
  ];
  for (let i = 0; i < size * size; i++)
    levels[0].w[i] =
      data[i * 3] + data[i * 3 + 1] + data[i * 3 + 2] > 0 ? 1 : 0;
  while (size > 1) {
    const up = levels.at(-1);
    size /= 2;
    const px = new Float32Array(size * size * 3),
      w = new Float32Array(size * size);
    for (let y = 0; y < size; y++)
      for (let x = 0; x < size; x++) {
        const o = y * size + x;
        let sum = 0;
        for (const k of [0, 1, up.size, up.size + 1]) {
          const j = y * 2 * up.size + x * 2 + k;
          sum += up.w[j];
          for (let c = 0; c < 3; c++)
            px[o * 3 + c] += up.px[j * 3 + c] * up.w[j];
        }
        if (sum) for (let c = 0; c < 3; c++) px[o * 3 + c] /= sum;
        w[o] = sum ? 1 : 0;
      }
    levels.push({ size, px, w });
  }
  for (let l = levels.length - 2; l >= 0; l--) {
    const a = levels[l],
      b = levels[l + 1];
    for (let i = 0; i < a.size * a.size; i++) {
      if (a.w[i]) continue;
      const j = ((i / a.size) >> 1) * b.size + ((i % a.size) >> 1);
      for (let c = 0; c < 3; c++) a.px[i * 3 + c] = b.px[j * 3 + c];
    }
  }
  return sharp(Buffer.from(Uint8Array.from(levels[0].px)), {
    raw: { width: info.width, height: info.height, channels: 3 },
  })
    .png()
    .toBuffer();
}

const from = process.argv[2];
const to = new URL("../public/world/", import.meta.url).pathname.replace(
  /^\/(\w:)/,
  "$1",
);
mkdirSync(to, { recursive: true });
await MeshoptEncoder.ready;
const io = new NodeIO()
  .registerExtensions([EXTMeshoptCompression])
  .registerDependencies({ "meshopt.encoder": MeshoptEncoder });

await Promise.all(
  [
    "mughalsarai",
    "tripoli",
    "delhi",
    "jazan",
    "saarbruecken",
    "empty",
    "blank",
    "room",
  ].map(async (name) => {
    if (!existsSync(join(from, `${name}.glb`)))
      return console.log("skip", name);
    const doc = await io.read(join(from, `${name}.glb`));
    // Snap to a fine grid: invisible, but the zeroed bits compress far better.
    for (const a of doc.getRoot().listAccessors()) {
      if (a.getComponentType() !== 5126) continue;
      const grid = a.getType() === "VEC2" ? 8192 : 2048;
      a.setArray(a.getArray().map((v) => Math.round(v * grid) / grid));
    }
    await doc.transform(
      dedup(),
      weld(),
      reorder({ encoder: MeshoptEncoder }),
      prune({ keepLeaves: true }),
    );
    doc
      .createExtension(EXTMeshoptCompression)
      .setRequired(true)
      .setEncoderOptions({
        method: EXTMeshoptCompression.EncoderMethod.QUANTIZE,
      });
    await io.write(join(to, `${name}.glb`), doc);
    const sizes = name === "blank" ? [1024] : [1024, 2048];
    const atlas = await filled(join(from, `${name}.png`));
    for (const s of sizes)
      await sharp(atlas)
        .resize(s, s)
        .webp({ quality: 86, effort: 5 })
        .toFile(join(to, `${name}-${s}.webp`));
    console.log(
      name,
      (statSync(join(to, `${name}.glb`)).size / 1024) | 0,
      "KB",
      (statSync(join(to, `${name}-1024.webp`)).size / 1024) | 0,
      "KB",
    );
  }),
);
if (existsSync(join(from, "glow.png")))
  await sharp(await filled(join(from, "glow.png")))
    .webp({ quality: 88 })
    .toFile(join(to, "glow-1024.webp"));
