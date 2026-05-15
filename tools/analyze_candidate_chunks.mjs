#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";

const args = process.argv.slice(2);

const argValue = (name, fallback = "") => {
  const index = args.indexOf(name);
  return index >= 0 && index + 1 < args.length ? args[index + 1] : fallback;
};

const hasArg = (name) => args.includes(name);

const root = process.cwd();
const runNameFilter = argValue("--run-name");
const topN = Number(argValue("--top", "20"));
const json = hasArg("--json");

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

const runNameFor = (file) => {
  const stem = path.basename(file, ".jsonl");
  const match = stem.match(/^(.+)_chunk_\d{4}$/);
  return match ? match[1] : stem;
};

const files = fs.existsSync(candidateDir)
  ? fs.readdirSync(candidateDir)
      .filter((name) => name.endsWith(".jsonl"))
      .map((name) => path.join(candidateDir, name))
      .filter((file) => !runNameFilter || runNameFor(file) === runNameFilter)
      .sort()
  : [];

const summary = {
  run_name: runNameFilter || "all",
  reports: 0,
  rows: 0,
  samples: 0,
  kept: 0,
  errors: [],
  best: [],
};

for (const file of files) {
  ++summary.reports;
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
    } catch (error) {
      summary.errors.push(`${path.relative(root, file)}: ${error.message}`);
      continue;
    }
    if (obj.summary) {
      if (Number.isFinite(obj.summary.samples)) summary.samples += obj.summary.samples;
      if (Number.isFinite(obj.summary.kept)) summary.kept += obj.summary.kept;
      continue;
    }
    if (obj.candidate_report) continue;
    if (!Number.isFinite(obj.rank)) continue;
    ++summary.rows;
    obj.source = path.relative(root, file).replaceAll("\\", "/");
    summary.best.push(obj);
    summary.best.sort(compareRows);
    if (summary.best.length > topN) summary.best.length = topN;
  }
}

if (json) {
  process.stdout.write(`${JSON.stringify(summary, null, 2)}\n`);
} else {
  console.log(`run=${summary.run_name}`);
  console.log(`reports=${summary.reports} samples=${summary.samples} rows=${summary.rows} kept_total=${summary.kept} errors=${summary.errors.length}`);
  for (const [index, row] of summary.best.entries()) {
    console.log(
      [
        `#${index + 1}`,
        `h=${row.initial_h ?? "n/a"}`,
        `edge=${row.edge_h ?? "n/a"}`,
        `bridge=${row.center_bridge_h ?? row.bridge_h ?? "n/a"}`,
        `bridge_pressure=${row.center_bridge_pressure ?? "n/a"}`,
        `orbit_conflict=${row.orbit_conflict_score ?? "n/a"}`,
        `best_child_h=${row.orbit_best_child_h ?? "n/a"}`,
        `escape_moves=${row.orbit_escape_moves ?? "n/a"}`,
        `macro=${row.macro_applied ? row.macro_length ?? "yes" : "no"}`,
        `bridge_ranks=${Array.isArray(row.center_bridge_ranks) ? row.center_bridge_ranks.join(",") : row.center_bridge_rank ?? "n/a"}`,
        `center=${row.center_h ?? "n/a"}`,
        `sample=${row.sample ?? "n/a"}`,
        `source=${row.source}`,
        `scramble=${JSON.stringify(row.scramble ?? "")}`,
      ].join(" ")
    );
  }
  if (summary.errors.length) {
    console.log("errors:");
    for (const error of summary.errors.slice(0, 10)) console.log(`  ${error}`);
  }
}
