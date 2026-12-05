(() => {
  "use strict";

  const data = JSON.parse(document.getElementById("solver-data").textContent);
  const byId = id => document.getElementById(id);
  const format = new Intl.NumberFormat("en-US");
  const names = ["gray", "yellow", "green"];
  const symbols = ["−", "↔", "✓"];
  const strategies = {optimal: "Minimax", fixed: "Fixed opening"};
  const state = {history: [], rows: [], groups: new Map(), guess: "", draft: "00000"};
  const dictionaries = {};
  for (const [key, pool] of Object.entries(data.pools)) {
    dictionaries[key] = {};
    for (const [strategy, lines] of Object.entries(pool.lines)) {
      dictionaries[key][strategy] = lines.split("\n").map(line => line.split(" "));
    }
  }

  function feedback(guess, answer) {
    const unused = Array.from(answer);
    const tiles = ["0", "0", "0", "0", "0"];
    for (let i = 0; i < 5; i++) {
      if (guess[i] === answer[i]) {
        tiles[i] = "2";
        unused[i] = null;
      }
    }
    for (let i = 0; i < 5; i++) {
      if (tiles[i] === "2") continue;
      const pos = unused.indexOf(guess[i]);
      if (pos >= 0) {
        tiles[i] = "1";
        unused[pos] = null;
      }
    }
    return tiles.join("");
  }

  function element(tag, className, content) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (content !== undefined) node.textContent = content;
    return node;
  }

  function tileLabel(word, pattern) {
    return [...pattern].map((p, i) => word[i] + " " + names[p]).join(", ");
  }

  function tileRow(word, pattern, compact = false) {
    const row = element("span", compact ? "tile-row compact" : "tile-row");
    row.setAttribute("role", "img");
    row.setAttribute("aria-label", tileLabel(word, pattern));
    [...pattern].forEach((color, i) => {
      const tile = element("span", "tile " + names[color], compact ? symbols[color] : word[i]);
      if (!compact) tile.append(element("small", "", symbols[color]));
      row.append(tile);
    });
    return row;
  }

  function source() {
    return dictionaries[byId("tree-pool").value][byId("tree-strategy").value];
  }

  function remainingDepth(rows, turnsUsed) {
    return rows.reduce((n, path) => Math.max(n, path.length - turnsUsed), 0);
  }

  function wordCount(n) {
    return format.format(n) + (n === 1 ? " answer" : " answers");
  }

  function partition(rows, guess) {
    const groups = new Map();
    for (const path of rows) {
      const pattern = feedback(guess, path.at(-1));
      if (!groups.has(pattern)) groups.set(pattern, []);
      groups.get(pattern).push(path);
    }
    return groups;
  }

  function renderDraft() {
    const buttons = byId("entry-tiles").children;
    [...state.draft].forEach((p, i) => {
      const button = buttons[i];
      button.className = "entry-tile " + names[p];
      button.setAttribute("aria-label", `Position ${i + 1}, ${state.guess[i]}, ${names[p]}. Change color.`);
      button.replaceChildren(element("b", "", state.guess[i]), element("small", "", symbols[p]));
    });
    const size = state.groups.get(state.draft)?.length || 0;
    byId("apply-feedback").disabled = size === 0;
    byId("draft-count").textContent = size ?
      wordCount(size) + (size === 1 ? " matches" : " match") + " this row." :
      "No answer in this pool gives that row. Change a tile or choose a branch.";
  }

  function step(pattern) {
    const rows = state.groups.get(pattern);
    if (!rows) return;
    state.history.push({guess: state.guess, pattern, rows});
    byId("replay-message").textContent = "";
    renderTree();
    if (pattern === "22222") byId("turn-title").focus({preventScroll: true});
  }

  function renderHistory() {
    const container = byId("tree-history");
    container.replaceChildren();
    state.history.forEach(({guess, pattern, rows}, index) => {
      const row = element("div", "history-row");
      row.append(element("span", "turn-number", String(index + 1)), tileRow(guess, pattern),
        element("span", "history-count", pattern === "22222" ? "Solved" : wordCount(rows.length) + " left"));
      container.append(row);
    });
    for (const id of ["undo-turn", "reset-tree"]) byId(id).disabled = state.history.length === 0;
  }

  function renderBranches(solved) {
    const target = byId("branch-bars");
    target.replaceChildren();
    const n = state.rows.length;
    byId("candidate-list").textContent = state.rows.map(path => path.at(-1)).join(" · ");
    byId("candidate-summary").textContent = solved ? "See the answer" : "Inspect " + wordCount(n);
    if (solved) {
      byId("branch-summary").textContent = "Five greens end this branch. Undo a turn to try another reply.";
      return;
    }
    const ranked = Array.from(state.groups).sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0]));
    byId("branch-summary").textContent = ranked.length > 5 ?
      `The five largest of ${ranked.length} possible replies. Select a row to follow it.` :
      `${ranked.length} possible ${ranked.length === 1 ? "reply" : "replies"}. Select a row to follow it.`;
    ranked.slice(0, 5).forEach(([pattern, bucket]) => {
      const button = element("button", "branch-row");
      button.type = "button";
      button.setAttribute("aria-label", "Follow " + tileLabel(state.guess, pattern) + ", " + wordCount(bucket.length));
      button.append(tileRow(state.guess, pattern, true));
      const track = element("span", "bar-track");
      const bar = element("span", "branch-fill");
      bar.style.width = (100 * bucket.length / ranked[0][1].length) + "%";
      track.append(bar);
      button.append(track, element("span", "bar-count", format.format(bucket.length)));
      button.addEventListener("click", () => {
        step(pattern);
        byId("turn-title").focus({preventScroll: true});
      });
      target.append(button);
    });
  }

  function renderTree(draft) {
    const last = state.history.at(-1);
    state.rows = last?.rows || source();
    const turn = state.history.length;
    const solved = last?.pattern === "22222";
    byId("turn-entry").hidden = solved;
    byId("turn-title").textContent = solved ? `${last.guess} solved on turn ${turn}` :
      `Turn ${turn + 1} · Play ${state.rows[0][turn]}`;
    const left = remainingDepth(state.rows, turn);
    byId("turn-bounds").textContent = solved ? "" : wordCount(state.rows.length) +
      " in play · Up to " + left + (left === 1 ? " more guess" : " more guesses");
    state.guess = solved ? "" : state.rows[0][turn];
    state.groups = solved ? new Map() : partition(state.rows, state.guess);
    if (!solved) {
      state.draft = draft || (state.groups.size === 1 ? state.groups.keys().next().value : "00000");
      renderDraft();
    }
    renderBranches(solved);
    renderHistory();
  }

  for (let i = 0; i < 5; i++) {
    const button = element("button", "entry-tile");
    button.type = "button";
    button.addEventListener("click", () => {
      const tiles = [...state.draft];
      tiles[i] = String((Number(tiles[i]) + 1) % 3);
      state.draft = tiles.join("");
      renderDraft();
    });
    byId("entry-tiles").append(button);
  }
  byId("apply-feedback").addEventListener("click", () => step(state.draft));
  byId("hardest-reply").addEventListener("click", () => {
    const used = state.history.length + 1;
    const branches = Array.from(state.groups).sort((a, b) =>
      remainingDepth(b[1], used) - remainingDepth(a[1], used) ||
      b[1].length - a[1].length || a[0].localeCompare(b[0]));
    step(branches[0][0]);
  });
  byId("undo-turn").addEventListener("click", () => {
    const previous = state.history.pop();
    byId("replay-message").textContent = "";
    renderTree(previous.pattern);
  });

  function restart() {
    state.history = [];
    byId("replay-message").textContent = "";
    renderTree();
  }
  function setPool() {
    byId("replay-choices").replaceChildren(...source().map(path => {
      const option = element("option");
      option.value = path.at(-1);
      return option;
    }));
    byId("replay-answer").value = "";
    restart();
  }
  byId("reset-tree").addEventListener("click", restart);
  byId("tree-pool").addEventListener("change", setPool);
  byId("tree-strategy").addEventListener("change", restart);

  function replay(answer) {
    const lines = source();
    const path = lines.find(p => p.at(-1) === answer);
    if (!path) {
      byId("replay-message").textContent = answer + " is outside the selected answer pool.";
      return;
    }
    let rows = lines;
    state.history = path.map(guess => {
      const pattern = feedback(guess, answer);
      rows = rows.filter(p => feedback(guess, p.at(-1)) === pattern);
      return {guess, pattern, rows};
    });
    byId("replay-answer").value = answer;
    byId("replay-message").textContent = `Replayed ${answer} in ${path.length} turns.`;
    renderTree();
  }
  byId("replay-form").addEventListener("submit", event => {
    event.preventDefault();
    replay(byId("replay-answer").value.trim().toUpperCase());
  });

  const benchHint = "Hover for counts or choose a bar to replay a game that finished on that turn.";
  function renderBenchmark() {
    const pool = byId("benchmark-pool").value;
    const {summary, marks} = data.pools[pool];
    const size = dictionaries[pool].optimal.length;
    const image = byId("benchmark-image");
    image.src = pool === "original" ? "strategy-outcomes-original.png" : "strategy-outcomes.png";
    image.alt = `Solving turns across ${format.format(size)} answers. Minimax counts on turns one through six: ${summary.optimal.turns.join(", ")}. Fixed opening: ${summary.fixed.turns.join(", ")}.`;
    const container = byId("benchmark-marks");
    const caption = byId("benchmark-readout");
    container.replaceChildren();
    caption.textContent = benchHint;
    const table = byId("benchmark-counts");
    table.replaceChildren();
    for (let i = 0; i < 6; i++) {
      const row = element("tr");
      const label = element("th", "", String(i + 1));
      label.scope = "row";
      row.append(label, element("td", "", format.format(summary.optimal.turns[i])),
        element("td", "", format.format(summary.fixed.turns[i])));
      table.append(row);
    }
    for (const [strategy, turn, x, y, width, height] of marks) {
      const count = summary[strategy].turns[turn - 1];
      if (!count) continue;
      const rate = 100 * count / size;
      const percentage = rate < .1 ? "<0.1%" : rate.toFixed(1) + "%";
      const value = `${strategies[strategy]} · Turn ${turn} · ${wordCount(count)} (${percentage})`;
      const button = element("button", "bench-mark");
      button.type = "button";
      button.style.left = x + "%";
      button.style.top = (y - Math.max(0, 3 - height)) + "%";
      button.style.width = width + "%";
      button.style.height = Math.max(3, height) + "%";
      button.setAttribute("aria-label", value + ". Replay an example.");
      for (const name of ["pointerenter", "focus"]) button.addEventListener(name, () => { caption.textContent = value; });
      for (const name of ["pointerleave", "blur"]) button.addEventListener(name, () => { caption.textContent = benchHint; });
      button.addEventListener("click", () => {
        byId("tree-pool").value = pool;
        byId("tree-strategy").value = strategy;
        setPool();
        replay(source().find(path => path.length === turn).at(-1));
        byId("decision-tree").scrollIntoView();
        byId("turn-title").focus({preventScroll: true});
      });
      container.append(button);
    }
  }
  byId("turn-title").tabIndex = -1;
  byId("benchmark-pool").addEventListener("change", renderBenchmark);

  // The first reply is fixed by the verified certificate before the second
  // guess is read. The second reply is likewise fixed before the third guess.
  const legal = data.proof.guesses.split(" ");
  const guessIndex = new Map(legal.map((word, i) => [word, i]));
  const firstReplies = atob(data.proof.replies);
  const witnesses = data.proof.witnesses.split("\n").map(line => line.split(" "));
  const original = dictionaries.original.optimal.map(path => path.at(-1));

  function challenge() {
    const target = byId("proof-result");
    const inputs = ["proof-first", "proof-second", "proof-third"].map(byId);
    const guesses = inputs.map(input => input.value.trim().toUpperCase());
    const invalid = guesses.findIndex(g => !guessIndex.has(g));
    if (invalid >= 0) {
      target.textContent = `Guess ${invalid + 1} must be a word in the original legal guess dictionary.`;
      inputs[invalid].focus();
      return;
    }
    const scores = guesses.map(g => new Map(original.map(a => [a, feedback(g, a)])));
    const first = firstReplies.charCodeAt(guessIndex.get(guesses[0])).toString(3).padStart(5, "0");
    const witness = witnesses.find(words => {
      const p = scores[1].get(words[0]);
      return words.every(a => scores[0].get(a) === first && scores[1].get(a) === p);
    });
    if (!witness) throw new Error("Missing verified witness for these guesses");
    const second = scores[1].get(witness[0]);
    const buckets = new Map();
    for (const answer of witness) {
      const p = scores[2].get(answer);
      if (!buckets.has(p)) buckets.set(p, []);
      buckets.get(p).push(answer);
    }
    const [third, pair] = Array.from(buckets).sort((a, b) => b[1].length - a[1].length)[0];
    if (pair.length < 2) throw new Error("Invalid two-turn witness");
    let answers = original;
    const board = element("div", "proof-board");
    [first, second, third].forEach((pattern, i) => {
      answers = answers.filter(a => scores[i].get(a) === pattern);
      const row = element("div", "history-row");
      row.append(element("span", "turn-number", String(i + 1)), tileRow(guesses[i], pattern),
        element("span", "history-count", wordCount(answers.length) + " left"));
      board.append(row);
    });
    const explanation = element("div", "proof-explanation");
    explanation.append(element("strong", "", pair[0] + " or " + pair[1] + "?"),
      element("p", "", "Either word gives these exact three rows. You can submit only one on turn four."));
    const info = element("details");
    info.append(element("summary", "", "See the group behind this reply"),
      element("p", "", witness.join(" · ")),
      element("p", "", "Each word above survives the first two replies. For every legal third guess at least two words in this group still agree."));
    explanation.append(info);
    target.replaceChildren(board, explanation);
  }
  byId("proof-form").addEventListener("submit", event => {
    event.preventDefault();
    challenge();
  });
  setPool();
  renderBenchmark();
  challenge();
  document.documentElement.classList.add("solver-ready");
})();
