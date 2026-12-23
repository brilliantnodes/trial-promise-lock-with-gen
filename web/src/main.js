// Page of Trial Promise Lock with Gen. Transaction plumbing reused from Brilliant Nodes' Quote Check with Gen page.
import "./style.css";
import { createClient, createAccount, generatePrivateKey, abi } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
// Studio refuses a write without a fee distribution: writes go through genlayer-js 2 with a fee estimate.
import { createClient as createWriter, createAccount as createAccountW } from "genlayer-js-studio";
import { studionet as studionetW } from "genlayer-js-studio/chains";
import * as C from "./config.js";

const params = new URLSearchParams(location.search);
const ADDRESS = /^0x[0-9a-fA-F]{40}$/.test(params.get("contract") || "") ? params.get("contract") : C.ADDRESS_DEFAULT;
const G = 10n ** 18n;
const $ = (id) => document.getElementById(id);
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = String(text); return n; };
const link = (href, text) => { const a = el("a", null, text); a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer nofollow"; return a; };
const RPC = studionet.rpcUrls.default.http[0];
const reader = createClient({ chain: studionet });
const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };
const short = (e) => String((e && (e.shortMessage || e.message)) || e).slice(0, 300);

function plain(v) {
  if (v instanceof Map) return Object.fromEntries([...v.entries()].map(([k, x]) => [k, plain(x)]));
  if (Array.isArray(v)) return v.map(plain);
  if (typeof v === "bigint") return Number(v) > Number.MAX_SAFE_INTEGER ? v.toString() : Number(v);
  if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plain(x)]));
  return v;
}
async function read(functionName, args = [], address = ADDRESS) {
  for (let i = 0; ; i++) {
    try { return plain(await reader.readContract({ address, functionName, args })); }
    catch (e) { if (i >= 4) throw e; await new Promise((r) => setTimeout(r, 4000 * (i + 1))); }
  }
}


// ---------------------------------------------------------------- page text
$("repo-link").href = C.REPO;
$("contract-addr").textContent = ADDRESS;
$("explorer-link").href = `${C.EXPLORER}/address/${ADDRESS}`;
for (const [box, input, list] of [["freeze-examples", "f-trial", C.FREEZE_EXAMPLES], ["clock-examples", "r-trial", C.CLOCK_EXAMPLES]]) {
  for (const [label, trial] of list) {
    const b = el("button", "secondary", label); b.type = "button"; b.addEventListener("click", () => { $(input).value = trial; formError(""); }); $(box).append(b);
  }
}

// ---------------------------------------------------------------- two test accounts: you, and the person who judges
let me = null, judge = null;
function account(name) {
  let key = store.get(name);
  if (!/^0x[0-9a-fA-F]{64}$/.test(key || "")) { key = generatePrivateKey(); store.set(name, key); }
  return { client: createWriter({ chain: studionetW, account: createAccountW(key) }), address: createAccount(key).address };
}
async function fund(address) {
  if (BigInt(await reader.getBalance({ address }).catch(() => 0n)) >= 2n * G) return;
  const body = `{"jsonrpc":"2.0","id":1,"method":"sim_fundAccount","params":["${address}",20000000000000000000]}`;
  const j = await (await fetch(RPC, { method: "POST", headers: { "content-type": "application/json" }, body })).json();
  if (j.error) throw new Error(j.error.message || "faucet error");
}
$("btn-acct").addEventListener("click", async () => {
  $("acct-error").hidden = true; $("btn-acct").disabled = true;
  try {
    const a = account("tpl.temp.me"), b = account("tpl.temp.judge");
    await fund(a.address); await fund(b.address);
    me = a; judge = b;
    $("addr").textContent = `You: ${a.address} · Person who judges: ${b.address}`;
    $("btn-acct").textContent = "Test accounts ready";
  } catch (e) { $("acct-error").textContent = `Could not get test GEN: ${short(e)}`; $("acct-error").hidden = false; $("btn-acct").disabled = false; }
});

