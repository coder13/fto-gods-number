const refreshMs = 1500;

const state = {
  timer: null,
  lastOverview: null,
};

const $ = (id) => document.getElementById(id);

const setText = (id, value) => {
  const node = $(id);
  if (node) node.textContent = value ?? "";
};

const fmtNumber = (value) => new Intl.NumberFormat().format(Number(value || 0));

const fmtRate = (value) => {
  const rate = Number(value || 0);
  if (rate >= 100) return rate.toFixed(0);
  if (rate >= 10) return rate.toFixed(1);
  return rate.toFixed(2);
};

const parseTime = (value) => {
  if (!value) return null;
  const time = new Date(value);
  return Number.isNaN(time.getTime()) ? null : time;
};

const fmtTime = (value) => {
  const time = parseTime(value);
  return time ? time.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : "n/a";
};

const fmtAge = (seconds) => {
  const value = Math.max(0, Number(seconds || 0));
  if (value < 60) return `${Math.round(value)}s ago`;
  if (value < 3600) return `${Math.floor(value / 60)}m ${Math.round(value % 60)}s ago`;
  return `${Math.floor(value / 3600)}h ${Math.floor((value % 3600) / 60)}m ago`;
};

const fmtDuration = (seconds) => {
  if (!Number.isFinite(seconds) || seconds < 0) return "n/a";
  if (seconds < 60) return `${Math.ceil(seconds)}s`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${Math.ceil(seconds % 60)}s`;
  return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`;
};

const totalBatches = (campaign) => Math.max(0, Number(campaign.batch_end) - Number(campaign.batch_start) + 1);

const completionPercent = (campaign, running = 0) => {
  const total = totalBatches(campaign);
  if (!total) return 0;
  return Math.max(0, Math.min(100, ((Number(campaign.completed_batches || 0) + running) / total) * 100));
};

const makeCell = (text) => {
  const td = document.createElement("td");
  td.textContent = text ?? "";
  return td;
};

const makeStatusPill = (status) => {
  const span = document.createElement("span");
  span.className = `status-pill ${status || "idle"}`;
  span.textContent = status || "idle";
  return span;
};

const renderWorkers = (workers) => {
  const body = $("workersBody");
  body.replaceChildren();
  if (!workers.length) {
    const row = document.createElement("tr");
    row.appendChild(makeCell("No workers registered"));
    row.firstChild.colSpan = 6;
    body.appendChild(row);
    return;
  }

  for (const worker of workers) {
    const row = document.createElement("tr");
    row.appendChild(makeCell(`${worker.worker_id}\n${worker.hostname}`));
    const status = document.createElement("td");
    status.appendChild(makeStatusPill(worker.status));
    row.appendChild(status);
    row.appendChild(makeCell(worker.current_batch ?? "none"));
    row.appendChild(makeCell(`${fmtRate(worker.batches_per_sec)} / sec`));
    row.appendChild(makeCell(`${worker.gpu}\n${worker.os}\n${worker.version}`));
    row.appendChild(makeCell(`${fmtAge(worker.seconds_since_seen)}\n${fmtTime(worker.last_seen)}`));
    body.appendChild(row);
  }
};

const renderBatchOwnership = (ownedBatches) => {
  const list = $("batchOwnership");
  list.replaceChildren();
  if (!ownedBatches.length) {
    const empty = document.createElement("div");
    empty.className = "ownership-empty";
    empty.textContent = "No batches are currently owned by workers";
    list.appendChild(empty);
    return;
  }

  for (const ownedBatch of ownedBatches) {
    const item = document.createElement("article");
    item.className = "detail-item";
    const title = document.createElement("h4");
    title.textContent = `Batch ${ownedBatch.batch_id}`;
    const rows = document.createElement("div");
    rows.className = "detail-rows";
    rows.append(
      row("Worker", ownedBatch.worker_id),
      row("Claimed", fmtTime(ownedBatch.claimed_at)),
      row("Elapsed", fmtDuration(Number(ownedBatch.seconds_since_claimed || 0)))
    );
    item.append(title, rows);
    list.appendChild(item);
  }
};

