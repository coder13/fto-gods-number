const refreshButton = document.querySelector("#refreshButton");
const autoRefresh = document.querySelector("#autoRefresh");
const logSelect = document.querySelector("#logSelect");
const chunkRunSelect = document.querySelector("#chunkRunSelect");
const chunkNewerButton = document.querySelector("#chunkNewerButton");
const chunkOlderButton = document.querySelector("#chunkOlderButton");
const proofNewerButton = document.querySelector("#proofNewerButton");
const proofOlderButton = document.querySelector("#proofOlderButton");

let refreshTimer = null;
let elapsedTimer = null;
let refreshGeneration = 0;
const lazyLastLoaded = {};

const appState = {
  overview: null,
  logs: null,
  proofSummary: null,
  proofSummaryError: null,
  overviewError: null,
  manifest: null,
  chunkRun: "",
  chunkOffset: 0,
  chunkLimit: 8,
  proofOffset: 0,
  proofLimit: 20,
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

const fmtPlainRate = (value, unit) => fmtRate(value, unit);

const fmtBool = (value) => {
  if (value === true) return "yes";
  if (value === false) return "no";
  if (value === undefined || value === null || value === "") return "n/a";
  return value;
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

const STAT_HELP = {
  "State": "Whether any FTO search, probe, verifier, manifest, or helper process is currently running.",
  "Campaign": "The long-running lower-bound campaign log the monitor is reading.",
  "Edge Reach": "How far the edge-only pattern database has proven edge positions are reachable.",
  "Candidate Best": "The strongest heuristic score seen in recent candidate-search telemetry.",
  "Proof LB": "The strongest durable lower bound from verifier proof reports.",
  "Latest Update": "The newest timestamp seen across monitored logs and artifacts.",
  "Warnings": "Manifest failures and warnings that need attention before trusting artifacts.",
  "Candidate Search": "The job that generates and scores many states to find promising verifier targets.",
  "Probing": "The job that periodically takes the best candidates and asks the verifier to prove deeper bounds.",
  "Verification": "The job that produces durable proof reports. This is what actually raises the lower bound.",
  "Branch rate": "How many active-prefix verifier branches were completed per second in the latest metrics window.",
  "Node rate": "How many verifier search nodes were processed per second in the latest metrics window.",
  "GPU node rate": "How many verifier nodes were handled inside GPU IDA batches per second in the latest metrics window.",
  "GPU node share": "The percent of active-depth verifier nodes that have been counted as GPU IDA batch work.",
  "Avg nodes/branch": "Average active-depth nodes consumed per completed active-prefix branch so far.",
  "Metric window": "Elapsed time covered by the latest verifier metrics delta.",
  "Throughput": "How quickly candidate search is evaluating states right now.",
  "Best Candidate": "The best candidate-search state seen in current telemetry.",
  "Orbit Pressure": "Extra center-orbit pressure signals used to prefer candidates that may be hard for the verifier.",
  "GPU Work": "Whether candidate search is recently submitting batches to the GPU.",
  "PDB Progress": "Progress for pattern database generation when candidate search is not the active job.",
  "Latest Layer": "The most recent pattern-database BFS layer reported by metadata.",
  "Recent rate": "Evaluations per second over the newest telemetry window.",
  "Overall": "Average evaluations per second over the visible run telemetry.",
  "Evaluated": "How many candidate states this job has scored.",
  "Unique": "How many distinct candidate states survived duplicate filtering.",
  "Kept": "How many top candidates were retained in the report.",
  "Active logs": "How many recent progress logs are still updating.",
  "Best h": "The largest admissible heuristic value seen for a candidate. Higher is more promising.",
  "Best edge h": "The edge projection distance for the best candidate.",
  "Best bridge h": "The best center-bridge projection distance seen for the candidate.",
  "Edge": "The edge projection distance. Higher usually means a harder edge component.",
  "Bridge": "The center-bridge projection distance. Higher means that bridge projection is farther from solved.",
  "Center": "The combined regular-center projection distance used by the heuristic stack.",
  "Center pair": "The best center-pair projection distance for the candidate.",
  "Center0": "The distance in center orbit 0.",
  "Center1": "The distance in center orbit 1.",
  "Vertex": "The vertex projection distance.",
  "Sample": "The candidate sample index inside the run.",
  "Conflict score": "A score for how much the two center orbits resist being improved together.",
  "Best child h": "Best heuristic value found among one-move children while scoring orbit pressure.",
  "Escape moves": "How many moves quickly reduce the orbit conflict score. Lower can be more interesting.",
  "Conflict moves": "How many moves keep or increase orbit conflict pressure.",
  "Macro used": "Whether the candidate came from an edge-neutral macro mutation.",
  "GPU work": "The newest GPU batch activity reported by candidate search.",
  "Batch": "The GPU batch size or batch index reported by the latest GPU event.",
  "Window": "Wall-clock time covered by the latest GPU scoring window.",
  "Selected rate": "Evaluations per second for the selected log tail, rather than the aggregate total.",
  "Selected elapsed": "Elapsed time reported by the selected progress log.",
  "Cadence": "How often the campaign launches verifier probes.",
  "Probe depth": "The verifier depth range used for periodic top-candidate probes.",
  "Probe runs": "How many probe batches have started in this campaign log.",
  "Completed probes": "How many probe batches have completed in this campaign log.",
  "Gate filters": "Minimum candidate scores required before probing, so verifier time goes to plausible states.",
  "Skip existing proofs": "Whether probes avoid re-verifying a candidate that already has a matching proof.",
  "Certified LB": "The proved lower bound. If no solution exists through depth d, the lower bound is d+1.",
  "Proved through": "The deepest depth for which the verifier proved no solution for a candidate.",
  "Nodes": "The number of search nodes explored by the verifier for the proof.",
  "Proof time": "How long the verifier reported spending on proof search.",
  "Verifier rate": "Verifier search nodes per second for this proof report.",
  "GPU IDA rate": "GPU recursive IDA search nodes per second for this proof report.",
  "GPU IDA nodes": "Verifier search nodes handled by the GPU recursive IDA path for this proof report.",
  "GPU node %": "Percent of verifier search nodes handled by GPU recursive IDA. Higher means verifier work is moving onto the GPU.",
  "GPU IDA time": "Verifier-reported time spent in GPU recursive IDA for this proof report.",
  "GPU IDA batches": "Number of GPU recursive IDA batches submitted by the verifier.",
  "GPU queue wait": "Time the CPU had to wait for an in-flight GPU verifier batch before it could submit more work.",
  "GPU prefix time": "Time spent scoring verifier prefixes on the GPU before recursive search.",
  "Probe runtime": "Elapsed wall-clock time for the most recent probe batch.",
  "Active depth": "The verifier depth currently being searched. For lower-bound work, finishing this depth with no solution raises the bound.",
  "Branch progress": "Progress through deterministic GPU-prefix survivor branches for the current verifier depth.",
  "Branches done": "How many survivor-prefix branches have been fully searched and checkpointed for the active depth.",
  "Branches left": "How many survivor-prefix branches remain for the active verifier depth.",
  "Branch total": "Total survivor-prefix branches that must be exhausted for the active verifier depth.",
  "Active depth nodes": "Verifier nodes counted so far inside the current active depth.",
  "Checkpoint": "Resumable verifier checkpoint sidecar. Rerunning the verifier command can skip completed depths and branches recorded here.",
  "Case": "The candidate case that produced the best proof milestone.",
  "Current proof": "The proof report currently being written by an active verifier process.",
  "Current case": "The verifier case file currently being checked.",
  "Current depth": "The no-solution-through depth currently being checked.",
  "Found solutions": "Rows where the verifier found a solution instead of proving a lower-bound milestone.",
  "Proof": "Repository-relative path to the proof report.",
  "Found": "Whether this proof report found a solution. For lower-bound proofs, no is the useful outcome.",
  "Depth": "The search or PDB depth being reported.",
  "Target": "The requested final depth for this job.",
  "Passed": "Rows that completed successfully in a proof or test report.",
  "Failed": "Rows that failed in a proof or test report. This should stay zero.",
  "Rows": "Data rows found in this JSONL report.",
  "Samples": "Candidate samples requested or recorded by this run.",
  "Mode": "The candidate-search mode or verifier mode used by this report.",
  "Seed": "The random seed used so this chunk can be reproduced.",
  "Wall time": "Elapsed real-world time from chunk start to chunk finish.",
  "Candidate search": "Time spent generating and scoring candidates in this chunk.",
  "Verify/extract/manifest": "Time spent extracting cases, verifying, and checking artifacts after candidate search.",
  "Eval/s": "Candidate evaluations per second for this chunk.",
  "Unique states": "Distinct states after duplicate filtering.",
  "Best conflict": "Best orbit conflict score found in this report or chunk.",
  "Macro": "Whether a retained candidate used a mined macro mutation.",
  "Proof passed": "Verifier cases that completed successfully.",
  "Proof failed": "Verifier cases that failed or errored. This should stay zero.",
  "Max proved through": "Deepest no-solution-through depth in this proof report.",
  "Proof nodes": "Verifier search nodes explored for this chunk or report.",
  "GPU batches": "Number of candidate scoring batches submitted to the GPU.",
  "GPU target batch": "Requested candidate batch size for GPU scoring.",
  "GPU candidates": "Candidate mutations scored through the GPU rank path.",
  "GPU avg batch": "Average number of candidates per GPU rank batch.",
  "GPU window": "Time covered by GPU rank mutation work.",
  "GPU wait": "Time candidate search waited for GPU rank mutation results.",
  "Bridge GPU lookups": "Center-bridge table lookups performed by GPU scoring.",
  "Bridge CPU lookups": "Center-bridge table lookups performed by CPU scoring.",
  "Conflict scoring": "Whether orbit conflict scoring was enabled.",
  "Conflict scored": "How many candidates received orbit conflict scoring.",
  "Conflict child scores": "How many child states were scored while measuring orbit pressure.",
  "Macro rate": "Percent chance of applying a loaded macro during mutation.",
  "Macros loaded": "How many mined macros were loaded by candidate search.",
  "Macro attempts": "How many times candidate search tried to use a macro.",
  "Macro candidates": "How many candidate states came from macro mutation attempts.",
  "Updated": "When this artifact, log, or report was last modified.",
  "Path": "Repository-relative path to the artifact or report.",
  "Table": "The PDB table or checkpoint artifact.",
  "Kind": "Whether this table is edge-only, center-bridge, or a checkpoint.",
  "Status": "Current job or chunk status.",
  "Started": "When this job or chunk started.",
  "Command": "The command line used to launch this active job.",
  "Visited": "How many states the PDB generator has marked as reached.",
  "Coverage": "Percent of the projection state space reached by the generated PDB.",
  "Frontier": "Number of states in the newest BFS frontier.",
  "New states": "States newly reached in the latest BFS layer.",
  "Layer time": "Time spent generating the latest BFS layer.",
};

const helpFor = (label) => STAT_HELP[label] || `${label}: telemetry from the current run log or report.`;

const statLabel = (label, className = "") => {
  const classAttr = className ? ` class="${escapeHtml(className)}"` : "";
  return `<span${classAttr} title="${escapeHtml(helpFor(label))}">${escapeHtml(label)}</span>`;
};

const applyLabelTooltips = () => {
  document.querySelectorAll(".label").forEach((node) => {
    const label = node.textContent.trim();
    if (label && !node.getAttribute("title")) {
      node.setAttribute("title", helpFor(label));
    }
  });
};

const get = async (path) => {
  const response = await fetch(path, { cache: "no-store" });
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
};

const setText = (selector, value) => {
  const node = document.querySelector(selector);
  if (node) node.textContent = value;
};

const empty = (message) => `<p class="muted">${escapeHtml(message)}</p>`;
const loading = (message = "Loading...") => `<p class="muted loading">${escapeHtml(message)}</p>`;
const errorBlock = (message) => `<p class="muted error-text">${escapeHtml(message)}</p>`;

const setLoading = (selector, message) => {
  document.querySelector(selector).innerHTML = loading(message);
};

const setLoadingIfEmpty = (selector, message) => {
  const node = document.querySelector(selector);
  if (!node) return;
  const text = node.textContent.trim();
  if (!node.innerHTML.trim() || node.querySelector(".loading") || text.startsWith("Open ")) {
    node.innerHTML = loading(message);
  }
};

const setError = (selector, error) => {
  const message = error instanceof Error ? error.message : String(error);
  document.querySelector(selector).innerHTML = errorBlock(message);
};

const detailRows = (pairs) => pairs
  .filter(([, value]) => value !== undefined && value !== null && value !== "")
  .map(([key, value]) => `<div>${statLabel(key)}<strong>${escapeHtml(fmtNumber(value))}</strong></div>`)
  .join("");

const hasValue = (value) => value !== undefined && value !== null && value !== "" && value !== "n/a";
const positiveValue = (value) => typeof value === "number" ? value > 0 : hasValue(value);

const compactRows = (pairs) => pairs
  .filter(([, value]) => hasValue(value))
  .map(([key, value]) => `<div>${statLabel(key)}<strong>${escapeHtml(fmtNumber(value))}</strong></div>`)
  .join("");

const progressPanel = ({ title, value, detail, rows = [], tone = "" }) => {
  const body = compactRows(rows);
  return `
    <article class="progress-panel ${tone ? `progress-panel-${escapeHtml(tone)}` : ""}">
      ${statLabel(title, "label")}
      <strong>${escapeHtml(fmtNumber(value))}</strong>
      ${hasValue(detail) ? `<small>${escapeHtml(detail)}</small>` : ""}
      ${body ? `<div class="progress-panel-rows">${body}</div>` : ""}
    </article>
  `;
};

const dataTable = (columns, rows, emptyText) => {
  if (!rows.length) return empty(emptyText);
  return `
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>${columns.map((column) => `<th>${statLabel(column.label)}</th>`).join("")}</tr>
        </thead>
        <tbody>
          ${rows.map((row) => `
            <tr>
              ${columns.map((column) => {
                const value = column.value(row);
                return `<td>${escapeHtml(fmtNumber(value))}</td>`;
              }).join("")}
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
};

const fileName = (path) => {
  if (!path) return path;
  return String(path).split(/[\\/]/).filter(Boolean).pop() || path;
};

const proofName = (path) => {
  const name = fileName(path);
  const match = String(name).match(/(top\d+_lower\d+\.jsonl)$/);
  return match ? match[1] : name;
};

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
      "best_center0_h",
      "best_center1_h",
      "best_center_pair_h",
      "best_center_bridge_h",
      "best_bridge_h",
      "best_orbit_conflict_score",
      "best_orbit_best_child_h",
      "best_orbit_escape_moves",
      "best_orbit_conflict_moves",
      "best_macro_applied",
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

const activeGateText = (campaign = {}) => [
  ["h", campaign.probe_min_h],
  ["edge", campaign.probe_min_edge],
  ["bridge", campaign.probe_min_bridge],
  ["pressure", campaign.probe_min_bridge_pressure],
  ["center", campaign.probe_min_center],
  ["pair", campaign.probe_min_center_pair],
  ["conflict", campaign.probe_min_orbit_conflict],
  ["escape max", campaign.probe_max_orbit_escape_moves],
]
  .filter(([, value]) => typeof value === "number" && value >= 0)
  .map(([label, value]) => `${label} ${fmtNumber(value)}`)
  .join(", ");

const epochMs = (value) => {
  if (!value) return null;
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? null : parsed.getTime();
};

const renderProgressStory = (overview, candidateProgress = null, totalProgress = null) => {
  const campaign = overview.campaign || {};
  const proofSummary = overview.proof_summary || {};
  const proof = proofSummary.best || {};
  const checkpoint = proofSummary.active_checkpoint || overview.latest_verifier_checkpoint || {};
  const metrics = proofSummary.active_metrics || overview.latest_verifier_metrics || {};
  const bestH = totalProgress?.best_h ?? candidateProgress?.best_h;
  const searchRate = totalProgress?.evaluations_per_second_recent ?? candidateProgress?.evaluations_per_second_recent;
  const candidateState = (totalProgress?.active_logs || candidateProgress) ? "Active" : "Waiting";

  const probeStartMs = epochMs(campaign.latest_probe_start);
  const probeDoneMs = epochMs(campaign.latest_probe_done);
  const probeRuns = Number(campaign.probe_runs || 0);
  const probeDone = Number(campaign.probe_done || 0);
  const gates = activeGateText(campaign);
  let probeState = "No campaign";
  const hasCampaign = Boolean(campaign.run_name);
  if (hasCampaign) {
    if (campaign.probes_enabled === false) {
      probeState = "Off";
    } else if (probeStartMs && (!probeDoneMs || probeStartMs > probeDoneMs)) {
      probeState = "Running";
    } else if (campaign.status === "stale") {
      probeState = "Stale";
    } else {
      probeState = "Armed";
    }
  }

  const certified = proofSummary.certified_lower_bound ?? proof.certified_lower_bound;
  const checkpointCertified = checkpoint.certified_lower_bound;
  const activeDepth = checkpoint.active_depth;
  const branchProgress = checkpoint.survivor_progress_percent;
  const verificationState = activeDepth != null
    ? `Depth ${fmtNumber(activeDepth)}`
    : certified == null ? "No proof yet" : `LB ${fmtNumber(certified)}`;
  const verificationDetail = activeDepth != null
    ? `${fmtPercent(branchProgress)} branches, proved through ${fmtNumber(checkpoint.completed_no_solution_through)}`
    : certified == null
      ? "Waiting for verifier proof rows"
      : `proved no solution through ${fmtNumber(proof.proved_no_solution_through)}`;

  document.querySelector("#jobStories").innerHTML = [
    progressPanel({
      title: "Candidate Search",
      value: candidateState,
      detail: bestH == null
        ? "Finding candidates to hand to probes"
        : `best h ${fmtNumber(bestH)}, ${fmtRate(searchRate)}`,
      rows: [
        ["Recent rate", fmtRate(searchRate)],
        ["Evaluated", totalProgress?.evaluated ?? candidateProgress?.evaluated],
        ["Unique", totalProgress?.unique_states ?? candidateProgress?.unique_states],
        ["Best bridge h", totalProgress?.best_bridge_h ?? candidateProgress?.best_bridge_h],
      ],
      tone: candidateState === "Active" ? "accent" : "",
    }),
    progressPanel({
      title: "Probing",
      value: probeState,
      detail: campaign.run_name
        ? `top ${fmtNumber(campaign.probe_top)} candidates, depth ${campaign.probe_depth || "n/a"}`
        : "No campaign probe policy found",
      rows: [
        ["Cadence", hasCampaign && hasValue(campaign.probe_every_chunks) ? `every ${fmtNumber(campaign.probe_every_chunks)} chunks` : undefined],
        ["Probe depth", hasCampaign ? campaign.probe_depth : undefined],
        ["Probe runs", hasCampaign ? probeRuns : undefined],
        ["Completed probes", hasCampaign ? probeDone : undefined],
        ["Probe runtime", hasValue(campaign.latest_probe_seconds) ? fmtDuration(campaign.latest_probe_seconds) : undefined],
        ["Gate filters", hasCampaign ? gates : undefined],
        ["Skip existing proofs", hasCampaign ? fmtBool(campaign.probe_skip_existing_proofs) : undefined],
      ],
      tone: probeState === "Running" ? "accent" : "",
    }),
    progressPanel({
      title: "Verification",
      value: verificationState,
      detail: verificationDetail,
      rows: [
        ["Certified LB", checkpointCertified ?? certified],
        ["Proved through", proof.proved_no_solution_through],
        ["Active depth", activeDepth],
        ["Branch progress", branchProgress == null ? undefined : fmtPercent(branchProgress)],
        ["Branches done", checkpoint.completed_survivors],
        ["Branches left", checkpoint.remaining_survivors],
        ["Branch total", checkpoint.active_survivor_count],
        ["Benchmark limit", positiveValue(checkpoint.max_active_survivors) ? checkpoint.max_active_survivors : undefined],
        ["Benchmark partial", checkpoint.benchmark_partial === true ? "yes" : undefined],
        ["Branch rate", fmtPlainRate(metrics.branches_per_sec, "branches/s")],
        ["Node rate", fmtPlainRate(metrics.nodes_per_sec, "nodes/s")],
        ["GPU node rate", fmtPlainRate(metrics.gpu_nodes_per_sec, "nodes/s")],
        ["GPU node share", fmtPercent(metrics.delta_gpu_node_percent ?? metrics.gpu_node_percent)],
        ["Avg nodes/branch", metrics.avg_nodes_per_completed_survivor],
        ["Metric window", hasValue(metrics.delta_ms) ? fmtDuration(metrics.delta_ms / 1000) : undefined],
        ["Active depth nodes", checkpoint.active_depth_nodes],
        ["Nodes", proof.nodes],
        ["Proof time", hasValue(proof.time_ms) ? fmtDuration(proof.time_ms / 1000) : undefined],
        ["Case", checkpoint.name ?? proof.case],
      ],
      tone: activeDepth != null || certified != null ? "accent" : "",
    }),
  ].join("");
};

const renderOverview = (overview, candidateProgress = null, totalProgress = null) => {
  const state = document.querySelector("#runState");
  const hasOverviewError = Boolean(appState.overviewError);
  state.textContent = hasOverviewError && !overview.generated_at
    ? "Error"
    : overview.active ? "Active" : "Idle";
  state.className = `run-state ${overview.active ? "active" : "idle"}`;
  setText("#runReason", hasOverviewError
    ? `Last refresh failed: ${appState.overviewError}`
    : overview.active_reason || "");
  setText("#topbarUpdate", `Latest ${fmtTime(overview.latest_update)} - refreshed ${fmtTime(overview.generated_at)}`);

  const campaign = overview.campaign || {};
  const campaignName = campaign.run_name || "";
  const finishedOrDone = Number(campaign.chunks_finished_estimate ?? (Number(campaign.chunks_done || 0) + Number(campaign.chunks_skipped || 0)));
  const campaignTotal = campaign.chunks;
  setText("#campaignStatus", campaignName ? String(campaign.status || "active") : "n/a");
  setText(
    "#campaignDetail",
    campaignName
      ? `chunks ${fmtNumber(finishedOrDone)} / ${fmtNumber(campaignTotal)} (${fmtPercent(campaign.chunk_completion_percent)}) - probes ${fmtBool(campaign.probes_enabled)} - alerts ${campaign.ntfy_proof_thresholds || "off"}`
      : "No campaign log found"
  );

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
  const activeProofCheckpoint = overview.proof_summary?.active_checkpoint || overview.latest_verifier_checkpoint || null;
  setText(
    "#proofBest",
    activeProofCheckpoint?.active_depth == null
      ? proof?.certified_lower_bound == null ? "n/a" : `LB ${fmtNumber(proof.certified_lower_bound)}`
      : `D${fmtNumber(activeProofCheckpoint.active_depth)} ${fmtPercent(activeProofCheckpoint.survivor_progress_percent)}`
  );
  setText(
    "#proofBestDetail",
    appState.proofSummaryError && !proof
      ? `Proof summary failed: ${appState.proofSummaryError}`
      : activeProofCheckpoint?.active_depth != null
      ? `proved through ${fmtNumber(activeProofCheckpoint.completed_no_solution_through)}, ${fmtNumber(activeProofCheckpoint.remaining_survivors)} branches left`
      : proof?.proved_no_solution_through == null
      ? "No proof milestone found"
      : `proved no solution through ${fmtNumber(proof.proved_no_solution_through)}`
  );

  const manifest = overview.manifest || {};
  const warningCount = Number(manifest.warnings || 0) + Number(manifest.failed || 0);
  setText("#warningCount", warningCount);
  setText("#warningSource", manifest.path ? `${manifest.failed || 0} failed, ${manifest.warnings || 0} warnings` : "No manifest");
  renderProgressStory(overview, candidateProgress, totalProgress);

  const counts = overview.counts || {};
  setText("#jobCount", counts.processes || 0);
  setText("#artifactCount", (counts.checkpoints || 0) + (counts.pdbs || 0));
  setText("#reportCount", counts.candidate_reports || 0);
  setText("#proofCount", counts.proof_reports || 0);
  setText("#chunkCount", counts.chunks || 0);
  applyLabelTooltips();
};

const renderCurrentProgress = (overview, candidateProgress = null, totalProgress = null) => {
  if (candidateProgress || totalProgress) {
    setText("#progressSource", totalProgress ? "candidate search total" : "candidate search");
    const recentRate = totalProgress?.evaluations_per_second_recent ?? candidateProgress?.evaluations_per_second_recent;
    const overallRate = totalProgress?.evaluations_per_second_overall ?? candidateProgress?.evaluations_per_second_overall;
    const bestH = totalProgress?.best_h ?? candidateProgress?.best_h;
    const bestEdge = totalProgress?.best_edge_h ?? candidateProgress?.best_edge_h;
    const bestBridge = totalProgress?.best_bridge_h ?? candidateProgress?.best_bridge_h;
    const bestCenter = totalProgress?.best_center_h ?? candidateProgress?.best_center_h;
    const bestCenterPair = totalProgress?.best_center_pair_h ?? candidateProgress?.best_center_pair_h;
    const conflict = totalProgress?.best_orbit_conflict_score ?? candidateProgress?.best_orbit_conflict_score;
    const bestChild = totalProgress?.best_orbit_best_child_h ?? candidateProgress?.best_orbit_best_child_h;
    const escapeMoves = totalProgress?.best_orbit_escape_moves ?? candidateProgress?.best_orbit_escape_moves;
    const conflictMoves = totalProgress?.best_orbit_conflict_moves ?? candidateProgress?.best_orbit_conflict_moves;
    const gpuEvent = candidateProgress?.gpu_event ?? totalProgress?.latest_gpu_event;
    const gpuBatch = candidateProgress?.gpu_batch ?? totalProgress?.latest_gpu_batch;
    const gpuWindowMs = candidateProgress?.gpu_window_ms ?? totalProgress?.latest_gpu_window_ms;
    const macroApplied = candidateProgress?.best_macro_applied;

    document.querySelector("#currentProgress").innerHTML = [
      progressPanel({
        title: "Throughput",
        value: fmtRate(recentRate),
        detail: totalProgress
          ? `${fmtNumber(totalProgress.active_logs)} active logs`
          : hasValue(candidateProgress?.rate_window_ms)
            ? `${fmtNumber(candidateProgress.rate_window_evaluations)} eval in ${fmtNumber(candidateProgress.rate_window_ms)} ms`
            : "",
        rows: [
          ["Overall", fmtRate(overallRate)],
          ["Evaluated", totalProgress?.evaluated ?? candidateProgress?.evaluated],
          ["Unique", totalProgress?.unique_states ?? candidateProgress?.unique_states],
          ["Kept", candidateProgress?.kept],
        ],
        tone: "accent",
      }),
      progressPanel({
        title: "Best Candidate",
        value: bestH == null ? "waiting" : `h ${fmtNumber(bestH)}`,
        detail: hasValue(bestEdge) || hasValue(bestBridge)
          ? `edge ${fmtNumber(bestEdge)}, bridge ${fmtNumber(bestBridge)}`
          : "",
        rows: [
          ["Center", bestCenter],
          ["Center pair", bestCenterPair],
          ["Center0", totalProgress?.best_center0_h ?? candidateProgress?.best_center0_h],
          ["Center1", totalProgress?.best_center1_h ?? candidateProgress?.best_center1_h],
          ["Vertex", totalProgress?.best_vertex_h ?? candidateProgress?.best_vertex_h],
          ["Sample", candidateProgress?.best_sample],
        ],
      }),
      progressPanel({
        title: "Orbit Pressure",
        value: hasValue(conflict) ? conflict : "not scored",
        detail: hasValue(bestChild) ? `best child h ${fmtNumber(bestChild)}` : "",
        rows: [
          ["Escape moves", escapeMoves],
          ["Conflict moves", conflictMoves],
          ["Macro used", macroApplied === undefined ? undefined : fmtBool(macroApplied)],
        ],
      }),
      progressPanel({
        title: "GPU Work",
        value: hasValue(gpuEvent) ? gpuEvent : "quiet",
        detail: hasValue(gpuBatch) ? `batch ${fmtNumber(gpuBatch)}` : "",
        rows: [
          ["Window", hasValue(gpuWindowMs) ? `${fmtNumber(gpuWindowMs)} ms` : undefined],
          ["Selected rate", fmtRate(candidateProgress?.evaluations_per_second_recent)],
          ["Selected elapsed", hasValue(candidateProgress?.elapsed_ms) ? `${fmtNumber(candidateProgress.elapsed_ms)} ms` : undefined],
        ],
      }),
    ].join("");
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
  setText("#progressSource", "");

  document.querySelector("#currentProgress").innerHTML = [
    progressPanel({
      title: "PDB Progress",
      value: meta.completed_depth ?? meta.max_depth_completed,
      detail: hasValue(meta.target_max_depth) ? `target ${fmtNumber(meta.target_max_depth)}` : "",
      rows: [
        ["Visited", meta.visited],
        ["Coverage", fmtPercent(meta.edge_coverage_percent)],
        ["Frontier", meta.frontier_size],
      ],
      tone: "accent",
    }),
    progressPanel({
      title: "Latest Layer",
      value: fmtRate(statesPerSecond, "states/s"),
      detail: hasValue(layer.depth) ? `depth ${fmtNumber(layer.depth)}` : "",
      rows: [
        ["New states", layer.new_states],
        ["Layer time", layer.elapsed_ms === undefined ? undefined : `${fmtNumber(layer.elapsed_ms)} ms`],
        ["Updated", fmtTime(progress.mtime)],
        ["Path", title],
      ],
    }),
  ].join("");
};

const renderProcesses = (data) => {
  const processes = data.processes || [];
  document.querySelector("#processes").innerHTML = processes.length
    ? processes.map((process) => {
        const started = parseStarted(process.started);
        const elapsedAttr = started ? ` data-started-epoch="${started.getTime()}"` : "";
        const command = process.command || process.name || "";
        const proof = process.proof_activity || {};
        const checkpoint = proof.checkpoint || {};
        const metrics = proof.metrics || {};
        return `
          <article class="detail-item job-item">
            <h4>${escapeHtml(commandName(process.command || process.name))}</h4>
            <div class="elapsed"${elapsedAttr}>${escapeHtml(fmtElapsed(started))}</div>
            <div class="detail-rows">
              ${detailRows([
                ["Current proof", proof.proof_name],
                ["Current case", proof.case_name],
                ["Current depth", proof.depth],
                ["Active depth", checkpoint.active_depth],
                ["Branch progress", checkpoint.survivor_progress_percent == null ? undefined : fmtPercent(checkpoint.survivor_progress_percent)],
                ["Branches done", checkpoint.completed_survivors],
                ["Branches left", checkpoint.remaining_survivors],
                ["Branch total", checkpoint.active_survivor_count],
                ["Branch rate", fmtPlainRate(metrics.branches_per_sec, "branches/s")],
                ["Node rate", fmtPlainRate(metrics.nodes_per_sec, "nodes/s")],
                ["GPU node rate", fmtPlainRate(metrics.gpu_nodes_per_sec, "nodes/s")],
                ["GPU node share", fmtPercent(metrics.delta_gpu_node_percent ?? metrics.gpu_node_percent)],
                ["Metric window", hasValue(metrics.delta_ms) ? fmtDuration(metrics.delta_ms / 1000) : undefined],
                ["Proved through", checkpoint.completed_no_solution_through],
                ["Active depth nodes", checkpoint.active_depth_nodes],
                ["Checkpoint", checkpoint.path],
                ["Started at", started ? fmtTime(started) : undefined],
              ])}
            </div>
            ${command ? `<div class="command-block">${statLabel("Command")}<pre>${escapeHtml(command)}</pre></div>` : ""}
          </article>
        `;
      }).join("")
    : empty("No fto_* processes found.");
  updateElapsedTimers();
};

const renderCheckpoints = (data) => {
  const checkpoints = (data.checkpoints || []).slice(0, 50);
  document.querySelector("#checkpoints").innerHTML = dataTable([
    { label: "Table", value: (item) => item.name },
    { label: "Depth", value: (item) => item.metadata?.completed_depth ?? item.metadata?.max_depth_completed },
    { label: "Target", value: (item) => item.metadata?.target_max_depth },
    { label: "Visited", value: (item) => item.metadata?.visited },
    { label: "Coverage", value: (item) => fmtPercent(item.metadata?.edge_coverage_percent) },
    { label: "Frontier", value: (item) => item.metadata?.frontier_size },
    { label: "Updated", value: (item) => fmtTime(item.mtime) },
    { label: "Path", value: (item) => item.checkpoint_dir },
  ], checkpoints, "No checkpoint metadata found.");
};

const renderPdbs = (data) => {
  const pdbs = (data.pdbs || []).slice(0, 80);
  document.querySelector("#pdbs").innerHTML = dataTable([
    { label: "Table", value: (item) => item.name },
    { label: "Kind", value: (item) => item.pdb_kind === "center_bridge" ? "center bridge" : "edge" },
    { label: "Depth", value: (item) => item.metadata?.max_depth_completed },
    { label: "Visited", value: (item) => item.metadata?.visited },
    { label: "Coverage", value: (item) => fmtPercent(item.metadata?.bridge_coverage_percent ?? item.metadata?.edge_coverage_percent) },
    { label: "Validation", value: (item) => item.metadata?.validation_ok === true ? "ok" : item.metadata?.validation_run === false ? "not run" : item.metadata?.validation_ok },
    { label: "Updated", value: (item) => fmtTime(item.mtime) },
    { label: "Path", value: (item) => item.table_path },
  ], pdbs, "No PDB sidecar metadata found.");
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
          ["Best conflict", best.orbit_conflict_score],
          ["Best child h", best.orbit_best_child_h],
          ["Escape moves", best.orbit_escape_moves],
          ["Macro", best.macro_applied ? best.macro_length ?? "yes" : "no"],
          ["Best center h", best.center_h],
          ["Best sample", best.sample],
          ["Best source", run.best_path],
          ["Updated", fmtTime(run.latest_update)],
          ["Errors", run.errors],
        ]);
      }).join("")
    : empty("No candidate runs found.");

  const renderCandidateGroup = (reports, emptyText) => reports.length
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
          ["Proof nodes", report.total_nodes],
          ["Proof time", positiveValue(report.total_time_ms) ? fmtDuration(report.total_time_ms / 1000) : undefined],
          ["Verifier rate", positiveValue(report.nodes_per_second) ? fmtPlainRate(report.nodes_per_second, "nodes/s") : undefined],
          ["GPU prefix time", positiveValue(report.gpu_prefix_score_ms) ? fmtDuration(report.gpu_prefix_score_ms / 1000) : undefined],
          ["GPU IDA nodes", positiveValue(report.gpu_ida_nodes) ? report.gpu_ida_nodes : undefined],
          ["GPU node %", positiveValue(report.gpu_ida_node_percent) ? fmtPercent(report.gpu_ida_node_percent) : undefined],
          ["GPU IDA time", positiveValue(report.gpu_ida_ms) ? fmtDuration(report.gpu_ida_ms / 1000) : undefined],
          ["GPU IDA rate", positiveValue(report.gpu_ida_nodes_per_second) ? fmtPlainRate(report.gpu_ida_nodes_per_second, "nodes/s") : undefined],
          ["GPU IDA batches", positiveValue(report.gpu_ida_batches) ? report.gpu_ida_batches : undefined],
          ["GPU queue wait", positiveValue(report.gpu_ida_queue_wait_ms) ? fmtDuration(report.gpu_ida_queue_wait_ms / 1000) : undefined],
          ["GPU heuristic stack", report.gpu_heuristic_stack],
          ["GPU full projections", report.gpu_full_projection_enabled],
          ["GPU child pruning", report.gpu_child_pruning_enabled],
          ["GPU child pruned", positiveValue(report.gpu_child_pruned) ? report.gpu_child_pruned : undefined],
          ["GPU child prune %", positiveValue(report.gpu_child_prune_percent) ? fmtPercent(report.gpu_child_prune_percent) : undefined],
          ["GPU prefix", summary.gpu_prefix_enabled ?? header.gpu_prefix_enabled],
          ["GPU prefix depth", summary.gpu_prefix_depth ?? header.gpu_prefix_depth],
          ["GPU IDA", summary.gpu_recursive_ida ?? header.gpu_recursive_ida],
          ["GPU IDA depth", summary.gpu_recursive_depth ?? header.gpu_recursive_depth],
          ["Orbit conflict scoring", summary.orbit_conflict_scoring ?? header.orbit_conflict_scoring],
          ["Macro rate", summary.macro_mutation_rate ?? header.macro_mutation_rate],
          ["Macros loaded", summary.macro_count ?? header.macro_count],
          ["Mode", summary.mode ?? header.mode],
          ["Updated", fmtTime(report.mtime)],
          ["Errors", report.errors?.length || 0],
        ]);
      }).join("")
    : empty(emptyText);

  document.querySelector("#candidateReports").innerHTML = renderCandidateGroup(data.candidates || [], "No candidate JSONL reports found.");
};