// ---------------------------------------------------------------- transaction life
const formError = (m) => { $("form-error").textContent = m; $("form-error").hidden = !m; };
const STEPS = [
  ["SENT", "Sent", "Signed in this browser and sent."], ["PENDING", "Queued", "Waiting for a leader."],
  ["PROPOSING", "Leader checks", "One computer reads the register or asks its model."],
  ["COMMITTING", "Validators check", "The others do the same on their own and vote."], ["REVEALING", "Votes counted", "Votes are opened and counted."],
  ["ACCEPTED", "Recorded", "A majority agreed; it is on the record."],
];
const ORDER = STEPS.map((s) => s[0]);
const BAD = { UNDETERMINED: "The validators did not agree, so nothing was recorded. You can send it again.", CANCELED: "The transaction was cancelled. Nothing changed.", LEADER_TIMEOUT: "The leader did not answer in time. Nothing was recorded.", VALIDATORS_TIMEOUT: "The validators did not answer in time. Nothing was recorded." };
const statusOf = (tx) => String(tx?.statusName ?? tx?.status_name ?? "").toUpperCase();
function drawSteps(cur, failed) {
  const ol = $("steps"); ol.replaceChildren(); const at = ORDER.indexOf(cur);
  STEPS.forEach(([key, title, help], i) => { const li = el("li"); li.className = failed && i >= Math.max(at, 0) ? (i === Math.max(at, 0) ? "failed" : "todo") : i < at || (i === at && key === "ACCEPTED") ? "done" : i === at ? "now" : "todo"; li.append(el("strong", null, title), el("span", null, help)); ol.append(li); });
}
function leaderAnswer(tx) {
  try {
    const lr = tx?.consensus_data?.leader_receipt; const r = (Array.isArray(lr) ? lr[0] : lr)?.result; if (!r) return null; const p = r.payload;
    if (r.status === "rollback") return { reverted: String(typeof p === "string" ? p : (p && p.readable) || "the call was refused") };
    if (p && Array.isArray(p.raw)) return { value: plain(abi.calldata.decode(new Uint8Array(p.raw))) };
    if (p && typeof p.readable === "string") return { value: p.readable.replace(/^"|"$/g, "") };
    return null;
  } catch { return null; }
}
function votesOf(tx) { const v = tx?.consensus_data?.votes || {}; const vals = Object.values(v); const voted = vals.filter((x) => x !== "idle"); return { agree: voted.filter((x) => x === "agree").length, total: voted.length }; }

let busy = false;
const lock = (on) => { busy = on; for (const b of document.querySelectorAll("button.primary, button.act")) b.disabled = on; };
async function send(who, what, functionName, args, show) {
  if (busy) return;
  formError("");
  if (!me) { formError('Press "Make my test accounts" first (step 1).'); $("form-error").scrollIntoView({ behavior: "smooth", block: "center" }); return; }
  lock(true);
  $("life").hidden = false; $("result").replaceChildren(); $("life-what").textContent = what;
  $("life-hash").replaceChildren(); $("life-votes").textContent = ""; $("life-note").textContent = "Signing in this browser…"; drawSteps("", false);
  $("life").scrollIntoView({ behavior: "smooth", block: "nearest" });
  let hash, fees;
  try { const e = await who().client.estimateTransactionFees(); fees = { distribution: e.distribution, feeValue: e.feeValue }; }
  catch (e) { drawSteps("SENT", true); $("life-note").textContent = `Nothing was sent. ${short(e)}`; return lock(false); }
  try { hash = await who().client.writeContract({ address: ADDRESS, functionName, args, value: 0n, fees }); }
  catch (e) { drawSteps("SENT", true); $("life-note").textContent = `The network did not confirm the send (${short(e)}). It may still have gone out: look at Records in a minute before sending again.`; return lock(false); }
  $("life-hash").append(el("span", null, "Transaction "), el("code", null, hash), el("span", null, " · "), link(`${C.EXPLORER}/tx/${hash}`, "see it on the explorer"));
  drawSteps("SENT", false);
  let last = "SENT", fin = null; const start = Date.now();
  while (Date.now() - start < 8 * 60 * 1000) {
    $("life-note").textContent = `Sent ${Math.round((Date.now() - start) / 1000)} seconds ago. This usually takes less than a minute.`;
    await new Promise((r) => setTimeout(r, 4000));
    let tx; try { tx = await reader.getTransaction({ hash }); } catch { continue; }
    const st = statusOf(tx); if (st && st !== last && ORDER.includes(st)) { last = st; drawSteps(st, false); }
    const noMaj = ["NO_MAJORITY", "MAJORITY_DISAGREE", "MAJORITY_TIMEOUT", "DETERMINISTIC_VIOLATION"].includes(String(tx?.resultName ?? tx?.result_name ?? "").toUpperCase());
    if ((st === "ACCEPTED" || st === "FINALIZED") && noMaj) { fin = { ok: false, st: "UNDETERMINED" }; break; }
    if (st === "ACCEPTED" || st === "FINALIZED") { fin = { ok: true, tx }; break; }
    if (BAD[st]) { fin = { ok: false, st }; break; }
  }
  lock(false);
  if (!fin) { $("life-note").textContent = "Not finished after eight minutes. It may still finish: look at Records later."; return; }
  if (!fin.ok) { drawSteps(last, true); $("life-note").textContent = BAD[fin.st]; return; }
  const a = leaderAnswer(fin.tx), v = votesOf(fin.tx);
  if (v.total) $("life-votes").textContent = `Votes: ${v.agree} of the ${v.total} computers that voted agreed.`;
  if (a && a.reverted) { drawSteps("REVEALING", true); $("life-note").textContent = `The contract refused it. ${a.reverted}`; return; }
  $("life-note").textContent = "Recorded.";
  // The read node can lag the accepted state by a few seconds.
  for (let i = 0; i < 6; i++) { try { $("result").replaceChildren(await show(a && a.value)); break; } catch { await new Promise((r) => setTimeout(r, 2000)); } }
  if (!lookedUp) latest();
}
let lookedUp = false;  // a visitor who looked up a trial keeps that list
const NCT = /^NCT[0-9]{8}$/;
const trialIn = (id) => { const t = $(id).value.trim().toUpperCase(); if (NCT.test(t)) return t; formError("A trial number is NCT and 8 digits, for example NCT07762443."); return null; };
const asYou = () => me, asJudge = () => judge;
$("btn-freeze").addEventListener("click", () => { formError(""); const t = trialIn("f-trial"); if (t) send(asYou, `Keeping a copy of ${t}`, "freeze", [t, judge ? judge.address : ""], async (v) => { $("c-copy").value = v.copy; return copyCard(await read("get_copy", [v.copy])); }); });
$("btn-clock").addEventListener("click", () => { formError(""); const t = trialIn("r-trial"); if (t) send(asYou, `Checking the results clock of ${t}`, "results_clock", [t], async (v) => clockCard(await read("get_clock", [v.clock]))); });
const compareWith = (n) => send(asYou, `Comparing with copy ${n}`, "compare", [n], async (v) => fullComparison(v.comparison));
$("btn-compare").addEventListener("click", () => { formError(""); const s = $("c-copy").value.trim(); if (!/^[1-9][0-9]{0,8}$/.test(s)) return formError("Type the number of a stored copy, for example 1."); compareWith(Number(s)); });

