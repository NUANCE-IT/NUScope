// NUScope Studio — the Assistant panel. Uses the helpers of app.js.
// Text from the model is only ever added as text nodes: no HTML, links or images from it reach the page.
"use strict";

(() => {
const A = { conversation: null, busy: false, status: null, stopAsked: false };
const chatLog = $("#chat-log");
const EXAMPLES = ["What is the lattice period?", "Count the particles and give the mean diameter", "Is this file still signed?"];

function store(key, value) {
  try { if (value === undefined) return localStorage.getItem(key); localStorage.setItem(key, value); } catch (e) { /* storage blocked */ }
  return null;
}
let pinned = true;   // keep the newest line in view, unless the user scrolled up to read
const follow = () => { if (pinned) chatLog.scrollTop = chatLog.scrollHeight; };
chatLog.addEventListener("scroll", () => { pinned = chatLog.scrollHeight - chatLog.scrollTop - chatLog.clientHeight < 40; });
new ResizeObserver(follow).observe(chatLog);
function say(node) { chatLog.append(node); follow(); return node; }

// ------------------------------------------------------------------ panel and models
function openChat(on) {
  $("#chat").hidden = !on; document.body.classList.toggle("chat", on);
  $("#chat-btn").setAttribute("aria-expanded", on);
  store("nuscope-assistant-open", on ? "1" : "");
  requestAnimationFrame(drawHist);                  // the viewer changed width; the image refits itself
  if (on) { refreshStatus(); $("#chat-text").focus(); }
}
$("#chat-btn").onclick = () => openChat($("#chat").hidden);
$("#chat-close").onclick = () => { openChat(false); $("#chat-btn").focus(); };
$("#chat-new").onclick = () => { if (A.busy) stopReply(); A.conversation = null; welcome(); $("#chat-text").focus(); };

async function refreshStatus() {
  try { A.status = await (await api("/api/assistant")).json(); }
  catch (e) { A.status = { ok: false, state: "failed", message: e.message, models: [], local: true }; }
  drawModels();
  if (!chatLog.children.length || $(".chat-try, .chat-note.setup", chatLog)) welcome();
}
function drawModels() {
  const st = A.status, cloudOn = $("#chat-cloud").checked, sel = $("#chat-model");
  const shown = st.models.filter((m) => cloudOn || !m.cloud);
  const want = sel.value || store("nuscope-assistant-model") || "";
  sel.replaceChildren(...shown.map((m) => el("option", { value: m.name }, m.name + (m.cloud ? " · cloud, sends data off this computer" : ""))));
  if (!shown.some((m) => m.name === st.default)) sel.prepend(el("option", { value: "" }, st.models.length ? "Choose a model" : "No model"));
  sel.value = shown.some((m) => m.name === want) ? want : shown.some((m) => m.name === st.default) ? st.default : "";
  $("#chat-cloud-row").hidden = !st.models.some((m) => m.cloud);
  whereNote();
}
function whereNote() {
  const st = A.status, m = st.models.find((x) => x.name === $("#chat-model").value), n = $("#chat-where");
  const off = m?.cloud ? "Cloud model: your questions, file names, metadata and measurements are sent off this computer."
    : !st.local ? `Ollama runs on another computer (${st.host}): your questions, file names, metadata and measurements are sent there.` : "";
  n.className = off ? "warn" : "";
  n.textContent = off || (m ? "Runs on this computer. It reads numbers and metadata, not the image." : "");
  $("#chat-send").disabled = !m;
}
$("#chat-model").onchange = () => { const m = A.status.models.find((x) => x.name === $("#chat-model").value); if (m && !m.cloud) store("nuscope-assistant-model", m.name); whereNote(); };
$("#chat-cloud").onchange = drawModels;   // off again after a reload, on purpose

function welcome() {
  const st = A.status;
  chatLog.replaceChildren();
  if (st && !st.ok) chatLog.append(setupNote(st));
  if (!st || st.ok || st.models.some((m) => !m.cloud)) {
    chatLog.append(el("div", { class: "chat-try" }, el("p", {}, "Ask a question, and the Assistant runs the Studio's tools to answer it. It asks you before it saves, signs or changes a calibration."),
      ...EXAMPLES.map((t) => el("button", { type: "button", on: () => send(t) }, t))));
  }
}
function setupNote(st) {
  const text = { not_running: "Ollama is not running. The Assistant uses a model on your computer, served by Ollama. Start the Ollama app, or run:",
    no_model: `${st.message} ${st.models.some((m) => !m.cloud) ? "Choose another model above, or install it with:" : "Install it with:"}` }[st.state] || st.message;
  return el("div", { class: "chat-note setup" }, el("span", {}, text), st.command ? el("code", {}, st.command) : null,
    st.state === "not_running" ? el("small", { class: "hint" }, "Ollama is free: ", el("a", { href: "https://ollama.com/download", target: "_blank", rel: "noopener" }, "ollama.com/download")) : null,
    el("button", { class: "btn", type: "button", on: refreshStatus }, "Check again"));
}

// ------------------------------------------------------------------ text of an answer: paragraphs, lists, bold, code
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/).filter(Boolean).map((t) =>
    t.startsWith("**") && t.length > 4 ? el("b", {}, t.slice(2, -2)) : t.startsWith("`") && t.length > 2 ? el("code", {}, t.slice(1, -1)) : t);
}
function formatted(text) {
  const out = []; let list = null;
  for (const line of text.split("\n")) {
    const b = line.match(/^\s*[-*•]\s+(.*)/), n = line.match(/^\s*(\d+)[.)]\s+(.*)/);
    if (b || n) {
      const tag = b ? "ul" : "ol";
      if (!list || list.tagName.toLowerCase() !== tag) { list = el(tag, n ? { start: n[1] } : {}); out.push(list); }
      list.append(el("li", {}, ...inline(b ? b[1] : n[2])));
    } else if (line.trim()) { list = null; out.push(el("p", {}, ...inline(line.replace(/^#+\s*/, "")))); }
  }
  return out;
}
function flagNumbers(box, numbers) {
  for (const num of numbers) {
    const walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); const nodes = [];
    while (walk.nextNode()) nodes.push(walk.currentNode);
    for (const t of nodes) {
      const i = t.data.indexOf(num);
      if (i < 0 || t.parentNode.tagName === "MARK" || /[\d.]/.test(t.data[i - 1] || "")) continue;
      const rest = t.splitText(i); rest.splitText(num.length);
      const m = el("mark", { title: "This number is not in any tool result" }, num); rest.replaceWith(m);
    }
  }
}

// ------------------------------------------------------------------ results appear in the Studio as if clicked
const tab = (name) => $$("#ins-tabs button").find((b) => b.dataset.tab === name).click();
async function display(d) {
  if (!d) return;
  if (d.kind === "open") return showOpened(d.datasets);
  if (d.kind === "package") { toast("RO-Crate ready", ` ${d.result.folder}`, "ok"); return download(d.result.download); }
  if (S.cur !== d.dataset) await show(d.dataset);
  if (d.kind === "history") { renderHistory(await (await api(`/api/ds/${d.dataset}`)).json()); return tab("history"); }
  if (d.kind === "saved") { await showSaved(d.dataset, d.result); return tab("history"); }
  if (d.kind === "run") {
    if (d.frame !== S.frame && S.items.get(d.dataset)?.view.kind === "stack") { $("#frame").value = d.frame; $("#frame").dispatchEvent(new Event("input")); }
    return showRun(d.op, async () => d.result);
  }
}
async function goTo(src) {
  if (!S.items.has(src.dataset)) return toast("That dataset is closed", "", "err");
  if (S.cur !== src.dataset) await show(src.dataset);
  tab(src.tab || (src.table ? "analyze" : "info"));
  if (src.table) $(`#results [data-table="${src.table}"]`)?.scrollIntoView({ block: "start" });
}

// ------------------------------------------------------------------ a reply
function setBusy(on) {
  A.busy = on; A.stopAsked = false;
  $("#chat-send").hidden = on; $("#chat-stop").hidden = !on; $("#chat-stop").disabled = false; $("#chat-stop").textContent = "Stop";
  $("#chat-model").disabled = $("#chat-cloud").disabled = on;
}
async function stopReply() {
  A.stopAsked = true; $("#chat-stop").disabled = true; $("#chat-stop").textContent = "Stopping";
  if (A.conversation) await post("/api/assistant/stop", { conversation: A.conversation }).catch(() => {});
}
$("#chat-stop").onclick = stopReply;

async function send(text) {
  text = text.trim();
  if (!text || A.busy) return;
  if (!A.status) await refreshStatus();             // asked before the list of models arrived
  if (A.busy) return;
  const model = $("#chat-model").value;
  if (!model) return toast("Choose a model first", "", "err");
  $(".chat-try", chatLog)?.remove(); $(".chat-note.setup", chatLog)?.remove();
  $$(".ask:not(.settled)", chatLog).forEach((c) => settle(c, "Not confirmed"));
  say(el("div", { class: "msg user" }, text)); pinned = true; follow();
  $("#chat-text").value = ""; grow();
  await reply("/api/assistant/chat", { text, model, conversation: A.conversation, dataset: S.cur, frame: S.frame, allow_cloud: $("#chat-cloud").checked });
}
function settle(card, word) { card.classList.add("settled"); $(".row", card).replaceChildren(el("small", { class: "hint" }, word)); }

async function reply(path, body) {
  setBusy(true);
  let wait = null, box = null, text = "", ended = false;
  const boxes = [], steps = new Map();
  const waiting = (word) => { wait?.remove(); wait = word ? say(el("div", { class: "step" }, el("span", { class: "spinner" }), el("span", {}, word))) : null; };
  waiting("Waiting for the model");
  const on = async (e) => {
    if (e.type === "start") { A.conversation = e.conversation; if (A.stopAsked) stopReply(); }
    else if (e.type === "thinking") { box = null; waiting("Thinking"); }
    else if (e.type === "text") {
      if (!box) { if (!e.text.trim()) return; waiting(null); text = ""; box = say(el("div", { class: "msg bot" })); boxes.push(box); }
      text += e.text; box.replaceChildren(...formatted(text)); follow();
    } else if (e.type === "tool") {
      waiting(null); box = null;
      steps.set(e.id, say(el("div", { class: "step" }, el("span", { class: "spinner" }), el("span", {}, el("b", {}, e.title), e.detail ? ` · ${e.detail}` : ""), el("small"))));
    } else if (e.type === "tool_done") {
      const s = steps.get(e.id);
      s.classList.toggle("bad", !e.ok);
      s.firstChild.replaceWith(el("span", { class: "mark" }, e.ok ? "✓" : "✗")); s.lastChild.textContent = `${e.seconds} s`;
      if (!e.ok) s.append(el("span", { class: "why" }, e.error));
      follow();
      try { await display(e.show); } catch (err) { toast("Could not show the result", ` ${err.message}`, "err"); }
    } else if (e.type === "confirm") {
      waiting(null); ended = true;
      const card = el("div", { class: "ask", role: "group", "aria-label": e.title }, el("b", {}, e.title), el("ul", {}, ...e.lines.map((l) => el("li", {}, l))));
      const answer = (approve) => { if (A.busy) return; settle(card, approve ? "You agreed" : "You declined");
        reply("/api/assistant/confirm", { conversation: A.conversation, id: e.id, approve, allow_cloud: $("#chat-cloud").checked }); };
      card.append(el("div", { class: "row" }, el("button", { class: "btn primary", type: "button", on: () => answer(true) }, e.button),
        el("button", { class: "btn", type: "button", on: () => answer(false) }, "Cancel")));
      say(card);
    } else if (e.type === "done") {
      waiting(null); ended = true;
      boxes.forEach((b) => flagNumbers(b, e.unverified));
      if (e.unverified.length && boxes.length) say(el("div", { class: "chat-flag" }, `Not found in any tool result, so check before you use it: ${e.unverified.join(", ")}`));
      if (e.sources.length && boxes.length) say(el("div", { class: "chat-sources" }, ...e.sources.map((s) => el("button", { type: "button", title: `Show ${s.label}`, on: () => goTo(s) }, s.label))));
      if (e.stopped) say(el("small", { class: "hint" }, "Stopped."));
    } else if (e.type === "error") {
      waiting(null); ended = true;
      say(el("div", { class: "chat-note err" }, el("span", {}, e.message), e.command ? el("code", {}, e.command) : null));
      if (e.code === "not_running" || e.code === "no_model") refreshStatus();
    }
  };
  try {
    const r = await api(path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
    const reader = r.body.getReader(), dec = new TextDecoder(); let buf = "";
    for (;;) {
      const { done, value } = await reader.read();
      buf += done ? dec.decode() : dec.decode(value, { stream: true });
      const lines = buf.split("\n"); buf = lines.pop();
      for (const l of lines) if (l) await on(JSON.parse(l));
      if (done) break;
    }
    if (!ended) throw new Error("The connection to the Studio ended early.");
  } catch (e) {
    if (/conversation has ended/.test(e.message)) A.conversation = null;
    say(el("div", { class: "chat-note err" }, e.message));
  }
  waiting(null); setBusy(false); whereNote(); follow();
}

// ------------------------------------------------------------------ the message box
const box = $("#chat-text");
const grow = () => { box.style.height = "auto"; box.style.height = `${Math.min(160, box.scrollHeight + 2)}px`; };
box.addEventListener("input", grow);
box.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(box.value); } });
$("#chat-form").addEventListener("submit", (e) => { e.preventDefault(); send(box.value); });
if (store("nuscope-assistant-open")) openChat(true);
})();
