// All angles come from the checked-in analysis. No robot or network connection.
"use strict";

const $ = (selector) => document.querySelector(selector);
const graph = $("#graph");
const seek = $("#seek");
const targets = sweep.targets;
const labels = { 1: "RightArm · X", 2: "RightArm · Y", 3: "RightForeArm · Y", 5: "RightHand · Y" };
const joints = [...document.querySelectorAll("[data-joint]")];
const bookmarks = [...document.querySelectorAll("[data-target]")];
let index = 44;
let axis = 2;
let timer = null;
let pickTarget;

function drawGraph() {
  const w = graph.clientWidth;
  const h = graph.clientHeight;
  const left = 38;
  const right = w - 13;
  const top = 20;
  const bottom = h - 27;
  const column = axis - 1;
  const values = targets.flatMap((t) => [t.bvh[column], t.rdk[column]]);
  const step = Math.max(...values) > 90 ? 30 : Math.max(...values) > 55 ? 20 : 10;
  const lo = Math.floor(Math.min(...values) / step) * step;
  const hi = Math.ceil(Math.max(...values) / step) * step;
  const x = (i) => left + (i * (right - left)) / (targets.length - 1);
  const y = (v) => bottom - ((v - lo) * (bottom - top)) / (hi - lo);
  pickTarget = (px) => Math.round(((px - left) * (targets.length - 1)) / (right - left));
  const parts = [];
  for (let v = lo; v <= hi; v += step) {
    parts.push(`<path stroke="#334c60" d="M${left},${y(v)}H${right}"/>
      <text x="${left - 7}" y="${y(v) + 4}" text-anchor="end">${v}°</text>`);
  }
  for (const n of [1, 24, 48, 72, 96]) {
    parts.push(`<text x="${x(n - 1)}" y="${h - 5}" text-anchor="middle">${n}</text>`);
  }
  for (const [key, color, dash] of [
    ["bvh", "#97f4c4", ""],
    ["rdk", "#ffc480", "6 6"],
  ]) {
    const points = targets.map((t, i) => x(i) + "," + y(t[key][column])).join(" ");
    parts.push(`<polyline fill="none" stroke="${color}" stroke-width="2.5"
      stroke-linejoin="round" stroke-dasharray="${dash}" points="${points}"/>`);
  }
  targets.forEach((t, i) => {
    if (t.flags.includes(axis)) {
      parts.push(`<circle cx="${x(i)}" cy="${y(t.rdk[column])}" r="7"
        fill="#152a3d" stroke="#ffc480" stroke-width="2"/>`);
    }
  });
  const selected = targets[index];
  parts.push(`<path stroke="#eef5fa" stroke-dasharray="3 3" d="M${x(index)},8V${bottom}"/>
    <circle cx="${x(index)}" cy="${y(selected.bvh[column])}" r="5" fill="#97f4c4"/>
    <circle cx="${x(index)}" cy="${y(selected.rdk[column])}" r="3" fill="#ffc480"/>`);
  graph.setAttribute(
    "aria-label",
    `J${axis} in degrees, targets 1 through 96. Selected target ${index + 1}.`,
  );
  graph.innerHTML =
    '<g fill="#c1d3df" font-size="11" font-family="monospace">' + parts.join("") + "</g>";
}

function render() {
  const t = targets[index];
  seek.value = index + 1;
  $("#position").textContent = index + 1 + " / " + targets.length;
  $("#frame").textContent = `Frame ${t.frame} · ${t.time.toFixed(3)} s`;
  $("#target").textContent = "Target " + (index + 1);
  $("#channel").textContent = labels[axis];
  joints.forEach((b) => b.setAttribute("aria-pressed", Number(b.dataset.joint) === axis));
  bookmarks.forEach((b) => b.setAttribute("aria-pressed", Number(b.dataset.target) === index + 1));
  $("#readings").innerHTML = t.bvh
    .map((v, j) => {
      const d = t.rdk[j] - v;
      const style = t.flags.includes(j + 1) ? "warn" : axis === j + 1 ? "active" : "";
      return `<tr class="${style}"><td>J${j + 1}</td><td>${v.toFixed(3)}</td>
      <td>${t.rdk[j].toFixed(2)}</td><td>${d.toFixed(3)}</td></tr>`;
    })
    .join("");
  drawGraph();
}

function stop() {
  clearInterval(timer);
  timer = null;
  $("#play").textContent = "Play";
}

function select(i, joint = axis) {
  stop();
  index = Math.min(targets.length - 1, Math.max(0, i));
  axis = joint;
  render();
}

joints.forEach((b) => b.addEventListener("click", () => select(index, Number(b.dataset.joint))));
bookmarks.forEach((b) =>
  b.addEventListener("click", () => {
    const i = Number(b.dataset.target) - 1;
    select(i, targets[i].flags[0]);
  }),
);
seek.addEventListener("input", () => select(seek.valueAsNumber - 1));
graph.addEventListener("click", (e) =>
  select(pickTarget(e.clientX - graph.getBoundingClientRect().left)),
);
$("#play").addEventListener("click", () => {
  if (timer !== null) return stop();
  if (index === targets.length - 1) select(0);
  $("#play").textContent = "Pause";
  timer = setInterval(() => {
    index++;
    render();
    if (index === targets.length - 1) stop();
  }, 150);
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new ResizeObserver(drawGraph).observe(graph);
render();