const proofColumns = [
  { label: "Proof", value: (report) => proofName(report.path) },
  { label: "Rows", value: (report) => report.rows },
  { label: "Passed", value: (report) => report.summary?.passed },
  { label: "Failed", value: (report) => report.summary?.failed },
  { label: "Found", value: (report) => positiveValue(report.found_count) ? report.found_count : "no" },
  { label: "Proved through", value: (report) => report.max_proved_no_solution_through },
  { label: "Certified LB", value: (report) => report.certified_lower_bound },
  { label: "Proof nodes", value: (report) => report.total_nodes },
  { label: "Proof time", value: (report) => positiveValue(report.total_time_ms) ? fmtDuration(report.total_time_ms / 1000) : undefined },
  { label: "Verifier rate", value: (report) => positiveValue(report.nodes_per_second) ? fmtPlainRate(report.nodes_per_second, "nodes/s") : undefined },
  { label: "GPU prefix time", value: (report) => positiveValue(report.gpu_prefix_score_ms) ? fmtDuration(report.gpu_prefix_score_ms / 1000) : undefined },
  { label: "GPU IDA nodes", value: (report) => positiveValue(report.gpu_ida_nodes) ? report.gpu_ida_nodes : undefined },
  { label: "GPU node %", value: (report) => positiveValue(report.gpu_ida_node_percent) ? fmtPercent(report.gpu_ida_node_percent) : undefined },
  { label: "GPU IDA time", value: (report) => positiveValue(report.gpu_ida_ms) ? fmtDuration(report.gpu_ida_ms / 1000) : undefined },
  { label: "GPU IDA rate", value: (report) => positiveValue(report.gpu_ida_nodes_per_second) ? fmtPlainRate(report.gpu_ida_nodes_per_second, "nodes/s") : undefined },
  { label: "GPU IDA batches", value: (report) => positiveValue(report.gpu_ida_batches) ? report.gpu_ida_batches : undefined },
  { label: "GPU queue wait", value: (report) => positiveValue(report.gpu_ida_queue_wait_ms) ? fmtDuration(report.gpu_ida_queue_wait_ms / 1000) : undefined },
  { label: "GPU stack", value: (report) => report.gpu_heuristic_stack },
  { label: "GPU child prune %", value: (report) => positiveValue(report.gpu_child_prune_percent) ? fmtPercent(report.gpu_child_prune_percent) : undefined },
  { label: "Updated", value: (report) => fmtTime(report.mtime) },
];

