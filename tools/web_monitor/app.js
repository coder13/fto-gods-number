const refreshButton = document.querySelector("#refreshButton");
const autoRefresh = document.querySelector("#autoRefresh");
const logSelect = document.querySelector("#logSelect");
const chunkRunSelect = document.querySelector("#chunkRunSelect");
const chunkNewerButton = document.querySelector("#chunkNewerButton");
const chunkOlderButton = document.querySelector("#chunkOlderButton");

let refreshTimer = null;
let elapsedTimer = null;
let refreshGeneration = 0;
const lazyLastLoaded = {};

const appState = {
  overview: null,
  logs: null,
  proofSummary: null,
  manifest: null,
  chunkRun: "",
  chunkOffset: 0,
  chunkLimit: 30,
};

const fmtNumber = (value) => {
  if (value === undefined || value === null || value === "") return "n/a";
  if (typeof value === "number") return new Intl.NumberFormat().format(value);
  return value;
};

const fmtTime = (value) => {
  if (!value) return "n/a";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString();
};

const fmtPercent = (value) => {
  if (typeof value !== "number") return "n/a";
  return `${value.toFixed(value >= 99 ? 4 : 2)}%`;
};

const fmtRate = (value, unit = "eval/s") => {
  if (typeof value !== "number" || !Number.isFinite(value)) return "n/a";
  const digits = value >= 100 ? 0 : value >= 10 ? 1 : 2;
  return `${new Intl.NumberFormat(undefined, {
    maximumFractionDigits: digits,
    minimumFractionDigits: 0,
  }).format(value)} ${unit}`;
};

const parseStarted = (value) => {
  if (!value) return null;
  if (value instanceof Date) return Number.isNaN(value.getTime()) ? null : value;
  const text = String(value);
  const jsonDate = text.match(/\/Date\((\d+)\)\//);
  if (jsonDate) return new Date(Number(jsonDate[1]));
  const wmiDate = text.match(/^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})/);
  if (wmiDate) {
    const [, year, month, day, hour, minute, second] = wmiDate;
    return new Date(Number(year), Number(month) - 1, Number(day), Number(hour), Number(minute), Number(second));
  }
  const parsed = new Date(text);
  return Number.isNaN(parsed.getTime()) ? null : parsed;
};

