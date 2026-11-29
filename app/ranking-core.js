(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.LearnLoopRanking = factory();
  }
}(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  var LEVELS = ["primary", "secondary", "tertiary"];

  function isFiniteNumber(value) {
    return typeof value === "number" && isFinite(value);
  }

  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function safeRatio(numerator, denominator) {
    if (!isFiniteNumber(numerator) || !isFiniteNumber(denominator) || denominator <= 0) {
      return 0;
    }
    return numerator / denominator;
  }

  function percentage(numerator, denominator) {
    return clamp(safeRatio(numerator, denominator) * 100, 0, 100);
  }

  function formatInt(value) {
    return String(Math.round(value)).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  function levelBenchmark(config, level) {
    return config && config.benchmarks ? config.benchmarks[level] : null;
  }

  function priorityBand(score, scoring) {
    var bands = (scoring && scoring.priority_bands) || {};
    var highMin = isFiniteNumber(bands.high_min) ? bands.high_min : 71;
    var mediumMin = isFiniteNumber(bands.medium_min) ? bands.medium_min : 40;

    if (!isFiniteNumber(score)) {
      return "Unknown";
    }
    if (score >= highMin) {
      return "High";
    }
    if (score >= mediumMin) {
      return "Medium";
    }
    return "Low";
  }

  function buildActions(institution, computed, benchmark) {
    var textbookGap = 100 - computed.textbook_score;
    var collectionGap = 100 - computed.collection_score;
    var conditionGap = 100 - computed.condition_score;
    var digitalGap = 100 - computed.digital_score;
    var actions = [];

    if (textbookGap >= 30) {
      var learnersShort = institution.learners * textbookGap / 100;
      actions.push("Fund core textbooks for about " + formatInt(learnersShort) + " learners");
    }

    if (collectionGap >= 35) {
      actions.push(
        "Add about " + formatInt(computed.books_needed_for_benchmark) +
        " library books to reach the " + benchmark.label.toLowerCase() + " benchmark"
      );
    }

    if (conditionGap >= 30) {
      actions.push("Replace or repair worn stock");
    }

    if (digitalGap >= 40) {
      actions.push("Fund digital catalogue and connectivity");
    }

    if (computed.utilisation_pct < 40) {
      actions.push("Audit access and opening hours before adding stock");
    }

    if (!actions.length) {
      actions.push("Maintain stock and rotate titles");
    }

    return {
      short: actions[0],
      full: actions.join(". ") + "."
    };
  }

  function computeInstitution(institution, config) {
    var benchmark = levelBenchmark(config, institution.level);
    if (!benchmark) {
      throw new Error("No benchmark configured for level: " + institution.level);
    }

    var libraryWeights = (config.scoring && config.scoring.library_score_weights) || {};
    var priorityWeights = (config.scoring && config.scoring.priority_weights) || {};

    var booksPerLearner = safeRatio(institution.library_books, institution.learners);
    var conditionPct = percentage(institution.books_in_good_condition, institution.library_books);
    var utilisationPct = percentage(institution.active_borrowers, institution.learners);

    var collectionScore = clamp(safeRatio(booksPerLearner, benchmark.books_per_learner) * 100, 0, 100);
    var conditionScore = conditionPct;
    var utilisationScore = clamp(
      safeRatio(utilisationPct, benchmark.target_utilisation_pct) * 100,
      0,
      100
    );
    var digitalScore = clamp(
      isFiniteNumber(institution.digital_access_pct) ? institution.digital_access_pct : 0,
      0,
      100
    );
    var textbookScore = clamp(
      isFiniteNumber(institution.core_textbook_coverage_pct) ? institution.core_textbook_coverage_pct : 0,
      0,
      100
    );

    var libraryScore =
      (libraryWeights.collection || 0) * collectionScore +
      (libraryWeights.condition || 0) * conditionScore +
      (libraryWeights.utilisation || 0) * utilisationScore +
      (libraryWeights.digital || 0) * digitalScore;

    var priorityScore =
      (priorityWeights.textbook_gap || 0) * (100 - textbookScore) +
      (priorityWeights.collection_gap || 0) * (100 - collectionScore) +
      (priorityWeights.condition_gap || 0) * (100 - conditionScore) +
      (priorityWeights.digital_gap || 0) * (100 - digitalScore);

    var booksNeeded = Math.max(
      0,
      Math.ceil(institution.learners * benchmark.books_per_learner - institution.library_books)
    );

    var computed = Object.assign({}, institution, {
      level_label: benchmark.label,
      benchmark_books_per_learner: benchmark.books_per_learner,
      benchmark_target_utilisation_pct: benchmark.target_utilisation_pct,
      books_per_learner: booksPerLearner,
      books_needed_for_benchmark: booksNeeded,
      condition_pct: conditionPct,
      utilisation_pct: utilisationPct,
      collection_score: collectionScore,
      condition_score: conditionScore,
      utilisation_score: utilisationScore,
      digital_score: digitalScore,
      textbook_score: textbookScore,
      library_score: libraryScore,
      priority_score: priorityScore,
      priority_band: priorityBand(priorityScore, config.scoring),
      low_utilisation: utilisationPct < 40
    });

    var actions = buildActions(institution, computed, benchmark);
    computed.top_action = actions.short;
    computed.full_action = actions.full;

    return computed;
  }

  function rankInstitutions(institutions, config, level, metric) {
    var normalizedLevel = level === "combined" ? "all" : level;
    var metricKey = metric === "library" || metric === "library_score" ? "library_score" : "priority_score";

    var ranked = institutions
      .filter(function (institution) {
        return normalizedLevel === "all" || institution.level === normalizedLevel;
      })
      .map(function (institution) {
        return computeInstitution(institution, config);
      });

    ranked.sort(function (left, right) {
      var difference = right[metricKey] - left[metricKey];
      if (difference !== 0) {
        return difference;
      }
      return String(left.name).localeCompare(String(right.name));
    });

    ranked.forEach(function (institution, index) {
      institution.rank = index + 1;
    });

    return ranked;
  }

  function summarise(institutions, config) {
    var computed = institutions.map(function (institution) {
      return computeInstitution(institution, config);
    });

    var learners = 0;
    var libraryBooks = 0;
    var requestedUsd = 0;
    var highPriority = 0;
    var demoCount = 0;
    var flaggedCount = 0;

    computed.forEach(function (institution) {
      learners += institution.learners;
      libraryBooks += institution.library_books;
      requestedUsd += institution.estimated_cost_usd || 0;
      if (institution.priority_band === "High") {
        highPriority += 1;
      }
      if (institution.verification === "demo") {
        demoCount += 1;
      }
      if (Array.isArray(institution.data_quality_flags) && institution.data_quality_flags.length > 1) {
        flaggedCount += 1;
      }
    });

    return {
      institutions: computed.length,
      learners: learners,
      library_books: libraryBooks,
      average_books_per_learner: safeRatio(libraryBooks, learners),
      high_priority: highPriority,
      requested_usd: requestedUsd,
      demo_count: demoCount,
      flagged_count: flaggedCount
    };
  }

  return {
    LEVELS: LEVELS,
    computeInstitution: computeInstitution,
    rankInstitutions: rankInstitutions,
    summarise: summarise,
    priorityBand: priorityBand
  };
}));