const renderProofs = (data) => {
  const proofReports = data.proofs || [];
  const total = data.total || 0;
  const offset = data.offset || 0;
  const limit = data.limit || appState.proofLimit;
  appState.proofOffset = offset;
  setText("#proofCount", total);

  const first = total === 0 ? 0 : offset + 1;
  const last = Math.min(total, offset + proofReports.length);
  setText("#proofPageInfo", total === 0 ? "No proofs" : `${fmtNumber(first)}-${fmtNumber(last)} of ${fmtNumber(total)}`);
  proofNewerButton.disabled = offset <= 0;
  proofOlderButton.disabled = offset + limit >= total;

  document.querySelector("#proofReports").innerHTML = dataTable([
    ...proofColumns,
  ], proofReports, "No proof JSONL reports found.");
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

  const proofTime = (proof = {}) => (
    typeof proof.total_time_ms === "number" ? fmtDuration(proof.total_time_ms / 1000) : undefined
  );

  document.querySelector("#chunks").innerHTML = dataTable([
    { label: "Chunk", value: (chunk) => `${chunk.run_name} #${String(chunk.chunk).padStart(4, "0")}` },
    { label: "Status", value: (chunk) => chunk.skip_reason ? `${chunk.status}: ${chunk.skip_reason}` : chunk.status },
    { label: "Wall time", value: (chunk) => fmtDuration(chunk.wall_seconds) },
    { label: "Candidate search", value: (chunk) => fmtDuration(chunk.search_seconds) },
    { label: "Verify/extract/manifest", value: (chunk) => fmtDuration(chunk.verify_seconds) },
    { label: "Eval/s", value: (chunk) => fmtRate(chunk.evaluations_per_second) },
    { label: "Best h", value: (chunk) => chunk.best?.h },
    { label: "Best bridge h", value: (chunk) => chunk.best?.bridge_h },
    { label: "Proof", value: (chunk) => {
      const proof = chunk.proof || {};
      return proof.certified_lower_bound ? `LB ${fmtNumber(proof.certified_lower_bound)}` : proof.max_proved_no_solution_through != null ? `through ${fmtNumber(proof.max_proved_no_solution_through)}` : "";
    } },
    { label: "Proof nodes", value: (chunk) => chunk.proof?.total_nodes },
    { label: "Proof time", value: (chunk) => proofTime(chunk.proof) },
    { label: "Verifier rate", value: (chunk) => positiveValue(chunk.proof?.nodes_per_second) ? fmtPlainRate(chunk.proof.nodes_per_second, "nodes/s") : undefined },
    { label: "GPU node %", value: (chunk) => positiveValue(chunk.proof?.gpu_ida_node_percent) ? fmtPercent(chunk.proof.gpu_ida_node_percent) : undefined },
    { label: "GPU IDA rate", value: (chunk) => positiveValue(chunk.proof?.gpu_ida_nodes_per_second) ? fmtPlainRate(chunk.proof.gpu_ida_nodes_per_second, "nodes/s") : undefined },
    { label: "GPU child prune %", value: (chunk) => positiveValue(chunk.proof?.gpu_child_prune_percent) ? fmtPercent(chunk.proof.gpu_child_prune_percent) : undefined },
    { label: "Updated", value: (chunk) => fmtTime(chunk.latest_update) },
  ], chunks, "No chunk logs found for this selection.");
};

