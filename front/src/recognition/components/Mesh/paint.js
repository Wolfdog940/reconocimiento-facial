// Malla canónica de MediaPipe. Solo ilustra la pantalla de reposo.
import model from "../../../assets/face.obj?raw";
const rows = model.split("\n");
const vertices = rows
  .filter((s) => s.startsWith("v "))
  .map((s) => s.split(" ").slice(1).map(Number));
const triangles = rows
  .filter((s) => s.startsWith("f "))
  .map((s) =>
    s
      .split(" ")
      .slice(1, 4)
      .map((n) => vertices[parseInt(n) - 1]),
  );
export function paint(ctx) {
  const theta = 0.27;
  const project = ([x, y, z]) => [
    380 + 40 * (x * Math.cos(theta) + (z - 2) * Math.sin(theta)),
    423 - 41 * (y + 0.5) + z * 3,
    z + x * 0.1,
  ];
  const points = [];
  ctx.clearRect(0, 0, 760, 850);
  ctx.lineWidth = 1.1;
  for (const triangle of triangles) {
    const [a, b, c] = triangle.map(project);
    ctx.beginPath();
    ctx.moveTo(a[0], a[1]);
    ctx.lineTo(b[0], b[1]);
    ctx.lineTo(c[0], c[1]);
    ctx.closePath();
    ctx.strokeStyle =
      "rgba(79,170,255," + Math.max(0.03, 0.095 + a[2] * 0.019) + ")";
    ctx.stroke();
    const resolution = Math.max(
      2,
      Math.ceil(
        Math.sqrt(
          Math.abs(
            (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]),
          ),
        ) / 10,
      ),
    );
    for (let i = 0; i < resolution; i++)
      for (let j = 0; j < resolution - i; j++) {
        points.push(
          a.map(
            (n, k) =>
              n + ((b[k] - n) * i) / resolution + ((c[k] - n) * j) / resolution,
          ),
        );
      }
  }
  ctx.globalCompositeOperation = "lighter";
  for (const [x, y, z] of points) {
    ctx.fillStyle =
      "rgba(62,162,255," +
      Math.min(0.95, Math.max(0.16, 0.36 + z * 0.09)) +
      ")";
    ctx.beginPath();
    ctx.arc(x, y, 1.35 + z * 0.085, 0, Math.PI * 2);
    ctx.fill();
  }
  for (const v of vertices) {
    const [x, y, z] = project(v);
    ctx.fillStyle = "rgba(134,219,255," + Math.max(0.25, 0.55 + z * 0.05) + ")";
    ctx.beginPath();
    ctx.arc(x, y, 2.4, 0, Math.PI * 2);
    ctx.fill();
  }
}