const renderActiveWork = (ownedBatches) => {
  const list = $("activeWork");
  if (!list) return;
  list.replaceChildren();
  if (!ownedBatches.length) {
    const empty = document.createElement("div");
    empty.className = "ownership-empty";
    empty.textContent = "No active batch is currently leased";
    list.appendChild(empty);
    return;
  }

  for (const ownedBatch of ownedBatches) {
    const item = document.createElement("article");
    item.className = "detail-item";
    const title = document.createElement("h4");
    const elapsed = fmtDuration(Number(ownedBatch.seconds_since_claimed || 0));
    title.textContent = `Batch ${ownedBatch.batch_id} is running for ${elapsed}`;
    const args = (ownedBatch.verifier_args || []).join(" ");
    const rows = document.createElement("div");
    rows.className = "detail-rows";
    rows.append(
      row("Worker", ownedBatch.worker_id),
      row("Objective", ownedBatch.target_depth ? `Depth ${ownedBatch.target_depth}` : "verifier batch"),
      row("Case file", ownedBatch.case_file || "n/a"),
      row("Case shard", `${ownedBatch.case_batch_index ?? "n/a"} of ${ownedBatch.case_batch_count ?? "n/a"}`),
      row("Verifier args", args || "default")
    );
    item.append(title, rows);
    list.appendChild(item);
  }
};

const row = (label, value) => {
  const div = document.createElement("div");
  const span = document.createElement("span");
  const strong = document.createElement("strong");
  span.textContent = label;
  strong.textContent = value ?? "";
  div.append(span, strong);
  return div;
};

