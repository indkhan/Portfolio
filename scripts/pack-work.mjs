// Rendered frames of the work objects -> public/work/<name>.mp4 and .webp
// node scripts/pack-work.mjs <frames folder>   (needs ffmpeg on the PATH)
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdirSync, readdirSync, statSync } from "node:fs";
import sharp from "sharp";

const [from] = process.argv.slice(2);
const out = "public/work";
const FPS = 30;
const grounds = {
  cyvalent: [255, 249, 239],
  personalclientcare: [255, 249, 239],
  leadlane: [255, 249, 239],
  monkeymind: [255, 225, 188],
};
mkdirSync(out, { recursive: true });

/** Put a frame on its page colour, with a warm shadow that fades at the edges. */
async function flatten(file, ground) {
  const { data, info } = await sharp(file)
    .ensureAlpha()
    .raw()
    .toBuffer({ resolveWithObject: true });
  const { width: w, height: h } = info;
  const rgb = Buffer.alloc(w * h * 3);
  for (let i = 0; i < w * h; i++) {
    const px = data.subarray(i * 4, i * 4 + 4);
    const shadow = Math.max(px[0], px[1], px[2]) < 8;
    let a = px[3] / 255;
    if (shadow) {
      const x = (i % w) / w;
      const y = Math.floor(i / w) / h;
      const edge = Math.min(1, Math.min(x, 1 - x, y, 1 - y) / 0.16);
      a *= 0.7 * edge * edge * (3 - 2 * edge);
    }
    for (let c = 0; c < 3; c++)
      rgb[i * 3 + c] = Math.round(
        (shadow ? [84, 52, 30][c] : px[c]) * a + ground[c] * (1 - a),
      );
  }
  return { rgb, w, h };
}

for (const [name, ground] of Object.entries(grounds)) {
  const files = readdirSync(`${from}/${name}`).sort();
  const frames = await Promise.all(
    files.map((f) => flatten(`${from}/${name}/${f}`, ground)),
  );
  const { w, h } = frames[0];
  await sharp(frames[0].rgb, { raw: { width: w, height: h, channels: 3 } })
    .webp({ quality: 86 })
    .toFile(`${out}/${name}.webp`);
  const ff = spawn(
    "ffmpeg",
    `-y -loglevel error -f rawvideo -pix_fmt rgb24 -s ${w}x${h} -r ${FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryslow -crf 20 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart ${out}/${name}.mp4`.split(
      " ",
    ),
    { stdio: ["pipe", "inherit", "inherit"] },
  );
  // the still again at the end, so the clip closes exactly where it began
  for (const f of [...frames, frames[0]])
    if (!ff.stdin.write(f.rgb)) await once(ff.stdin, "drain");
  ff.stdin.end();
  await once(ff, "close");
  const kb = (ext) => Math.round(statSync(`${out}/${name}.${ext}`).size / 1024);
  console.log(name, `${kb("mp4")} KB`, `${kb("webp")} KB`);
}
