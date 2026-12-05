(() => {
  "use strict";

  const {samples, layouts, orders, parts} = JSON.parse(document.querySelector("#chart-data").textContent);
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const number = new Intl.NumberFormat("en-US");
  const date = new Intl.DateTimeFormat("en-US", {month: "short", day: "numeric", year: "numeric", timeZone: "UTC"});
  const tooltip = document.querySelector("#chart-tooltip");
  const title = tooltip.querySelector("strong");
  const countLine = tooltip.querySelector(".count");
  const contextLine = tooltip.querySelector(".context");
  const charts = Array.from(document.querySelectorAll("figure.chart"));
  const format = value => number.format(value);
  const count = (counts, key) => counts[key] || 0;
  const formatDate = day => date.format(new Date(day + "T00:00:00Z"));
  let sampleKey;
  let active;
  let hoverPoint;

  function share(value, total, unit) {
    const counts = format(value) + " of " + format(total) + " " + unit;
    return total ? counts + " (" + (100 * value / total).toFixed(1) + "%)" : counts + " · no observations";
  }

  function details(name, row, col) {
    const s = samples[sampleKey];
    const unit = sampleKey === "original" ? "words" : "puzzle days";
    const ranked = orders[sampleKey][name];
    switch (name) {
      case "letter-frequency": {
        const letter = ranked[col];
        return [letter + " · Letter frequency", share(count(s.letters, letter), 5 * s.n, "letter positions"),
          "Present in " + share(count(s.presence, letter), s.n, unit) + "."];
      }
      case "vowel-counts": {
        const vowels = 5 - Math.floor(row / 2);
        const withY = row % 2 === 1;
        return [vowels + (vowels === 1 ? " vowel" : " vowels") + (withY ? " · including Y" : " · A, E, I, O, U"),
          share(count(withY ? s.vowels_y : s.vowels, vowels), s.n, unit),
          withY ? "Every written Y counts in this series." : ""];
      }
      case "position-leaders": {
        const slot = Math.floor(col / 5);
        const letter = ranked[col];
        return [letter + " in position " + (slot + 1), share(count(s.slots[slot], letter), s.n, unit), ""];
      }
      case "letter-positions": {
        const letter = alphabet[row + 13 * Math.floor(col / 5)];
        const slot = col % 5;
        const value = count(s.slots[slot], letter);
        return [letter + " in position " + (slot + 1), share(value, count(s.letters, letter), "occurrences of " + letter),
          "That slot contains " + letter + " in " + share(value, s.n, unit) + "."];
      }
      case "repeated-letters": {
        const letter = ranked[col];
        const extra = count(s.extra, letter);
        return [letter + " · Repeated letters", format(extra) + (extra === 1 ? " extra copy" : " extra copies"),
          "Repeated in " + share(count(s.repeat_presence, letter), s.n, unit) + "."];
      }
      case "unique-letters": {
        const unique = 5 - row;
        return [unique + (unique === 1 ? " distinct letter" : " distinct letters"), share(count(s.unique, unique), s.n, unit), ""];
      }
      case "related-letters": {
        const given = alphabet[col];
        const partner = alphabet[row];
        const same = given === partner;
        const value = same ? count(s.repeat_presence, given) : count(s.pairs[given], partner);
        return [same ? "A second " + given : partner + " alongside " + given,
          share(value, count(s.presence, given), unit + " containing " + given),
          same ? "Each answer with two or more copies counts once." : ""];
      }
      case "parts-of-speech": {
        const part = parts[row];
        const known = count(s.known, part);
        const missing = s.n - known;
        return [part, share(count(s.tagged, part), known, "labeled " + unit),
          missing ? "Missing this annotation for " + format(missing) + " of " + format(s.n) + " " + unit + "."
                  : "All " + format(s.n) + " " + unit + " have this annotation."];
      }
    }
  }

  function hide() {
    if (active) active.classList.remove("active");
    active = null;
    hoverPoint = null;
    tooltip.hidden = true;
  }

  function show(mark, point) {
    if (mark.closest(".chart").getAttribute("aria-busy") === "true") return;
    if (mark !== active) {
      hide();
      active = mark;
      mark.classList.add("active");
      const values = details(mark.closest(".chart").id, Number(mark.dataset.row), Number(mark.dataset.col));
      [title.textContent, countLine.textContent, contextLine.textContent] = values;
      tooltip.hidden = false;
    }
    hoverPoint = point && point.pointerType !== "touch" ? {clientX: point.clientX, clientY: point.clientY} : null;
    if (!point) {
      const box = mark.getBoundingClientRect();
      point = {clientX: Math.max(0, box.left) + (Math.min(innerWidth, box.right) - Math.max(0, box.left)) / 2,
               clientY: Math.max(0, box.top) + (Math.min(innerHeight, box.bottom) - Math.max(0, box.top)) / 2};
    }
    const rect = tooltip.getBoundingClientRect();
    const x = Math.min(innerWidth - rect.width - 8, point.clientX + 12);
    const above = point.clientY - rect.height - 12;
    const y = above >= 8 ? above : Math.min(innerHeight - rect.height - 8, point.clientY + 16);
    tooltip.style.left = Math.max(8, x) + "px";
    tooltip.style.top = Math.max(8, y) + "px";
  }

  function makeMarks(chart) {
    const svg = chart.querySelector(".marks");
    const grid = [];
    const fragment = document.createDocumentFragment();
    for (const panel of layouts[chart.id]) {
      for (let y = 0; y < panel.y.length - 1; y++) {
        for (let x = 0; x < panel.x.length - 1; x++) {
          const row = panel.row + y;
          const col = panel.col + x;
          const mark = document.createElementNS("http://www.w3.org/2000/svg", "rect");
          mark.setAttribute("x", panel.x[x]);
          mark.setAttribute("y", panel.y[y]);
          mark.setAttribute("width", panel.x[x + 1] - panel.x[x]);
          mark.setAttribute("height", panel.y[y + 1] - panel.y[y]);
          mark.setAttribute("role", "button");
          mark.setAttribute("tabindex", row === 0 && col === 0 ? "0" : "-1");
          mark.dataset.row = row;
          mark.dataset.col = col;
          (grid[row] ??= [])[col] = mark;
          fragment.append(mark);
        }
      }
      if (panel.legend) {
        // The printed legend sits in front of these cells.
        const [x, y, width, height] = panel.legend;
        const legend = document.createElementNS("http://www.w3.org/2000/svg", "path");
        legend.setAttribute("d", "M" + x + " " + y + "h" + width + "v" + height + "h-" + width + "Z");
        legend.setAttribute("fill", "transparent");
        legend.setAttribute("aria-hidden", "true");
        fragment.append(legend);
      }
    }
    svg.append(fragment);
    function hover(event) {
      if (event.pointerType !== "touch" && event.target.matches("rect")) show(event.target, event);
    }
    svg.addEventListener("pointerover", hover);
    svg.addEventListener("pointermove", hover);
    svg.addEventListener("pointerout", event => {
      if (event.pointerType !== "touch" && event.target === active && !event.relatedTarget?.matches?.("rect")) hide();
    });
    svg.addEventListener("click", event => {
      if (event.target.matches("rect")) show(event.target, event.detail ? event : null);
    });
    svg.addEventListener("focusin", event => {
      const mark = event.target;
      if (!mark.matches("rect")) return;
      svg.querySelector('[tabindex="0"]').setAttribute("tabindex", "-1");
      mark.setAttribute("tabindex", "0");
      show(mark);
    });
    svg.addEventListener("focusout", hide);
    svg.addEventListener("keydown", event => {
      let row = Number(event.target.dataset.row);
      let col = Number(event.target.dataset.col);
      switch (event.key) {
        case "ArrowRight": grid[row].length > 1 ? col++ : row++; break;
        case "ArrowLeft": grid[row].length > 1 ? col-- : row--; break;
        case "ArrowDown": grid.length > 1 ? row++ : col++; break;
        case "ArrowUp": grid.length > 1 ? row-- : col--; break;
        case "Home": row = 0; col = 0; break;
        case "End": row = grid.length - 1; col = grid[row].length - 1; break;
        case "Enter": case " ": event.preventDefault(); show(event.target); return;
        default: return;
      }
      event.preventDefault();
      grid[row]?.[col]?.focus();
    });
    return grid.flat();
  }

  function fromUrl() {
    const value = new URL(location.href).searchParams.get("sample");
    return Object.hasOwn(samples, value) ? value : "all";
  }

  function setSample(key, source) {
    hide();
    sampleKey = key;
    const s = samples[key];
    const period = s.start ? format(s.n) + " puzzle days · " + formatDate(s.start) + " – " + formatDate(s.end)
                           : format(s.n) + " distinct words in the 2022 answer list";
    for (const chart of charts) {
      chart.querySelector("select").value = key;
      chart.querySelector(".period").textContent = period;
      const img = chart.querySelector("img");
      const src = "charts/" + key + "/" + chart.id + ".png";
      img.alt = key === "all" ? img.dataset.archiveAlt : chart.getAttribute("aria-label") + ". " + period + ".";
      chart.setAttribute("aria-busy", "true");
      chart.classList.remove("failed");
      if (img.getAttribute("src") !== src) img.src = src;
      if (img.complete && img.naturalWidth && img.currentSrc === img.src) chart.removeAttribute("aria-busy");
      for (const mark of chart.cells) {
        const values = details(chart.id, Number(mark.dataset.row), Number(mark.dataset.col));
        mark.setAttribute("aria-label", values.filter(Boolean).join(". "));
      }
    }
    if (source) {
      const url = new URL(location.href);
      url.searchParams.set("sample", key);
      url.hash = source.id;
      // Some browsers restrict history changes for documents opened from disk.
      try { history.replaceState(history.state, "", url); } catch (error) {
        if (location.protocol !== "file:") throw error;
      }
    }
  }

  for (const chart of charts) {
    chart.cells = makeMarks(chart);
    const img = chart.querySelector("img");
    img.dataset.archiveAlt = img.alt;
    img.addEventListener("load", () => {
      if (img.currentSrc === img.src) chart.removeAttribute("aria-busy");
    });
    img.addEventListener("error", () => {
      chart.classList.add("failed");
      chart.removeAttribute("aria-busy");
      chart.querySelector(".period").textContent = "The chart image could not be loaded.";
    });
    chart.querySelector("select").addEventListener("change", event => setSample(event.target.value, chart));
    chart.querySelector(".enlarge").addEventListener("click", event => {
      hide();
      const enlarged = chart.querySelector(".plot").classList.toggle("enlarged");
      event.currentTarget.setAttribute("aria-pressed", String(enlarged));
      event.currentTarget.textContent = enlarged ? "Fit chart" : "Enlarge chart";
    });
  }
  document.addEventListener("pointerdown", event => { if (!event.target.closest(".marks rect")) hide(); });
  document.addEventListener("keydown", event => { if (event.key === "Escape") hide(); });
  window.addEventListener("scroll", () => {
    if (!active) return;
    if (active === document.activeElement && active.matches(":focus-visible")) show(active);
    else if (hoverPoint) {
      const mark = document.elementFromPoint(hoverPoint.clientX, hoverPoint.clientY)?.closest(".marks rect");
      if (mark) show(mark, hoverPoint);
      else hide();
    } else hide();
  }, true);
  window.addEventListener("resize", hide);
  window.addEventListener("popstate", () => setSample(fromUrl()));
  setSample(fromUrl());
  document.documentElement.classList.add("interactive");
  function revealChart() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target?.matches(".chart")) return;
    for (let parent = target.parentElement; parent; parent = parent.parentElement) {
      if (parent.matches("details")) parent.open = true;
    }
    target.scrollIntoView({block: "start"});
  }
  window.addEventListener("hashchange", revealChart);
  revealChart();
})();
