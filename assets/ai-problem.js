(() => {
  "use strict";
  const { stories: S } = JSON.parse(
    document.getElementById("problem-data").textContent,
  );
  const N = [
    "The story",
    "The problem",
    "Inside the black box",
    "The fix",
    "In the framework",
  ];
  const M = [
    [
      "ContextOps",
      "What your AI knows",
      "A written method your people follow",
      "https://github.com/context-stack-org/ContextOps",
    ],
    [
      "ContextBoundary",
      "Where data goes, what AI may do",
      "A written standard, with checkpoint software you can run",
      "https://github.com/context-stack-org/ContextBoundary",
    ],
    [
      "Sthala",
      "Where your AI runs",
      "A design to copy from, still early",
      "https://github.com/context-stack-org/Sthala",
    ],
  ];
  const Q = {
    delivery: [
      ["We run and support systems", "AMS / Run"],
      ["Project by project", "Waterfall / Project"],
      ["Product teams, short cycles", "Agile / Product"],
      ["We build the platform", "Platform / Engineering"],
      ["A mix", "Mixed / unknown"],
    ],
    need: [
      ["Find our weak spots", "Governance assessment"],
      ["Design help", "Architecture guidance"],
      ["Rules and controls", "Policy and control mapping"],
      ["Use it from my AI assistant", "MCP workflow integration"],
      ["Just something to read", "Repository or document entry point"],
    ],
  };
  const $ = (id) => document.getElementById(id);
  const P = $("pane");
  const pick = $("pick");
  const play = $("play");
  const anchors = [...pick.querySelectorAll("a")];
  const X = ["16.6%", "50%", "83.3%"];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const scroll = () => (motion.matches ? "auto" : "smooth");
  let c = null,
    step = 0,
    far = 0,
    beat = -1,
    open = false,
    fixed = false,
    run = 0;
  const ans = { delivery: null, need: null };

  function focusStep() {
    const heading = P.querySelector("h2");
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
    play.scrollIntoView({ behavior: scroll(), block: "start" });
  }

  function go(n) {
    run++;
    step = n;
    far = Math.max(far, n);
    if (n === 0) beat = -1;
    if (n === 3) fixed = false;
    $("tabs").innerHTML = N.map(
      (t, i) =>
        `<button data-i="${i}" ${i === n ? 'aria-current="step"' : ""} class="${i < n ? "done" : ""}" ${i > far ? "disabled" : ""}>${i + 1}. ${t}</button>`,
    ).join("");
    [story, problem, box, fix, frame][step]();
    focusStep();
  }

  function fromLink() {
    const previous = c;
    c = S.find((story) => "#" + story.k === location.hash) ?? null;
    for (const anchor of anchors) {
      if (c && anchor.hash === location.hash)
        anchor.setAttribute("aria-current", "location");
      else anchor.removeAttribute("aria-current");
    }
    if (!c) {
      run++;
      play.hidden = true;
      P.replaceChildren();
      if (previous)
        anchors.find((anchor) => anchor.hash === "#" + previous.k)?.focus();
      return;
    }
    far = 0;
    open = fixed = false;
    play.hidden = false;
    go(0);
  }

  pick.addEventListener("click", (event) => {
    const anchor = event.target.closest("a");
    if (
      !anchor ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey
    )
      return;
    if (anchor.hash === location.hash) {
      event.preventDefault();
      fromLink();
    }
  });

  window.addEventListener("hashchange", fromLink);
  $("story-fallback").hidden = true;
  $("tabs").onclick = (e) => {
    const b = e.target.closest("button");
    if (b && !b.disabled) go(+b.dataset.i);
  };
  const next = (id, f) => {
    $(id).onclick = f;
  };
  function story() {
    P.innerHTML = `<h2>${c.card}</h2><div class="set"><p>${c.where}</p><details><summary>I work in IT support. What is this for me?</summary><p>${c.ams}</p></details></div><div class="trk">${c.act.map(([n, p]) => `<div class="ac">${p}${n}</div>`).join("")}<span id="d" aria-hidden="true" hidden></span></div><div class="say" id="say" hidden><p id="tx" role="status"></p></div><div class="b"><button class="go" id="nx">Play the story</button></div>`;
    next("nx", tick);
  }
  function tick() {
    if (beat === 3) return go(1);
    beat++;
    const [a, t] = c.say[beat],
      d = $("d");
    $("say").hidden = false;
    if (d.hidden) {
      d.style.left = X[a];
      d.hidden = false;
    }
    d.style.left = X[a];
    d.textContent = beat + 1;
    [...P.querySelectorAll(".ac")].forEach((x, n) => {
      x.classList.remove("on");
      x.offsetWidth;
      x.classList.toggle("on", n === a);
    });
    $("tx").textContent = t;
    $("say").classList.toggle("r", beat === 3);
    $("nx").textContent =
      beat === 3 ? "So what was the problem?" : `Next (${beat + 1} of 4)`;
  }
  function problem() {
    P.innerHTML = `<h2>What really went wrong</h2><p class="big">${c.prob}</p><p class="soft">From the outside you only see a question go in and an answer or an action come out. Let's look at the part in between.</p><div class="b"><button class="go" id="nx">Look inside the black box</button></div>`;
    next("nx", () => go(2));
  }
  function nodes(mode) {
    const n = (i) => {
      let f = mode === "fix" && i > 2 ? c.good[i - 3] : c.flow[i],
        k = "",
        t = "";
      if (!f) {
        f = mode === "fix" ? c.fix : c.gap;
        k = mode === "fix" ? "fix" : "gap";
        if (mode === "fix") t = `<a class="step-framework" href="/ai-governance-framework.html#${c.fw.toLowerCase()}">${c.fw}</a>`;
      }
      const button = `<button class="nd ${k}" data-n="${i}" aria-pressed="false"><i>${i + 1}</i>${f[0]}</button>`;
      return t ? `<div class="step-with-framework">${button}${t}</div>` : button;
    };
    return `<div class="flow">${n(0)}<div class="box">${n(1)}${n(2)}${n(3)}</div>${n(4)}</div>`;
  }
  function tap(mode) {
    P.querySelectorAll(".nd").forEach(
      (b) =>
        (b.onclick = () => {
          P.querySelectorAll(".nd").forEach((x) =>
            x.setAttribute("aria-pressed", x === b),
          );
          const i = +b.dataset.n,
            f =
              mode === "fix" && i > 2
                ? c.good[i - 3]
                : c.flow[i] || (mode === "fix" ? c.fix : c.gap);
          $("tx").innerHTML = "<strong>" + f[0] + ".</strong> " + f[1];
          $("say").className =
            "say" + (b.classList.contains("gap") ? " r" : "");
        }),
    );
  }
  function box() {
    if (!open) {
      P.innerHTML = `<h2>This is all that most people see</h2><div class="flow"><div class="nd">${c.flow[0][0]}</div><div class="box shut"><b>?</b>The black box</div><div class="nd">${c.flow[4][0]}</div></div><div class="b"><button class="go" id="nx">Open the box</button></div>`;
      next("nx", () => {
        open = true;
        box();
        focusStep();
      });
      return;
    }
    P.innerHTML = `<h2>Step 3 is the hole</h2>${nodes("gap")}<div class="say r" id="say"><p id="tx" role="status"><strong>${c.gap[0]}.</strong> ${c.gap[1]}</p></div><p class="soft">Tap any step to see what it does.</p><div class="b"><button class="go" id="nx">Fix step 3</button></div>`;
    tap("gap");
    next("nx", () => go(3));
  }
  function fix() {
    P.innerHTML = `<h2>Fill step 3, and the ending changes</h2>${nodes("fix")}<div class="say" id="say"><p id="tx" role="status"><strong>${c.fix[0]}.</strong> ${c.fix[1]}</p></div><p class="soft">Tap any step to see what it does.</p><div class="b"><button class="go" id="nx">Run the story again</button></div>`;
    tap("fix");
    next("nx", async () => {
      if (fixed) return go(4);
      if ($("nx").getAttribute("aria-disabled") === "true") return;
      const me = ++run,
        L = [...P.querySelectorAll(".nd")];
      $("nx").setAttribute("aria-disabled", "true");
      for (const b of L) {
        L.forEach((x) => x.classList.toggle("lit", x === b));
        b.click();
        await new Promise((r) => setTimeout(r, motion.matches ? 0 : 1200));
        if (me !== run) return;
      }
      L.forEach((x) => x.classList.remove("lit"));
      $("tx").innerHTML = "<strong>This time:</strong> " + c.end;
      $("say").className = "say";
      fixed = true;
      $("nx").removeAttribute("aria-disabled");
      $("nx").textContent = "Where is this in the framework?";
    });
  }
  function frame() {
    P.innerHTML = `<h2>You are here in Context Stack</h2><div class="say"><p><strong>This time:</strong> ${c.end}</p></div><div class="map">${M.map((m) => `<a href="${m[3]}" class="${m[0] === c.fw ? "on" : ""}" ${m[0] === c.fw ? 'aria-current="true"' : ""}><b>${m[0]}</b><span>${m[1]}</span><span class="soft">${m[2]}</span></a>`).join("")}</div>
 <div class="two"><div><h3>${c.sec}</h3><p>${c.rule}</p><a class="story-link" href="${c.secu}">Open this part of ${c.fw}</a><ul>${c.more.map(([l, u]) => `<li><a href="${u}">${l}</a></li>`).join("")}</ul></div>
 <div><h3>Apply it to your own work</h3><p>Pick what fits, then paste the text below into your own AI assistant.</p><p><strong>How does your team work?</strong></p><div class="ch" data-g="delivery" role="group" aria-label="How your team works"></div><p><strong>What would help you next?</strong></p><div class="ch" data-g="need" role="group" aria-label="What would help next"></div><textarea id="pr" readonly aria-label="Prompt to copy"></textarea><button id="cp">Copy the prompt</button><p id="cs" role="status" class="soft"></p></div></div>
 <div class="b"><button id="ag">Pick another story</button></div>`;
    for (const g in Q) {
      const h = P.querySelector(`[data-g=${g}]`);
      h.innerHTML = Q[g]
        .map(
          ([l, v], n) =>
            `<button data-n="${n}" aria-pressed="${ans[g] === v}">${l}</button>`,
        )
        .join("");
      h.onclick = (e) => {
        const b = e.target.closest("button");
        if (!b) return;
        ans[g] = Q[g][b.dataset.n][1];
        for (const x of h.children) x.setAttribute("aria-pressed", x === b);
        fill();
      };
    }
    fill();
    $("ag").onclick = () => {
      anchors
        .find((anchor) => anchor.hash === location.hash)
        ?.focus({ preventScroll: true });
      pick.scrollIntoView({ behavior: scroll(), block: "start" });
    };
    $("cp").onclick = async () => {
      try {
        await navigator.clipboard.writeText($("pr").value);
        $("cs").textContent = "Copied.";
      } catch {
        $("pr").select();
        $("cs").textContent = "Selected. Press Ctrl+C to copy.";
      }
    };
  }
  function fill() {
    $("pr").value =
      `Use Context Stack to assess this situation.\n\nProblem: ${c.label}\nDelivery mode: ${ans.delivery || "not selected"}\nNeed: ${ans.need || "not selected"}\n\nStart with ${c.fw}, section "${c.sec}": ${c.secu}\nUse ${c.sup} as the supporting layer. Identify the first governance questions, likely weak controls, and the documents we should read first. Keep enforcement separate from framework guidance.`;
    $("cs").textContent = "";
  }
  fromLink();
})();