const renderManifest = (overview) => {
  const manifest = overview.manifest;
  if (!manifest) {
    document.querySelector("#manifest").innerHTML = empty("No handoff manifest found.");
    return;
  }
  document.querySelector("#manifest").innerHTML = [
    detailItem("Manifest", [
      ["Artifacts", manifest.artifact_count],
      ["Warnings", manifest.warnings],
      ["Failed", manifest.failed],
      ["Bytes", manifest.total_bytes],
      ["Updated", fmtTime(manifest.mtime)],
      ["Path", manifest.path],
    ]),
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
    appState.proofSummaryError = null;
    renderTopFromState();
  } catch (error) {
    if (generation === refreshGeneration) {
      appState.proofSummaryError = error.message;
      renderTopFromState();
    }
  }
};

const loadArtifacts = async (generation) => {
  setLoadingIfEmpty("#pdbs", "Loading PDB tables...");
  setLoadingIfEmpty("#checkpoints", "Loading checkpoints...");
  get("/api/pdbs?limit=80")
    .then((data) => {
      if (generation === refreshGeneration) renderPdbs(data);
    })
    .catch((error) => {
      if (generation === refreshGeneration) setError("#pdbs", error);
    });
  get("/api/checkpoints?limit=50")
    .then((data) => {
      if (generation === refreshGeneration) renderCheckpoints(data);
    })
    .catch((error) => {
      if (generation === refreshGeneration) setError("#checkpoints", error);
    });
};

