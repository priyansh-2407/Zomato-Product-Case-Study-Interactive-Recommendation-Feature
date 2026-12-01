// Runs the website's own JavaScript (web/data.js, web/sql-data.js, web/app.js) in Node,
// so the Python tests can compare against exactly what visitors see.
// Usage: node tests/js_harness.js < request.json   →   prints JSON
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const WEB = path.join(__dirname, '..', 'web');
const noop = () => {};
const fakeEl = () => ({ addEventListener: noop, classList: { add: noop, remove: noop, toggle: noop }, style: {}, querySelectorAll: () => [] });
const sandbox = {
  console,
  document: { addEventListener: noop, getElementById: () => null, querySelector: () => null, querySelectorAll: () => [], createElement: fakeEl },
  window: { addEventListener: noop, scrollY: 0 },
  IntersectionObserver: function () { return { observe: noop }; },
  setTimeout: noop, requestAnimationFrame: noop
};
sandbox.window.window = sandbox.window;
vm.createContext(sandbox);
for (const f of ['data.js', 'sql-data.js', 'app.js']) {
  vm.runInContext(fs.readFileSync(path.join(WEB, f), 'utf8'), sandbox, { filename: f });
}

const req = JSON.parse(fs.readFileSync(0, 'utf8') || '{}');
const run = code => vm.runInContext(code, sandbox);
sandbox.__req = req;

const out = run(`(() => {
  const req = __req;
  const res = {};
  res.config = {
    mood_cuisine_map: MOOD_CUISINE_MAP,
    budget_options: BUDGET_OPTIONS, eta_options: ETA_OPTIONS, distance_options: DISTANCE_OPTIONS,
    default_weights: STATE.defaultWeights,
    sensitivity: SENSITIVITY
  };
  res.restaurants = RESTAURANTS;
  res.profiles = USER_PROFILES.profiles;
  res.summary = SQL_RESULTS.summary;
  res.sensitivity = sensitivityAnalysis(SQL_RESULTS.summary.occasional_contribution);
  const base = UNIT_ECONOMICS.scenarios;
  res.scenarios = {};
  for (const k of Object.keys(base)) {
    const s = base[k], S = SQL_RESULTS.summary;
    res.scenarios[k] = calcBusinessImpact({
      eligible_users: s.eligible_users, current_freq: S.occasional_orders_per_month,
      new_freq: S.occasional_orders_per_month + s.freq_lift, aov: S.avg_order_value,
      contribution_per_order: S.occasional_contribution, cannibalization: s.cannibalization
    });
  }
  res.recommendations = (req.scenarios || []).map(sc => {
    STATE.selectedProfile = sc.profile ? USER_PROFILES.profiles.find(p => p.id === sc.profile) : null;
    STATE.selectedMood = sc.mood || null; STATE.selectedBudget = sc.budget || null;
    STATE.selectedCuisine = sc.cuisine || null; STATE.selectedEta = sc.eta || null;
    STATE.selectedDiet = sc.diet || null; STATE.selectedDistance = sc.distance || null;
    STATE.selectedDiscovery = sc.discovery || null;
    return getRecommendations({ ...STATE.defaultWeights }).map(r => ({ id: r.id, score: r.finalScore }));
  });
  return JSON.stringify(res);
})()`);
process.stdout.write(out);