// ---------------------------------------------------------------- showing records (all text is set as plain text, never as HTML)
const TYPE = { ESTIMATED: "planned", ACTUAL: "actual", "": "not marked" };
const STATUS = (s) => s.toLowerCase().replaceAll("_", " ");
const when = (at) => `${at.slice(0, 10)}, ${at.slice(11, 16)} UTC`;
const dated = (d, t) => (d ? `${d} (${TYPE[t]})` : "not given");
const people = (n, t) => (n < 0 ? "not given" : `${n} (${TYPE[t]})`);
const WORD = { SAME: ["yes", "SAME"], CHANGED: ["no", "CHANGED"], SPACES_ONLY: ["unclear", "ONLY SPACES OR LINE BREAKS DIFFER"], LATER: ["no", "LATER"], EARLIER: ["no", "EARLIER"], MORE: ["no", "MORE"], FEWER: ["no", "FEWER"], ADDED: ["no", "ADDED"], REMOVED: ["no", "REMOVED"], SAME_MONTH_OTHER_FORM: ["unclear", "SAME MONTH, WRITTEN DIFFERENTLY"] };
const CLOCK = {
  SENT_WITHIN_12_MONTHS: ["yes", "Sent within 12 months"], SENT_LATER: ["no", "Sent later than 12 months"],
  SENT_NOT_PUBLIC: ["unclear", "Sent, not public"], NO_RESULTS_SHOWN: ["no", "12 months over, no results shown"],
  "12_MONTHS_NOT_OVER": ["grey", "12 months not over"], DATE_TOO_ROUGH: ["unclear", "The register's date is too rough to say"],
  FINISH_DATE_NOT_SETTLED: ["grey", "Finish date missing, not marked as actual, or in the future"], DATES_DO_NOT_FIT: ["unclear", "The register's dates do not fit together"], TRIAL_WITHDRAWN: ["grey", "The trial was withdrawn"],
};
// The value's own answer, and a second mark when only "planned" or "actual" changed or changed as well.
const both = (value, type) => { const s = el("span"); s.append(pill(WORD[value])); if (type === "CHANGED") s.append(" ", pill(["no", "PLANNED OR ACTUAL: CHANGED"])); return s; };
const pill = ([cls, word]) => el("span", `pill ${cls}`, word);
function base(name, r, title) {
  const c = el("div", "check"), h = el("div", "check-head");
  h.append(el("strong", null, name), el("span", "small", when(r.at))); c.append(h);
  const p = el("p"); p.append(link(C.REGISTER + r.trial, r.trial), ` · ${title}`); c.append(p);
  return c;
}
// A rehearsal copy holds texts we made up, so the sentence about the register's own texts must not cover them.
const SIGNS = " In the details, a backslash can stand before a sign such as < or [.";
const AS_SENT = "Shown exactly as the register's data service sent it." + SIGNS;
function measurements(list) {
  const ul = el("ul", "plan");
  for (const m of list) { const li = el("li"); li.append(el("b", null, m.name)); if (m.time) li.append(el("span", "small", ` · when: ${m.time}`)); if (m.details) li.append(el("div", "small", m.details)); ul.append(li); }
  if (!list.length) ul.append(el("li", "small", "none"));
  return ul;
}
function facts(rows) { const dl = el("dl", "facts"); for (const [k, v] of rows) { dl.append(el("dt", null, k)); const dd = el("dd"); dd.append(v); dl.append(dd); } return dl; }
// Results that were sent to the register but are not public, for any kind of record.
const EVENT = { RELEASE: "sent", UNRELEASE: "taken back", RESET: "returned by the register" };
function sentNote(r) {
  const out = [];
  if (r.sent_not_public.length) out.push(el("p", "small", `Results sent but not public: ${r.sent_not_public.map((e) => { const [k, ...d] = e.split(" "); return `${EVENT[k]} ${d.join(" ")}`; }).join(", ")}.`));
  if (r.delay_request) out.push(el("p", "small", `The register shows a request or certificate to report later, dated ${r.delay_request}.`));
  return out;
}
const invented = (r) => (r.rehearsal ? [el("p", "small", "Rehearsal: we edited this copy ourselves. It is not what the register showed.")] : []);
function copyCard(r) {
  const c = base(`Copy ${r.copy}`, r, r.title);
  c.append(...invented(r));
  c.append(facts([["Main finish date", dated(r.finish_date, r.finish_type)], ["Participants", people(r.participants, r.participants_type)], ["Status", STATUS(r.status)],
    ["Plan still open?", r.open_plan ? "Yes, when this copy was made" : "No: the main finish date was not marked as planned, or the trial had ended"], ["Register entry last updated", r.register_updated], ["Person who judges", r.person]]));
  c.append(...sentNote(r));
  c.append(el("p", "small", "Main measurements:"), measurements(r.measurements), ...(r.rehearsal ? [] : [el("p", "small", AS_SENT)]));
  const b = el("button", "act", "Compare with the register now"); b.type = "button"; b.addEventListener("click", () => compareWith(r.copy)); c.append(b);
  return c;
}
function clockCard(r) {
  const c = base(`Results clock ${r.clock}`, r, r.title); c.append(pill(CLOCK[r.clock_answer] || ["grey", r.clock_answer]));
  c.append(facts([["Main finish date", dated(r.finish_date, r.finish_type)], ["Results first sent", r.results_first_sent || (r.sent_not_public.length ? "see below" : "not shown")], ["Results public", r.results_public ? `yes, since ${r.results_first_public}` : "no"]]));
  c.append(...sentNote(r));
  c.append(el("p", "small", "This is not a legal finding. Some trials need not report, and some may report later."));
  return c;
}
function comparisonCard(r, live = true) {
  const old = r.copy_record, n = r.now, c = base(`Comparison ${r.comparison}`, r, n.title);
  c.append(el("p", "small", `Compared with copy ${r.copy}, made ${when(old.at)}.`), ...invented(old));
  const t = el("table"), row = (cells, tag = "td") => { const tr = el("tr"); for (const x of cells) { const d = el(tag); d.append(x); tr.append(d); } t.append(tr); };
  row(["", "Copy", "Now", ""], "th");
  row(["Main measurements", `${old.measurements.length} listed`, `${n.measurements.length} listed`, pill(WORD[r.measurements])]);
  row(["Main finish date", dated(old.finish_date, old.finish_type), dated(n.finish_date, n.finish_type), both(r.finish_date, r.finish_type)]);
  row(["Participants", people(old.participants, old.participants_type), people(n.participants, n.participants_type), both(r.participants, r.participants_type)]);
  row(["Status", STATUS(old.status), STATUS(n.status), pill(WORD[r.status])]);
  row(["Title", old.title, n.title, pill(WORD[r.title])]);
  const box = el("div", "scroll"); box.append(t); c.append(box);
  if (r.measurements !== "SAME") c.append(el("p", "small", "Only in the copy, compared character for character:"), measurements(r.measurements_only_in_copy), el("p", "small", "Only in the new reading:"), measurements(r.measurements_only_now), el("p", "small", old.rehearsal ? "The new reading is shown exactly as the register's data service sent it. The copy holds texts we made up." + SIGNS : AS_SENT));
  if (r.measurements === "CHANGED") {
    c.append(el("p", null, r.suggestion === "NOT_ASKED" ? "The model has not been asked yet." : `The model's suggestion: ${r.suggestion}. This is only a suggestion.`));
    c.append(el("p", "small", `Person who judges: ${r.person}`));
    if (!r.judgements.length) c.append(el("p", "review", "The named person has not judged this yet."));
    r.judgements.forEach((j, i) => c.append(el("p", "review", `${i === r.judgements.length - 1 ? "The named person judged" : "Earlier judgement"} (${when(j.at)}): ${STATUS(j.judgement)}. Reason: ${j.note}`)));
    if (live) {
      const again = async () => fullComparison(r.comparison);
      if (r.suggestion === "NOT_ASKED") { const b = el("button", "act", "Ask the model"); b.type = "button"; b.addEventListener("click", () => send(asYou, "Asking the model", "ask_model", [r.comparison], again)); c.append(b); }
      if (judge && judge.address.toLowerCase() === r.person) {
        const note = el("input"); note.maxLength = 300; note.placeholder = "Your reason"; note.setAttribute("aria-label", "Your reason"); c.append(note);
        for (const [k, w] of [["WORDING_ONLY", "Only the wording"], ["REAL_CHANGE", "A real change"], ["CANNOT_TELL", "Cannot tell"]]) {
          const b = el("button", "act", w); b.type = "button";
          b.addEventListener("click", () => { if (!note.value.trim()) { note.focus(); return; } send(asJudge, "Recording the judgement", "judge", [r.comparison, k, note.value.trim()], again); }); c.append(b);
        }
      }
    }
  }
  c.append(...sentNote(n), el("p", "small", "Results clock at this reading: "), pill(CLOCK[r.clock] || ["grey", r.clock]));
  return c;
}
async function fullComparison(n, address = ADDRESS, live = true) { return comparisonCard(await read("get_comparison", [n], address), live); }