const loadReports = async (generation) => {
  setLoadingIfEmpty("#candidateRuns", "Loading candidate runs...");
  setLoadingIfEmpty("#candidateReports", "Loading candidate reports...");
  try {
    const data = await get("/api/reports?limit=20");
    if (generation !== refreshGeneration) return;
    renderReports(data);
    renderTopFromState();
  } catch (error) {
    if (generation !== refreshGeneration) return;
    setError("#candidateRuns", error);
    setError("#candidateReports", error);
  }
};

const loadProofs = async (generation) => {
  setLoadingIfEmpty("#proofReports", `Loading ${fmtNumber(appState.proofLimit)} proofs...`);
  const params = new URLSearchParams({
    limit: String(appState.proofLimit),
    offset: String(appState.proofOffset),
  });
  try {
    const data = await get(`/api/proofs?${params.toString()}`);
    if (generation !== refreshGeneration) return;
    renderProofs(data);
  } catch (error) {
    if (generation === refreshGeneration) setError("#proofReports", error);
  }
};

const loadChunks = async (generation) => {
  setLoadingIfEmpty("#chunks", `Loading ${fmtNumber(appState.chunkLimit)} chunks...`);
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
  setLoadingIfEmpty("#manifest", "Loading manifest...");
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
  if (isOpen("#proofsDetails") && shouldLoadLazy("proofs", force, 30000)) {
    lazyLastLoaded.proofs = Date.now();
    loadProofs(generation);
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
      appState.overviewError = null;
      renderTopFromState();
    })
    .catch((error) => {
      if (generation === refreshGeneration) {
        appState.overviewError = error.message;
        renderTopFromState();
        if (!appState.overview) {
          setText("#runReason", error.message);
          document.querySelector("#runState").textContent = "Error";
        }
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
proofNewerButton.addEventListener("click", () => {
  appState.proofOffset = Math.max(0, appState.proofOffset - appState.proofLimit);
  lazyLastLoaded.proofs = 0;
  loadProofs(refreshGeneration);
});
proofOlderButton.addEventListener("click", () => {
  appState.proofOffset += appState.proofLimit;
  lazyLastLoaded.proofs = 0;
  loadProofs(refreshGeneration);
});
document.querySelectorAll("[data-lazy-section]").forEach((details) => {
  details.addEventListener("toggle", () => {
    if (details.open) loadOpenLazySections(refreshGeneration, true);
  });
});

setLoading("#processes", "Loading active jobs...");
setLoading("#jobStories", "Loading job stories...");
setLoading("#currentProgress", "Loading current progress...");
document.querySelector("#logPreview").textContent = "Loading recent log...";
setLoading("#checkpoints", "Open Artifacts to load checkpoints.");
setLoading("#pdbs", "Open Artifacts to load PDB tables.");
setLoading("#candidateRuns", "Open Reports to load candidate runs.");
setLoading("#candidateReports", "Open Reports to load candidate reports.");
setLoading("#proofReports", "Open Proofs to load proof reports.");
setLoading("#chunks", "Open Chunks to browse chunk history.");
setLoading("#manifest", "Open Manifest to load manifest details.");

refresh().catch((error) => {
  document.querySelector("#logPreview").textContent = error.message;
});
schedule();
