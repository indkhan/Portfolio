import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync, statSync } from "node:fs";
import { createHash } from "node:crypto";

const root = new URL("../", import.meta.url);
const html = readFileSync(new URL("dist/index.html", root), "utf8");

test("all original public assets are preserved byte-for-byte", () => {
  const inventory = JSON.parse(
    readFileSync(new URL("original-assets.json", import.meta.url), "utf8"),
  );
  for (const [name, expected] of Object.entries(inventory)) {
    const asset = new URL(`public/${name}`, root);
    assert.ok(existsSync(asset), `Missing original asset ${name}`);
    assert.equal(
      createHash("sha256").update(readFileSync(asset)).digest("hex"),
      expected,
      `Changed original asset ${name}`,
    );
  }
});

test("the page works as plain HTML", () => {
  assert.equal((html.match(/<h1[ >]/g) || []).length, 1);
  assert.match(html, /property="og:title"/);
  assert.doesNotMatch(html, /Ã|Â|â€/, "Public copy must retain valid Unicode");
  assert.doesNotMatch(html, /\+49 ?176/, "No phone number in public");
  for (const [img] of html.matchAll(/<img\b[^>]*>/g))
    assert.match(img, /\balt(=|\s|>)/);
  for (const name of [
    "Cyvalent",
    "MonkeyMind",
    "PersonalClientCare",
    "LeadLane",
    "Moneo",
    "CT3 Code",
    "Alongra",
    "Klebl AI",
    "Jazan",
  ])
    assert.ok(html.includes(name), `Missing ${name}`);
});

test("every local file and anchor the page points at exists", () => {
  for (const [, path] of html.matchAll(
    /(?:src|poster|href|content)="(?:https:\/\/portfolio-ten-sooty-60\.vercel\.app)?(\/(?!\/)[^"#?]*)"/g,
  )) {
    if (path !== "/")
      assert.ok(
        existsSync(new URL(`dist${decodeURI(path)}`, root)),
        `Missing ${path}`,
      );
  }
  for (const [, id] of html.matchAll(/href="#([^"]+)"/g))
    assert.ok(html.includes(`id="${id}"`), `No #${id}`);
});

test("the 3D world is complete and small", () => {
  const places = [...html.matchAll(/data-shot="([a-z]+)"/g)]
    .map((m) => m[1])
    .filter((n) => n !== "hero");
  assert.equal(places.length, 6);
  let bytes = 0;
  for (const name of [...places, "room", "blank"]) {
    for (const file of [`${name}.glb`, `${name}-1024.webp`]) {
      const url = new URL(`dist/world/${file}`, root);
      assert.ok(existsSync(url), `Missing ${file}`);
      bytes += statSync(url).size;
    }
  }
  for (const id of ["moneo", "ct3code", "alongra", "baremetal", "fieldnote"])
    assert.ok(existsSync(new URL(`dist/media/${id}.mp4`, root)));
  assert.ok(bytes < 5e6, `World is ${bytes} bytes`);
});

test("every work object has a small clip and a still", () => {
  const clips = [...html.matchAll(/data-clip="\/work\/([a-z]+)\.mp4"/g)].map(
    (m) => m[1],
  );
  assert.equal(clips.length, 4);
  for (const name of clips) {
    assert.ok(existsSync(new URL(`dist/work/${name}.webp`, root)));
    const { size } = statSync(new URL(`dist/work/${name}.mp4`, root));
    assert.ok(size < 4e5, `${name}.mp4 is ${size} bytes`);
  }
});

test("MonkeyMind is never listed among the jobs", () => {
  const jobs = html.slice(
    html.indexOf('class="jobs"'),
    html.indexOf("fix own"),
  );
  assert.ok(jobs.includes("Cyvalent"));
  assert.ok(!jobs.includes("MonkeyMind"));
});