const fmtElapsed = (startDate, now = new Date()) => {
  if (!startDate) return "Start time unavailable";
  const totalSeconds = Math.max(0, Math.floor((now.getTime() - startDate.getTime()) / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  const totalMinutes = Math.floor(totalSeconds / 60);
  const clock = hours > 0
    ? `${hours}h ${String(minutes).padStart(2, "0")}m ${String(seconds).padStart(2, "0")}s`
    : `${minutes}m ${String(seconds).padStart(2, "0")}s`;
  return `${clock} (${fmtNumber(totalMinutes)} min elapsed)`;
};

const fmtDuration = (seconds) => {
  if (typeof seconds !== "number" || !Number.isFinite(seconds)) return "n/a";
  const whole = Math.max(0, Math.round(seconds));
  const hours = Math.floor(whole / 3600);
  const minutes = Math.floor((whole % 3600) / 60);
  const secs = whole % 60;
  if (hours > 0) return `${hours}h ${String(minutes).padStart(2, "0")}m ${String(secs).padStart(2, "0")}s`;
  if (minutes > 0) return `${minutes}m ${String(secs).padStart(2, "0")}s`;
  return `${secs}s`;
};

const updateElapsedTimers = () => {
  const now = new Date();
  document.querySelectorAll("[data-started-epoch]").forEach((node) => {
    const epoch = Number(node.getAttribute("data-started-epoch"));
    node.textContent = Number.isFinite(epoch) ? fmtElapsed(new Date(epoch), now) : "Start time unavailable";
  });
};

const escapeHtml = (value) => String(value ?? "")
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;");

const get = async (path) => {
  const response = await fetch(path, { cache: "no-store" });
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
};

const setText = (selector, value) => {
  document.querySelector(selector).textContent = value;
};

const empty = (message) => `<p class="muted">${escapeHtml(message)}</p>`;
const loading = (message = "Loading...") => `<p class="muted loading">${escapeHtml(message)}</p>`;
const errorBlock = (message) => `<p class="muted error-text">${escapeHtml(message)}</p>`;

const setLoading = (selector, message) => {
  document.querySelector(selector).innerHTML = loading(message);
};

const setError = (selector, error) => {
  const message = error instanceof Error ? error.message : String(error);
  document.querySelector(selector).innerHTML = errorBlock(message);
};

const detailRows = (pairs) => pairs
  .filter(([, value]) => value !== undefined && value !== null && value !== "")
  .map(([key, value]) => `<div><span>${escapeHtml(key)}</span><strong>${escapeHtml(fmtNumber(value))}</strong></div>`)
  .join("");

const detailItem = (title, pairs) => `
  <article class="detail-item">
    <h4>${escapeHtml(title)}</h4>
    <div class="detail-rows">${detailRows(pairs)}</div>
  </article>
`;

const commandName = (command = "") => {
  const match = command.match(/fto_(tool|find_candidates|center_bridge_pdb|verify_cases|handoff_manifest|extract_cases)(?:\.exe)?/);
  return match ? `fto_${match[1]}` : command;
};

const latestProgress = (overview) => overview.latest_edge || overview.latest_checkpoint || overview.latest_pdb;

const composedOverview = () => {
  const overview = appState.overview || {};
  return {
    ...overview,
    proof_summary: appState.proofSummary || overview.proof_summary,
    manifest: appState.manifest || overview.manifest,
  };
};

const renderTopFromState = () => {
  if (!appState.overview) return;
  const overview = composedOverview();
  const candidateProgress = parseCandidateProgress(appState.logs?.tail);
  const totalProgress = overview.candidate_progress_total || null;
  renderOverview(overview, candidateProgress, totalProgress);
  renderCurrentProgress(overview, candidateProgress, totalProgress);
};

const parseCandidateProgress = (text = "") => {
  const lines = String(text || "").trimEnd().split(/\r?\n/)
    .filter((line) => line.includes("candidate_progress") || line.includes("candidate_gpu"));
  if (!lines.length) return null;
  const parseLine = (line) => {
    const fields = {};
    line.replace(/(\w+)=("[^"]*"|[^\s]+)/g, (_, key, value) => {
      const cleaned = String(value).replace(/^"|"$/g, "");
      const number = Number(cleaned);
      fields[key] = Number.isFinite(number) && cleaned !== "" ? number : cleaned;
      return "";
    });
    fields.raw = line;
    if (fields.best_bridge_h === undefined && fields.best_center_bridge_h !== undefined) {
      fields.best_bridge_h = fields.best_center_bridge_h;
    }
    fields.telemetry = line.includes("candidate_gpu") ? "candidate_gpu" : "candidate_progress";
    if (fields.telemetry === "candidate_gpu") {
      fields.gpu_event = fields.event;
      fields.gpu_batch = fields.batch;
    }
    return fields;
  };
  const parsed = lines.map(parseLine);
  const fields = parsed[parsed.length - 1];
  const latestProgressFields = [...parsed].reverse().find((row) => row.telemetry === "candidate_progress");
  const elapsedSeconds = typeof fields.elapsed_ms === "number" ? fields.elapsed_ms / 1000 : 0;
  if (elapsedSeconds > 0 && typeof fields.evaluated === "number") {
    fields.evaluations_per_second_overall = fields.evaluated / elapsedSeconds;
  }
  for (let i = parsed.length - 2; i >= 0; --i) {
    const prev = parsed[i];
    if (typeof prev.elapsed_ms !== "number" || typeof prev.evaluated !== "number") continue;
    if (typeof fields.elapsed_ms !== "number" || typeof fields.evaluated !== "number") continue;
    const deltaMs = fields.elapsed_ms - prev.elapsed_ms;
    const deltaEvaluated = fields.evaluated - prev.evaluated;
    if (deltaMs > 0 && deltaEvaluated >= 0) {
      fields.evaluations_per_second_recent = deltaEvaluated / (deltaMs / 1000);
      fields.rate_window_evaluations = deltaEvaluated;
      fields.rate_window_ms = deltaMs;
      break;
    }
  }
  if (latestProgressFields) {
    [
      "unique_states",
      "kept",
      "best_h",
      "best_edge_h",
      "best_vertex_h",
      "best_center_h",
      "best_center_pair_h",
      "best_center_bridge_h",
      "best_bridge_h",
      "best_sample",
    ].forEach((key) => {
      if (fields[key] === undefined && latestProgressFields[key] !== undefined) {
        fields[key] = latestProgressFields[key];
      }
    });
  }
  return fields;
};

const layerRate = (meta = {}) => {
  const layers = Array.isArray(meta.layers) ? meta.layers : [];
  const latest = meta.latest_layer || layers[layers.length - 1] || {};
  if (typeof latest.new_states !== "number" || typeof latest.elapsed_ms !== "number") return undefined;
  const previous = layers.length >= 2 ? layers[layers.length - 2] : null;
  const previousElapsed = previous && typeof previous.elapsed_ms === "number" ? previous.elapsed_ms : 0;
  const deltaMs = latest.elapsed_ms - previousElapsed;
  return deltaMs > 0 ? latest.new_states / (deltaMs / 1000) : undefined;
};

const renderOverview = (overview, candidateProgress = null, totalProgress = null) => {
  setText("#rootPath", overview.root || "");

  const state = document.querySelector("#runState");
  state.textContent = overview.active ? "Active" : "Idle";
  state.className = `run-state ${overview.active ? "active" : "idle"}`;
  setText("#runReason", overview.active_reason || "");
  setText("#latestUpdate", fmtTime(overview.latest_update));
  setText("#generatedAt", `Refreshed ${fmtTime(overview.generated_at)}`);

  const edge = latestProgress(overview)?.metadata || {};
  const lowerBound = edge.edge_lower_bound;
  const through = edge.edge_no_solution_through;
  setText("#edgeReach", lowerBound === undefined ? "n/a" : `LB ${fmtNumber(lowerBound)}`);
  setText(
    "#edgeCoverage",
    lowerBound === undefined
      ? "No edge PDB progress found"
      : `${fmtPercent(edge.edge_coverage_percent)} covered, no solution through ${fmtNumber(through)}`
  );

  const bestH = totalProgress?.best_h ?? candidateProgress?.best_h;
  setText("#candidateBest", bestH == null ? "n/a" : `h ${fmtNumber(bestH)}`);
  setText(
    "#candidateBestDetail",
    bestH == null
      ? "No candidate progress found"
      : totalProgress
        ? `${fmtRate(totalProgress.evaluations_per_second_recent)} total across ${fmtNumber(totalProgress.active_logs)} logs, edge ${fmtNumber(totalProgress.best_edge_h)}, bridge ${fmtNumber(totalProgress.best_bridge_h)}`
        : `${fmtNumber(candidateProgress.evaluated)} / ${fmtNumber(candidateProgress.total)} in chunk, ${fmtRate(candidateProgress.evaluations_per_second_recent)}, edge ${fmtNumber(candidateProgress.best_edge_h)}, bridge ${fmtNumber(candidateProgress.best_bridge_h)}`
  );

  const proof = overview.proof_summary?.best || null;
  setText("#proofBest", proof?.certified_lower_bound == null ? "n/a" : `LB ${fmtNumber(proof.certified_lower_bound)}`);
  setText(
    "#proofBestDetail",
    proof?.proved_no_solution_through == null
      ? "No proof milestone found"
      : `no solution through ${fmtNumber(proof.proved_no_solution_through)}, ${proof.case || "unnamed case"}`
  );

  const manifest = overview.manifest || {};
  const warningCount = Number(manifest.warnings || 0) + Number(manifest.failed || 0);
  setText("#warningCount", warningCount);
  setText("#warningSource", manifest.path ? `${manifest.failed || 0} failed, ${manifest.warnings || 0} warnings` : "No manifest");

  const counts = overview.counts || {};
  setText("#jobCount", counts.processes || 0);
  setText("#artifactCount", (counts.checkpoints || 0) + (counts.pdbs || 0));
  setText("#reportCount", (counts.candidate_reports || 0) + (counts.proof_reports || 0));
  setText("#chunkCount", counts.chunks || 0);
};

const renderCurrentProgress = (overview, candidateProgress = null, totalProgress = null) => {
  if (candidateProgress || totalProgress) {
    setText("#progressSource", totalProgress ? "candidate search total" : "candidate search");
    document.querySelector("#currentProgress").innerHTML = [
      ["Total recent rate", fmtRate(totalProgress?.evaluations_per_second_recent)],
      ["Total overall rate", fmtRate(totalProgress?.evaluations_per_second_overall)],
      ["Active logs", totalProgress?.active_logs],
      ["Total evaluated", totalProgress?.evaluated],
      ["Total unique states", totalProgress?.unique_states],
      ["Best h", totalProgress?.best_h ?? candidateProgress?.best_h],
      ["Selected log rate", fmtRate(candidateProgress?.evaluations_per_second_recent)],
      ["Selected evaluated", candidateProgress?.evaluated],
      ["Chunk total", candidateProgress?.total],
      ["Unique states", candidateProgress?.unique_states],
      ["Kept", candidateProgress?.kept],
      ["Best edge h", totalProgress?.best_edge_h ?? candidateProgress?.best_edge_h],
      ["Best center h", candidateProgress?.best_center_h],
      ["Best bridge h", totalProgress?.best_bridge_h ?? candidateProgress?.best_bridge_h],
      ["Selected overall rate", fmtRate(candidateProgress?.evaluations_per_second_overall)],
      ["GPU event", candidateProgress?.gpu_event],
      ["GPU batch", candidateProgress?.gpu_batch],
      ["GPU window", candidateProgress?.gpu_window_ms === undefined ? undefined : `${fmtNumber(candidateProgress.gpu_window_ms)} ms`],
      ["Rate window", candidateProgress?.rate_window_ms === undefined ? undefined : `${fmtNumber(candidateProgress.rate_window_evaluations)} eval / ${fmtNumber(candidateProgress.rate_window_ms)} ms`],
      ["Elapsed", candidateProgress?.elapsed_ms === undefined ? undefined : `${fmtNumber(candidateProgress.elapsed_ms)} ms`],
    ].map(([label, value]) => `
      <div>
        <span>${escapeHtml(label)}</span>
        <strong>${escapeHtml(fmtNumber(value))}</strong>
      </div>
    `).join("");
    return;
  }

  const progress = latestProgress(overview);
  if (!progress) {
    document.querySelector("#currentProgress").innerHTML = empty("No checkpoint or PDB metadata found.");
    setText("#progressSource", "");
    return;
  }

  const meta = progress.metadata || {};
  const layer = meta.latest_layer || {};
  const statesPerSecond = layerRate(meta);
  const title = progress.name || progress.checkpoint_dir || progress.table_path || progress.path;
  setText("#progressSource", title || "");

  document.querySelector("#currentProgress").innerHTML = [
    ["Completed depth", meta.completed_depth ?? meta.max_depth_completed],
    ["Target depth", meta.target_max_depth],
    ["Visited", meta.visited],
    ["Coverage", fmtPercent(meta.edge_coverage_percent)],
    ["Frontier", meta.frontier_size],
    ["Latest new states", layer.new_states],
    ["Layer rate", fmtRate(statesPerSecond, "states/s")],
    ["Layer time", layer.elapsed_ms === undefined ? undefined : `${fmtNumber(layer.elapsed_ms)} ms`],
    ["GPU", meta.cuda_device_name],
  ].map(([label, value]) => `
    <div>
      <span>${escapeHtml(label)}</span>
      <strong>${escapeHtml(fmtNumber(value))}</strong>
    </div>
  `).join("");
};

const renderProcesses = (data) => {
  const processes = data.processes || [];
  document.querySelector("#processes").innerHTML = processes.length
    ? processes.map((process) => {
        const started = parseStarted(process.started);
        const elapsedAttr = started ? ` data-started-epoch="${started.getTime()}"` : "";
        return `
          <article class="detail-item">
            <h4>${escapeHtml(commandName(process.command || process.name))}</h4>
            <div class="elapsed"${elapsedAttr}>${escapeHtml(fmtElapsed(started))}</div>
            <div class="detail-rows">
              ${detailRows([
                ["PID", process.pid],
                ["Started at", started ? fmtTime(started) : undefined],
                ["Command", process.command],
              ])}
            </div>
          </article>
        `;
      }).join("")
    : empty("No fto_* processes found.");
  updateElapsedTimers();
};

const renderCheckpoints = (data) => {
  const checkpoints = (data.checkpoints || []).slice(0, 10);
  document.querySelector("#checkpoints").innerHTML = checkpoints.length
    ? checkpoints.map((checkpoint) => {
        const meta = checkpoint.metadata || {};
        const layer = meta.latest_layer || {};
        return detailItem(checkpoint.name, [
          ["Depth", meta.completed_depth],
          ["Target", meta.target_max_depth],
          ["Visited", meta.visited],
          ["Coverage", fmtPercent(meta.edge_coverage_percent)],
          ["Frontier", meta.frontier_size],
          ["Latest new states", layer.new_states],
          ["Layer rate", fmtRate(layerRate(meta), "states/s")],
          ["Engine", meta.engine],
          ["GPU", meta.cuda_device_name],
          ["Updated", fmtTime(checkpoint.mtime)],
          ["Path", checkpoint.checkpoint_dir],
          ["Table checksum", meta.table_checksum64],
          ["Frontier checksum", meta.frontier_checksum64],
        ]);
      }).join("")
    : empty("No checkpoint metadata found.");
};

const renderPdbs = (data) => {
  const pdbs = (data.pdbs || []).slice(0, 10);
  document.querySelector("#pdbs").innerHTML = pdbs.length
    ? pdbs.map((pdb) => {
        const meta = pdb.metadata || {};
        return detailItem(pdb.name, [
          ["Type", pdb.pdb_kind === "center_bridge" ? "center bridge" : "edge"],
          ["Depth", meta.max_depth_completed],
          ["Visited", meta.visited],
          ["Coverage", fmtPercent(meta.bridge_coverage_percent ?? meta.edge_coverage_percent)],
          ["Layer rate", fmtRate(layerRate(meta), "states/s")],
          ["Bridge full orbit", meta.full_orbit],
          ["Bridge mask orbit", meta.mask_orbit],
          ["Bridge mask color", meta.mask_color],
          ["Validation", meta.validation_ok === true ? "ok" : meta.validation_run === false ? "not run" : meta.validation_ok],
          ["Checksum", meta.checksum64],
          ["Engine", meta.engine],
          ["GPU", meta.cuda_device_name],
          ["Updated", fmtTime(pdb.mtime)],
          ["Path", pdb.table_path],
        ]);
      }).join("")
    : empty("No PDB sidecar metadata found.");
};

const renderReports = (data) => {
  const runs = data.candidate_runs || [];
  document.querySelector("#candidateRuns").innerHTML = runs.length
    ? runs.slice(0, 8).map((run) => {
        const best = run.best || {};
        return detailItem(run.run_name, [
          ["Chunks/reports", run.reports],
          ["Samples", run.samples],
          ["Rows kept", run.rows],
          ["Best h", best.initial_h],
          ["Best edge h", best.edge_h],
          ["Best bridge h", best.center_bridge_h ?? best.bridge_h],
          ["Best center h", best.center_h],
          ["Best sample", best.sample],
          ["Best source", run.best_path],
          ["Updated", fmtTime(run.latest_update)],
          ["Errors", run.errors],
        ]);
      }).join("")
    : empty("No candidate runs found.");

  const renderGroup = (reports, emptyText) => reports.length
    ? reports.slice(0, 10).map((report) => {
        const summary = report.summary || {};
        const header = report.header || {};
        return detailItem(report.path, [
          ["Rows", report.rows],
          ["Samples", summary.samples ?? header.samples],
          ["Kept", summary.kept ?? header.keep],
          ["Passed", summary.passed],
          ["Failed", summary.failed],
          ["Max proved through", report.max_proved_no_solution_through],
          ["Certified LB", report.certified_lower_bound],
          ["GPU prefix", summary.gpu_prefix_enabled ?? header.gpu_prefix_enabled],
          ["GPU prefix depth", summary.gpu_prefix_depth ?? header.gpu_prefix_depth],
          ["GPU IDA", summary.gpu_recursive_ida ?? header.gpu_recursive_ida],
          ["GPU IDA depth", summary.gpu_recursive_depth ?? header.gpu_recursive_depth],
          ["Mode", summary.mode ?? header.mode],
          ["Updated", fmtTime(report.mtime)],
          ["Errors", report.errors?.length || 0],
        ]);
      }).join("")
    : empty(emptyText);
  document.querySelector("#candidateReports").innerHTML = renderGroup(data.candidates || [], "No candidate JSONL reports found.");
  document.querySelector("#proofReports").innerHTML = renderGroup(data.proofs || [], "No proof JSONL reports found.");
};

const renderChunks = (data) => {
  const runs = data.runs || [];
  const chunks = data.chunks || [];
  const total = data.total || 0;
  const offset = data.offset || 0;
  const limit = data.limit || appState.chunkLimit;
  const selectedRun = data.run || appState.chunkRun || "";
  appState.chunkOffset = offset;

  const options = [
    `<option value="">All runs</option>`,
    ...runs.map((run) => (
      `<option value="${escapeHtml(run.run_name)}">${escapeHtml(run.run_name)} (${fmtNumber(run.chunks)})</option>`
    )),
  ].join("");
  if (chunkRunSelect.innerHTML !== options) {
    chunkRunSelect.innerHTML = options;
  }
  if ([...chunkRunSelect.options].some((option) => option.value === selectedRun)) {
    chunkRunSelect.value = selectedRun;
  } else {
    chunkRunSelect.value = "";
    appState.chunkRun = "";
  }

  setText("#chunkCount", total);
  const first = total === 0 ? 0 : offset + 1;
  const last = Math.min(total, offset + chunks.length);
  setText("#chunkPageInfo", total === 0 ? "No chunks" : `${fmtNumber(first)}-${fmtNumber(last)} of ${fmtNumber(total)}`);
  chunkNewerButton.disabled = offset <= 0;
  chunkOlderButton.disabled = offset + limit >= total;

  const path = (chunk, key) => chunk.paths?.[key]?.path;
  const proofTime = (proof = {}) => (
    typeof proof.total_time_ms === "number" ? fmtDuration(proof.total_time_ms / 1000) : undefined
  );
  const msValue = (value) => (typeof value === "number" ? `${fmtNumber(value)} ms` : undefined);

  document.querySelector("#chunks").innerHTML = chunks.length
    ? chunks.map((chunk) => {
        const best = chunk.best || {};
        const summary = chunk.candidate_summary || {};
        const proof = chunk.proof || {};
        return detailItem(`${chunk.run_name} chunk ${String(chunk.chunk).padStart(4, "0")}`, [
          ["Status", chunk.skip_reason ? `${chunk.status}: ${chunk.skip_reason}` : chunk.status],
          ["Started", fmtTime(chunk.started)],
          ["Finished", fmtTime(chunk.finished)],
          ["Wall time", fmtDuration(chunk.wall_seconds)],
          ["Candidate search", fmtDuration(chunk.search_seconds)],
          ["Verify/extract/manifest", fmtDuration(chunk.verify_seconds)],
          ["Mode", summary.mode],
          ["Seed", chunk.seed],
          ["Evaluated", chunk.evaluated],
          ["Eval/s", fmtRate(chunk.evaluations_per_second)],
          ["Unique states", chunk.unique_states],
          ["Kept", chunk.kept],
          ["Best h", best.h],
          ["Best edge h", best.edge_h],
          ["Best bridge h", best.bridge_h],
          ["Best center h", best.center_h],
          ["Best center-pair h", best.center_pair_h],
          ["Best sample", best.sample],
          ["Proof passed", proof.passed],
          ["Proof failed", proof.failed],
          ["Max proved through", proof.max_proved_no_solution_through],
          ["Certified LB", proof.certified_lower_bound],
          ["Proof nodes", proof.total_nodes],
          ["Proof time", proofTime(proof)],
          ["GPU batches", summary.gpu_batches],
          ["GPU target batch", summary.gpu_target_batch],
          ["GPU candidates", summary.gpu_rank_mutation_candidates],
          ["GPU avg batch", summary.gpu_rank_mutation_avg_batch],
          ["GPU window", msValue(summary.gpu_rank_mutation_window_ms)],
          ["GPU wait", msValue(summary.gpu_rank_mutation_wait_ms)],
          ["Bridge GPU lookups", summary.bridge_lookups_gpu],
          ["Bridge CPU lookups", summary.bridge_lookups_cpu],
          ["Candidate report", path(chunk, "candidates")],
          ["Proof report", path(chunk, "proofs")],
          ["Progress log", path(chunk, "progress_log")],
          ["Updated", fmtTime(chunk.latest_update)],
          ["Errors", chunk.errors?.length || 0],
        ]);
      }).join("")
    : empty("No chunk logs found for this selection.");
};

const renderManifest = (overview) => {
  const manifest = overview.manifest;
  if (!manifest) {
    document.querySelector("#manifest").innerHTML = empty("No handoff manifest found.");
    return;
  }
  const devices = manifest.cuda_devices || [];
  document.querySelector("#manifest").innerHTML = [
    detailItem("Manifest", [
      ["Artifacts", manifest.artifact_count],
      ["Warnings", manifest.warnings],
      ["Failed", manifest.failed],
      ["Bytes", manifest.total_bytes],
      ["Updated", fmtTime(manifest.mtime)],
      ["Path", manifest.path],
    ]),
    ...devices.map((device) => detailItem(device.name || "CUDA device", [
      ["CC", device.cc],
      ["SMs", device.sms],
      ["Memory bytes", device.global_mem_bytes],
      ["Clock kHz", device.clock_khz],
      ["Memory clock kHz", device.memory_clock_khz],
      ["Bus width bits", device.memory_bus_width_bits],
    ])),
  ].join("");
};

const lastUsefulLines = (text, count = 18) => {
  const lines = String(text || "").trimEnd().split(/\r?\n/).filter(Boolean);
  return lines.slice(-count).join("\n");
};

const renderLogs = (data) => {
  const logs = data.logs || [];
  const selected = data.selected?.path || "";
  const current = logSelect.value;
  logSelect.innerHTML = logs.map((log) => `<option value="${escapeHtml(log.path)}">${escapeHtml(log.path)}</option>`).join("");
  if (selected) logSelect.value = selected;
  if (current && logs.some((log) => log.path === current) && !selected) logSelect.value = current;

  const tail = data.tail_error || data.tail || "No logs found in data/logs/*.log.";
  document.querySelector("#logPreview").textContent = lastUsefulLines(tail);
  document.querySelector("#logTail").textContent = tail;
};

const isOpen = (selector) => document.querySelector(selector)?.open;

const shouldLoadLazy = (key, force, intervalMs) => {
  if (force) return true;
  const previous = lazyLastLoaded[key] || 0;
  return Date.now() - previous >= intervalMs;
};

const logQuery = () => {
  const params = new URLSearchParams({
    limit: "60",
    tail_bytes: "32768",
  });
  if (logSelect.value) params.set("path", logSelect.value);
  return params.toString();
};

const loadProofSummary = async (generation) => {
  try {
    const data = await get("/api/proof-summary");
    if (generation !== refreshGeneration) return;
    appState.proofSummary = data.proof_summary || null;
    renderTopFromState();
  } catch (error) {
    if (generation === refreshGeneration) setText("#proofBestDetail", `Proof summary failed: ${error.message}`);
  }
};

const loadArtifacts = async (generation) => {
  setLoading("#checkpoints", "Loading checkpoints...");
  setLoading("#pdbs", "Loading PDB tables...");
  get("/api/checkpoints?limit=10")
    .then((data) => {
      if (generation === refreshGeneration) renderCheckpoints(data);
    })
    .catch((error) => {
      if (generation === refreshGeneration) setError("#checkpoints", error);
    });
  get("/api/pdbs?limit=10")
    .then((data) => {
      if (generation === refreshGeneration) renderPdbs(data);
    })
    .catch((error) => {
      if (generation === refreshGeneration) setError("#pdbs", error);
    });
};

const loadReports = async (generation) => {
  setLoading("#candidateRuns", "Loading candidate runs...");
  setLoading("#candidateReports", "Loading candidate reports...");
  setLoading("#proofReports", "Loading proof reports...");
  try {
    const data = await get("/api/reports?limit=20");
    if (generation !== refreshGeneration) return;
    appState.proofSummary = data.proof_summary || appState.proofSummary;
    renderReports(data);
    renderTopFromState();
  } catch (error) {
    if (generation !== refreshGeneration) return;
    setError("#candidateRuns", error);
    setError("#candidateReports", error);
    setError("#proofReports", error);
  }
};

const loadChunks = async (generation) => {
  setLoading("#chunks", "Loading chunk history...");
  const params = new URLSearchParams({
    limit: String(appState.chunkLimit),
    offset: String(appState.chunkOffset),
  });
  if (appState.chunkRun) params.set("run", appState.chunkRun);
  try {
    const data = await get(`/api/chunks?${params.toString()}`);
    if (generation !== refreshGeneration) return;
    renderChunks(data);
  } catch (error) {
    if (generation === refreshGeneration) setError("#chunks", error);
  }
};

const loadManifest = async (generation) => {
  setLoading("#manifest", "Loading manifest...");
  try {
    const data = await get("/api/manifest");
    if (generation !== refreshGeneration) return;
    appState.manifest = data.manifest || null;
    renderManifest(composedOverview());
    renderTopFromState();
  } catch (error) {
    if (generation === refreshGeneration) setError("#manifest", error);
  }
};

const loadOpenLazySections = (generation, force = false) => {
  if (isOpen("#artifactsDetails") && shouldLoadLazy("artifacts", force, 15000)) {
    lazyLastLoaded.artifacts = Date.now();
    loadArtifacts(generation);
  }
  if (isOpen("#reportsDetails") && shouldLoadLazy("reports", force, 30000)) {
    lazyLastLoaded.reports = Date.now();
    loadReports(generation);
  }
  if (isOpen("#chunksDetails") && shouldLoadLazy("chunks", force, 30000)) {
    lazyLastLoaded.chunks = Date.now();
    loadChunks(generation);
  }
  if (isOpen("#manifestDetails") && shouldLoadLazy("manifest", force, 30000)) {
    lazyLastLoaded.manifest = Date.now();
    loadManifest(generation);
  }
};

const refresh = async () => {
  const generation = ++refreshGeneration;
  refreshButton.disabled = true;

  const overviewPromise = get("/api/overview")
    .then((overview) => {
      if (generation !== refreshGeneration) return;
      appState.overview = overview;
      renderTopFromState();
    })
    .catch((error) => {
      if (generation === refreshGeneration) {
        setText("#runReason", error.message);
        document.querySelector("#runState").textContent = "Error";
      }
    });

  const processesPromise = get("/api/processes")
    .then((processes) => {
      if (generation === refreshGeneration) renderProcesses(processes);
    })
    .catch((error) => {
      if (generation === refreshGeneration) setError("#processes", error);
    });

  const logsPromise = get(`/api/logs?${logQuery()}`)
    .then((logs) => {
      if (generation !== refreshGeneration) return;
      appState.logs = logs;
      renderLogs(logs);
      renderTopFromState();
    })
    .catch((error) => {
      if (generation === refreshGeneration) {
        document.querySelector("#logPreview").textContent = error.message;
      }
    });

  loadProofSummary(generation);
  loadOpenLazySections(generation);

  await Promise.allSettled([overviewPromise, processesPromise, logsPromise]);
  if (generation === refreshGeneration) refreshButton.disabled = false;
};

const schedule = () => {
  if (refreshTimer) window.clearInterval(refreshTimer);
  if (!elapsedTimer) elapsedTimer = window.setInterval(updateElapsedTimers, 1000);
  if (autoRefresh.checked) refreshTimer = window.setInterval(refresh, 5000);
};

refreshButton.addEventListener("click", refresh);
autoRefresh.addEventListener("change", schedule);
logSelect.addEventListener("change", refresh);
chunkRunSelect.addEventListener("change", () => {
  appState.chunkRun = chunkRunSelect.value;
  appState.chunkOffset = 0;
  lazyLastLoaded.chunks = 0;
  loadChunks(refreshGeneration);
});
chunkNewerButton.addEventListener("click", () => {
  appState.chunkOffset = Math.max(0, appState.chunkOffset - appState.chunkLimit);
  lazyLastLoaded.chunks = 0;
  loadChunks(refreshGeneration);
});
chunkOlderButton.addEventListener("click", () => {
  appState.chunkOffset += appState.chunkLimit;
  lazyLastLoaded.chunks = 0;
  loadChunks(refreshGeneration);
});
document.querySelectorAll("[data-lazy-section]").forEach((details) => {
  details.addEventListener("toggle", () => {
    if (details.open) loadOpenLazySections(refreshGeneration, true);
  });
});

setLoading("#processes", "Loading active jobs...");
setLoading("#currentProgress", "Loading current progress...");
document.querySelector("#logPreview").textContent = "Loading recent log...";
setLoading("#checkpoints", "Open Artifacts to load checkpoints.");
setLoading("#pdbs", "Open Artifacts to load PDB tables.");
setLoading("#candidateRuns", "Open Reports to load candidate runs.");
setLoading("#candidateReports", "Open Reports to load candidate reports.");
setLoading("#proofReports", "Open Reports to load proof reports.");
setLoading("#chunks", "Open Chunks to browse chunk history.");
setLoading("#manifest", "Open Manifest / GPU to load manifest details.");

refresh().catch((error) => {
  document.querySelector("#logPreview").textContent = error.message;
});
schedule();