const renderOverview = (overview) => {
  state.lastOverview = overview;
  const campaign = overview.campaign;
  const workers = overview.workers;
  const workerList = workers.list || [];
  const batchOwnership = overview.leases;
  const ownedBatches = batchOwnership.list || [];
  const completed = Number(campaign.completed_batches || 0);
  const inProgress = Number(batchOwnership.in_progress || ownedBatches.length || 0);
  const remaining = Number(campaign.remaining_batches || 0);
  const total = totalBatches(campaign);
  const percent = completionPercent(campaign, inProgress);
  const active = Number(workers.active || 0);
  const registered = Number(workers.registered || 0);
  const rate = Number(workers.total_batches_per_sec || 0);
  const stale = workerList.filter((worker) => worker.status === "stale").length;
  const working = workerList.filter((worker) => worker.status === "working").length;
  const idle = workerList.filter((worker) => worker.status === "idle").length;
  const halted = Boolean(campaign.halted);
  const objective = campaign.objective || (campaign.target_depth ? `Finding a solution at depth ${campaign.target_depth}` : "Coordinating verifier batches");
  const stateLabel = halted ? "Stopped" : active > 0 ? "Active" : registered > 0 ? "Idle" : "Waiting";
  const queued = Math.max(0, total - completed - inProgress);
  const activeBatchText = inProgress ? `${fmtNumber(inProgress)} running` : "none running";
  const etaSeconds = rate > 0 ? queued / rate : Number.NaN;
  const throughputText = rate > 0 ? `${fmtRate(rate)} / sec` : inProgress ? "Working" : "0.00 / sec";
  const throughputDetail = rate > 0
    ? `${fmtDuration(etaSeconds)} ETA`
    : inProgress
      ? "Waiting for first completed batch"
      : "No active work";

  setText("runState", stateLabel);
  $("runState").className = `run-state ${active > 0 && !halted ? "active" : "idle"}`;
  setText("runReason", halted ? (campaign.next_action || campaign.halt_reason || "halted") : active > 0 ? `${working} working, ${idle} idle` : `${stale} stale workers`);
  setText("activeWorkers", `${fmtNumber(active)} / ${fmtNumber(registered)}`);
  setText("workerDetail", `${stale} stale`);
  setText("batchProgress", `${fmtNumber(completed + inProgress)} / ${fmtNumber(total)}`);
  setText("batchDetail", `${fmtNumber(completed)} complete, ${activeBatchText}, ${fmtNumber(queued)} queued`);
  setText("throughput", throughputText);
  setText("throughputDetail", throughputDetail);
  setText("ownershipCount", fmtNumber(batchOwnership.in_progress));
  setText("ownershipDetail", ownedBatches.length ? "claimed by workers" : "none claimed");
  setText("updatedAt", fmtTime(overview.generated_at));
  setText("updatedDetail", overview.generated_at || "");

  setText("objectiveStory", objective);
  setText("objectiveDetail", [
    campaign.target_depth ? `target depth ${campaign.target_depth}` : "",
    campaign.batch_bundle_size ? `${fmtNumber(campaign.batch_bundle_size)} batches per claim` : "",
    campaign.stop_on_solution ? `stop on solution, next depth-${campaign.next_scramble_depth || 18} scramble` : "",
  ].filter(Boolean).join(" | "));
  setText("queueStory", halted ? "stopped" : `${fmtNumber(queued)} queued`);
  setText("queueDetail", `${fmtNumber(completed)} complete, ${activeBatchText}`);
  setText("fleetStory", `${fmtNumber(active)} online`);
  setText("fleetDetail", `${fmtNumber(registered)} registered workers`);
  setText("etaStory", rate > 0 ? fmtDuration(etaSeconds) : inProgress ? "working" : "n/a");
  setText("etaDetail", rate > 0 ? `${fmtRate(rate)} batches/sec` : throughputDetail);

  setText("overviewSource", `Generated ${fmtTime(overview.generated_at)}`);
  setText("completionPercent", inProgress ? `${percent.toFixed(1)}% active` : `${percent.toFixed(1)}%`);
  $("completionBar").style.width = `${percent}%`;
  setText("completedBatches", fmtNumber(completed));
  setText("runningBatches", fmtNumber(inProgress));
  setText("remainingBatches", fmtNumber(queued));
  setText("nextBatch", fmtNumber(campaign.next_batch));
  setText("batchRange", `${fmtNumber(campaign.batch_start)}..${fmtNumber(campaign.batch_end)}`);
  setText("workerHealth", active > 0 ? `${fmtNumber(active)} active` : "No active workers");
  setText("workersActivePanel", fmtNumber(active));
  setText("workersRegisteredPanel", fmtNumber(registered));
  setText("staleWorkers", fmtNumber(stale));
  setText("workingWorkers", fmtNumber(working));
  setText("ownershipPressure", `${fmtNumber(batchOwnership.in_progress)} claimed`);
  setText("ownedBatchesInProgress", fmtNumber(batchOwnership.in_progress));
  setText("idleWorkers", fmtNumber(idle));
  setText("totalRate", throughputText);
  setText("batchWindow", `${fmtNumber(total)} batches`);
  setText("workerCount", `${fmtNumber(workerList.length)} workers`);
  setText("ownershipListCount", `${fmtNumber(ownedBatches.length)} claimed`);
  setText("activeWorkCount", ownedBatches.length ? `${fmtNumber(ownedBatches.length)} running` : "none running");
  const uiOverview = { ...overview, batch_ownership: overview.leases };
  delete uiOverview.leases;
  setText("rawOverview", JSON.stringify(uiOverview, null, 2));
  setText("topbarUpdate", `Updated ${fmtTime(overview.generated_at)}`);

  renderWorkers(workerList);
  renderActiveWork(ownedBatches);
  renderBatchOwnership(ownedBatches);
};

const loadOverview = async () => {
  try {
    const response = await fetch("/api/overview", { cache: "no-store" });
    if (!response.ok) throw new Error(`overview returned ${response.status}`);
    renderOverview(await response.json());
  } catch (error) {
    setText("runState", "Error");
    $("runState").className = "run-state idle";
    setText("runReason", error.message);
    setText("topbarUpdate", "Update failed");
  }
};

const schedule = () => {
  clearInterval(state.timer);
  if ($("autoRefresh").checked) {
    state.timer = setInterval(loadOverview, refreshMs);
  }
};

$("refreshButton").addEventListener("click", loadOverview);
$("autoRefresh").addEventListener("change", schedule);

loadOverview();
schedule();