// ---------------------------------------------------------------- records
const show = { copy: (r) => copyCard(r), comparison: (r) => comparisonCard(r), clock: (r) => clockCard(r) };
let asked = 0;
async function list(make) {
  const mine = ++asked;  // only the newest request may fill the list
  $("record-list").replaceChildren(el("p", "small", "Loading…"));
  try { const cards = await make(); if (mine !== asked) return; $("record-list").replaceChildren(...(cards.length ? cards : [el("p", "small", "Nothing stored yet.")])); }
  catch (e) { if (mine === asked) $("record-list").replaceChildren(el("p", "error", `Could not read the contract: ${short(e)}`)); }
}
const latest = () => list(async () => {
  const out = [];
  for (const kind of ["comparison", "copy", "clock"]) out.push(...(await read("recent", [kind, 0, 3])).records.map(show[kind]));
  return out;
});
$("btn-latest").addEventListener("click", () => { lookedUp = false; latest(); });
$("btn-lookup").addEventListener("click", () => {
  const t = $("lookup").value.trim().toUpperCase();
  if (!NCT.test(t)) { asked++; lookedUp = true; $("record-list").replaceChildren(el("p", "error", "A trial number is NCT and 8 digits.")); return; }
  lookedUp = true;
  list(async () => {
    const out = [];
    for (const kind of ["copy", "comparison", "clock"]) {
      const { total, records } = await read("records_of", [t, kind, 0, 10]);
      if (total > 10) out.push(el("p", "small", `Showing the newest 10 of ${total} for ${kind}.`));
      out.push(...records.map(show[kind]));
    }
    return out;
  });
});
fullComparison(C.REHEARSAL_COMPARISON, C.REHEARSAL, false).then((c) => $("rehearsal").replaceChildren(c)).catch((e) => $("rehearsal").replaceChildren(el("p", "error", `Could not read the rehearsal: ${short(e)}`)));
latest();
