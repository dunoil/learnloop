const assert = require("node:assert/strict");
const test = require("node:test");

const ranking = require("../app/ranking-core.js");

const config = {
  benchmarks: {
    primary: { label: "Primary", books_per_learner: 0.75, target_utilisation_pct: 55 },
    secondary: { label: "Secondary", books_per_learner: 1.5, target_utilisation_pct: 50 },
    tertiary: { label: "Tertiary", books_per_learner: 8.0, target_utilisation_pct: 45 }
  },
  scoring: {
    library_score_weights: {
      collection: 0.35,
      condition: 0.25,
      utilisation: 0.20,
      digital: 0.20
    },
    priority_weights: {
      textbook_gap: 0.35,
      collection_gap: 0.30,
      condition_gap: 0.20,
      digital_gap: 0.15
    },
    priority_bands: { high_min: 71, medium_min: 40 }
  }
};

function fixture(overrides) {
  return Object.assign({
    id: "test-001",
    name: "Test Primary School",
    level: "primary",
    learners: 100,
    library_books: 75,
    books_in_good_condition: 75,
    active_borrowers: 55,
    core_textbook_coverage_pct: 100,
    digital_access_pct: 100,
    estimated_cost_usd: 0,
    verification: "demo",
    data_quality_flags: []
  }, overrides);
}

function closeTo(actual, expected, tolerance) {
  assert.ok(
    Math.abs(actual - expected) <= (tolerance || 0.000001),
    "Expected " + actual + " to be close to " + expected
  );
}

test("collection score uses the benchmark for each level", function () {
  const primary = ranking.computeInstitution(fixture({ level: "primary", library_books: 75 }), config);
  const secondary = ranking.computeInstitution(
    fixture({ level: "secondary", library_books: 150 }),
    config
  );
  const tertiary = ranking.computeInstitution(
    fixture({ level: "tertiary", library_books: 800 }),
    config
  );

  closeTo(primary.collection_score, 100);
  closeTo(secondary.collection_score, 100);
  closeTo(tertiary.collection_score, 100);
});

test("library score combines the documented weighted components", function () {
  const computed = ranking.computeInstitution(fixture(), config);

  closeTo(computed.collection_score, 100);
  closeTo(computed.condition_score, 100);
  closeTo(computed.utilisation_score, 100);
  closeTo(computed.digital_score, 100);
  closeTo(computed.library_score, 100);
  closeTo(computed.priority_score, 0);
  assert.equal(computed.priority_band, "Low");
});

test("priority bands use the configured high and medium thresholds", function () {
  assert.equal(ranking.priorityBand(39.9, config.scoring), "Low");
  assert.equal(ranking.priorityBand(40, config.scoring), "Medium");
  assert.equal(ranking.priorityBand(70.9, config.scoring), "Medium");
  assert.equal(ranking.priorityBand(71, config.scoring), "High");
  assert.equal(ranking.priorityBand(100, config.scoring), "High");
});

test("priority ranking and library ranking use different metrics", function () {
  const needsHelp = fixture({
    id: "needs-help",
    name: "Needs Help Primary",
    library_books: 10,
    books_in_good_condition: 0,
    active_borrowers: 0,
    core_textbook_coverage_pct: 0,
    digital_access_pct: 0
  });
  const strong = fixture({
    id: "strong",
    name: "Strong Primary",
    library_books: 100,
    books_in_good_condition: 100,
    active_borrowers: 60,
    core_textbook_coverage_pct: 100,
    digital_access_pct: 100
  });

  const byPriority = ranking.rankInstitutions([strong, needsHelp], config, "primary", "priority");
  const byLibrary = ranking.rankInstitutions([strong, needsHelp], config, "primary", "library");

  assert.equal(byPriority[0].name, "Needs Help Primary");
  assert.equal(byPriority[0].rank, 1);
  assert.equal(byLibrary[0].name, "Strong Primary");
  assert.equal(byLibrary[0].rank, 1);
});

test("combined ranking normalizes primary and tertiary collection scores", function () {
  const primary = fixture({
    id: "primary",
    name: "Primary",
    level: "primary",
    library_books: 75
  });
  const tertiary = fixture({
    id: "tertiary",
    name: "Tertiary",
    level: "tertiary",
    library_books: 800
  });

  const ranked = ranking.rankInstitutions([primary, tertiary], config, "combined", "library");

  assert.equal(ranked.length, 2);
  closeTo(ranked[0].collection_score, 100);
  closeTo(ranked[1].collection_score, 100);
});

test("top action prioritizes textbook, collection, condition, digital and access gaps", function () {
  const textbook = ranking.computeInstitution(
    fixture({ core_textbook_coverage_pct: 50 }),
    config
  );
  assert.match(textbook.top_action, /^Fund core textbooks/);

  const collection = ranking.computeInstitution(
    fixture({ library_books: 10, books_in_good_condition: 10 }),
    config
  );
  assert.match(collection.top_action, /^Add about/);

  const condition = ranking.computeInstitution(
    fixture({ books_in_good_condition: 0 }),
    config
  );
  assert.equal(condition.top_action, "Replace or repair worn stock");

  const digital = ranking.computeInstitution(
    fixture({ digital_access_pct: 0 }),
    config
  );
  assert.equal(digital.top_action, "Fund digital catalogue and connectivity");

  const lowUse = ranking.computeInstitution(
    fixture({ active_borrowers: 10 }),
    config
  );
  assert.equal(lowUse.top_action, "Audit access and opening hours before adding stock");

  const maintained = ranking.computeInstitution(fixture(), config);
  assert.equal(maintained.top_action, "Maintain stock and rotate titles");
});

test("full action includes every triggered recommendation", function () {
  const computed = ranking.computeInstitution(
    fixture({
      library_books: 10,
      books_in_good_condition: 0,
      active_borrowers: 0,
      core_textbook_coverage_pct: 0,
      digital_access_pct: 0
    }),
    config
  );

  assert.match(computed.full_action, /Fund core textbooks/);
  assert.match(computed.full_action, /Add about/);
  assert.match(computed.full_action, /Replace or repair worn stock/);
  assert.match(computed.full_action, /Fund digital catalogue and connectivity/);
  assert.match(computed.full_action, /Audit access and opening hours/);
  assert.ok(computed.full_action.endsWith("."));
});

test("summary totals aggregate learners, books, requests and high-priority count", function () {
  const primary = fixture({
    id: "primary",
    learners: 100,
    library_books: 75,
    estimated_cost_usd: 1000
  });
  const secondary = fixture({
    id: "secondary",
    level: "secondary",
    learners: 200,
    library_books: 300,
    estimated_cost_usd: 2000
  });

  const summary = ranking.summarise([primary, secondary], config);

  assert.equal(summary.institutions, 2);
  assert.equal(summary.learners, 300);
  assert.equal(summary.library_books, 375);
  closeTo(summary.average_books_per_learner, 1.25);
  assert.equal(summary.requested_usd, 3000);
  assert.equal(summary.high_priority, 0);
});

test("ranking ties fall back to institution name", function () {
  const alpha = fixture({ id: "alpha", name: "Alpha Primary" });
  const beta = fixture({ id: "beta", name: "Beta Primary" });

  const ranked = ranking.rankInstitutions([beta, alpha], config, "primary", "priority");

  assert.deepEqual(ranked.map(function (row) { return row.name; }), ["Alpha Primary", "Beta Primary"]);
});
