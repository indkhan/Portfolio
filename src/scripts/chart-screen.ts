import * as THREE from "three";

/** LeanInference has no footage, so its real before/after numbers are drawn live. */
const ROWS = [
  ["Tool calling", "2B Qwen + LoRA, exact match", 15.8, 82.0],
  ["Document extraction", "0.8B Qwen + QLoRA, field F1", 36.6, 99.1],
  ["Support triage", "MiniLM + logistic regression, macro-F1", 60.8, 97.2],
] as const;

export function chartScreen() {
  const canvas = document.createElement("canvas");
  canvas.width = 1280;
  canvas.height = 720;
  const c = canvas.getContext("2d")!;
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  let t = 0;
  const font = (px: number, w = 500) =>
    `${w} ${px}px "Anek Latin Variable", sans-serif`;
  function draw(dt: number) {
    if (t > 4) return;
    t += dt;
    c.fillStyle = "#1a1433";
    c.fillRect(0, 0, 1280, 720);
    c.textBaseline = "alphabetic";
    c.textAlign = "left";
    c.fillStyle = "#ffffff";
    c.font = font(50, 700);
    c.fillText("Before and after training", 80, 112);
    ROWS.forEach(([name, how, from, to], i) => {
      const y = 190 + i * 172;
      const k = Math.min(1, Math.max(0, (t - 0.5 - i * 0.35) / 1.2));
      const v = from + (to - from) * (1 - Math.pow(1 - k, 3));
      c.fillStyle = "#ffffff";
      c.font = font(34, 650);
      c.fillText(name, 80, y);
      c.fillStyle = "#b9aeea";
      c.font = font(25);
      c.fillText(how, 80, y + 34);
      c.fillStyle = "#33295e";
      c.fillRect(80, y + 54, 900, 48);
      c.fillStyle = "#a58bff";
      c.fillRect(80, y + 54, 9 * v, 48);
      c.fillStyle = "#6a59b0";
      c.fillRect(80, y + 54, 9 * from, 48);
      c.fillStyle = "#ffffff";
      c.font = font(25, 600);
      c.fillText(`${from}%`, 94, y + 87);
      c.font = font(58, 700);
      c.fillText(`${v.toFixed(1)}%`, 1010, y + 99);
    });
    texture.needsUpdate = true;
  }
  return { canvas, texture, draw, restart: () => (t = 0) };
}
