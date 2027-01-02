#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";

const args = process.argv.slice(2);

const argValue = (name, fallback = "") => {
  const index = args.indexOf(name);
  return index >= 0 && index + 1 < args.length ? args[index + 1] : fallback;
};

const runName = argValue("--run-name");
const outPath = argValue("--out");
const depth = Number(argValue("--depth", "13"));
const topN = Number(argValue("--top", "10"));
const kind = argValue("--kind", "exact");

if (
  !runName ||
  !outPath ||
  !Number.isInteger(depth) ||
  depth < 0 ||
  !Number.isInteger(topN) ||
  topN <= 0 ||
  !["exact", "lower"].includes(kind)
) {
  console.error("usage: node native/tools/make_exact_cases.mjs --run-name NAME --kind exact|lower --depth N --top N --out tests\\cases\\file.txt");
  process.exit(1);
}

const root = process.cwd();
const candidateDir = path.join(root, "data", "candidates");

const scoreKey = (row) => [
  Number.isFinite(row.initial_h) ? row.initial_h : -1,
  Number.isFinite(row.center_bridge_h) ? row.center_bridge_h : Number.isFinite(row.bridge_h) ? row.bridge_h : -1,
  Number.isFinite(row.center_bridge_pressure) ? row.center_bridge_pressure : -1,
  Number.isFinite(row.orbit_conflict_score) ? row.orbit_conflict_score : -1,
  Number.isFinite(row.orbit_best_child_h) ? row.orbit_best_child_h : -1,
  Number.isFinite(row.orbit_escape_moves) ? -row.orbit_escape_moves : -999,
  Number.isFinite(row.edge_h) ? row.edge_h : -1,
  Number.isFinite(row.center_h) ? row.center_h : -1,
  Number.isFinite(row.center_pair_h) ? row.center_pair_h : -1,
  Number.isFinite(row.vertex_h) ? row.vertex_h : -1,
  Number.isFinite(row.sample) ? -row.sample : 0,
];

const compareRows = (a, b) => {
  const ak = scoreKey(a);
  const bk = scoreKey(b);
  for (let i = 0; i < ak.length; ++i) {
    if (ak[i] !== bk[i]) return bk[i] - ak[i];
  }
  return 0;
};

const files = fs.readdirSync(candidateDir)
  .filter((name) => name.startsWith(`${runName}_chunk_`) && name.endsWith(".jsonl"))
  .map((name) => path.join(candidateDir, name))
  .sort();

const best = [];
for (const file of files) {
  const rl = readline.createInterface({
    input: fs.createReadStream(file, { encoding: "utf8" }),
    crlfDelay: Infinity,
  });
  for await (const line of rl) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    let obj;
    try {
      obj = JSON.parse(trimmed);
    } catch {
      continue;
    }
    if (!Number.isFinite(obj.rank) || typeof obj.scramble !== "string") continue;
    best.push(obj);
    best.sort(compareRows);
    if (best.length > topN) best.length = topN;
  }
}

fs.mkdirSync(path.dirname(outPath), { recursive: true });
const lines = [
  "# name|max_depth|expect_depth|expect_no_solution_through|scramble",
  `# generated_from_run=${runName}`,
  `# kind=${kind}`,
  `# depth=${depth}`,
];
for (const row of best) {
  const name = `${row.name || `candidate_${row.sample}`}_${kind}${depth}`;
  if (kind === "exact") {
    lines.push(`${name}|${depth}|${depth}||${row.scramble}`);
  } else {
    lines.push(`${name}|${depth}||${depth}|${row.scramble}`);
  }
}
fs.writeFileSync(outPath, `${lines.join("\n")}\n`, "utf8");
console.log(`out=${outPath}`);
console.log(`cases=${best.length}`);
