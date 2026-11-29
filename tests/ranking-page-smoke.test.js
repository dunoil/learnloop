// Smoke test for app/ranking.js using a minimal DOM stub.
// Runs the real page script (real ranking-core, real demo JSON) and checks
// the rendered summary, tables, method notes, rank toggle, and dialog.
// Run with: node --test tests/ranking-page-smoke.test.js
const assert = require("node:assert/strict");
const test = require("node:test");
const fs = require("node:fs");
const path = require("node:path");

const APP = path.join(__dirname, "..", "app");

function makeElement(id) {
  const listeners = {};
  const el = {
    id,
    innerHTML: "",
    textContent: "",
    open: false,
    value: "priority",
    attributes: {},
    addEventListener(type, fn) { (listeners[type] = listeners[type] || []).push(fn); },
    setAttribute(k, v) { el.attributes[k] = v; },
    getAttribute(k) { return el.attributes[k] || null; },
    querySelector() { return makeElement(id + "-child"); },
    focus() {},
    showModal() { el.open = true; },
    _listeners: listeners,
  };
  return el;
}

test("ranking page renders summary, tables, method, toggle and dialog", async function () {
  const data = JSON.parse(fs.readFileSync(path.join(APP, "data", "ranking_demo.json"), "utf8"));
  const elements = {};
  global.document = {
    readyState: "complete",
    getElementById(id) { return (elements[id] = elements[id] || makeElement(id)); },
    querySelector() { return makeElement("query-stub"); },
    addEventListener() {},
  };
  global.window = globalThis;
  globalThis.LearnLoopRanking = require(path.join(APP, "ranking-core.js"));
  globalThis.LEARNLOOP_RANKING_DATA = data;
  global.fetch = () => Promise.resolve({ ok: true, json: () => Promise.resolve(data) });

  delete require.cache[require.resolve(path.join(APP, "ranking.js"))];
  require(path.join(APP, "ranking.js"));
  await new Promise((resolve) => setTimeout(resolve, 50));

  const summary = elements["ranking-summary"].innerHTML;
  assert.match(summary, /High priority/);
  assert.match(summary, /\$988,500/);

  const panels = elements["ranking-panels"].innerHTML;
  for (const name of ["Fagge Primary School", "Kakuri Secondary School", "Bolori University"]) {
    assert.ok(panels.includes(name), "panels should include " + name);
  }
  assert.ok(panels.includes("Combined table: 30 institutions"), "combined caption");
  assert.ok(panels.includes("ranked by sponsorship priority, highest need first"), "default order");
  assert.ok(panels.includes('data-institution-id="ter-009"'), "dialog trigger id");
  assert.ok(panels.includes("Fund core textbooks"), "top actions rendered");

  assert.match(elements["method-content"].innerHTML, /High 71\+/);
  assert.match(elements["verification-list"].innerHTML, /spot-checked/);
  assert.match(elements["footer-generated"].textContent, /ranking_demo\.json/);

  elements["rank-by"]._listeners.change.forEach((fn) => fn({ target: { value: "library" } }));
  assert.ok(
    elements["ranking-panels"].innerHTML.includes("ranked by library score, strongest first"),
    "library order caption after toggle"
  );

  elements["ranking-panels"]._listeners.click.forEach((fn) =>
    fn({ target: { getAttribute: (k) => (k === "data-institution-id" ? "ter-009" : null) } })
  );
  assert.equal(elements["details-title"].textContent, "Bolori University");
  assert.match(elements["details-content"].innerHTML, /Sponsorship priority/);
  assert.match(elements["details-content"].innerHTML, /demo record/);
});
