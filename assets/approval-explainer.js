(() => {
  "use strict";
  const root = document.querySelector("[data-explainer]");
  if (!root) return;
  const full = root.dataset.explainer === "full";

  function initialize({ playOnOpen = false } = {}) {
    const $ = (id) => root.querySelector("#" + id);
    const motion = matchMedia("(prefers-reduced-motion: reduce)");
    const wait = (ms) =>
      new Promise((resolve) => setTimeout(resolve, motion.matches ? 0 : ms));
    const nodes = root.querySelectorAll(".node");
    let focusTarget = null;
    const names = {
      read: "Read ticket INC-4411",
      reset: "Reset Ravi's password",
      mfa: "Change Ravi's MFA device",
    };
    let s,
      busy = false,
      run = 0,
      auto = false;
    const sha = async (t) =>
      [
        ...new Uint8Array(
          await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)),
        ),
      ]
        .map((b) => b.toString(16).padStart(2, "0"))
        .join("");
    const print = (p, l) => sha(p + "|" + l.what + "|" + l.res);
    async function add(what, res, held) {
      if (!full) return;
      const log = s.log;
      const line = { what, res, held };
      line.fp = await print(log.at(-1)?.fp ?? "start", line);
      log.push(line);
    }
    function say(b, t, red) {
      $("say").className = red ? "red" : "";
      $("say").innerHTML = "<b>" + b + "</b><span>" + t + "</span>";
    }
    function draw(bad = -1) {
      $("count").textContent = s.changes;
      if (full)
        $("log").innerHTML =
          s.log
            .map(
              (l, i) =>
                `<li class="${i === bad ? "bad" : ""}"><span>${i + 1}</span><span>${l.what}</span><b class="${l.held ? "h" : ""}">${l.res}</b><code>${l.fp.slice(0, 24)}</code></li>`,
            )
            .join("") ||
          "<li><span></span><span>Nothing yet. Send a request.</span></li>";
      const next = !s.reset
        ? "reset"
        : (s.state === "none" && !s.used) || s.state === "approved"
          ? "mfa"
          : "";
      for (const b of root.querySelectorAll("[data-t]")) {
        b.disabled = busy;
        b.classList.toggle("next", b.dataset.t === next && !busy);
      }
      if (full)
        $("mfa").textContent =
          s.state === "approved"
            ? "Send the same MFA request again"
            : names.mfa;
      if (full) {
        $("tamper").disabled = busy || s.tampered || !s.log.length;
        $("check").disabled = busy || !s.log.length;
      }
      $("boss").classList.toggle("asks", s.state === "waiting");
      cta();
      if (!full) return;
      const c = $("card");
      c.className = s.state === "waiting" ? "wait" : "";
      c.innerHTML =
        s.state === "waiting"
          ? `<h3>Request ${s.req}</h3><dl><dt>Tool</dt><dd>Change MFA device</dd><dt>User</dt><dd>Ravi</dd><dt>Why held</dt><dd>The password was already reset in this session. The two together can be risky.</dd></dl><p class="soft">If you approve, one identical request can go through within 15 minutes.</p><div class="row"><button class="go" id="yes">Approve</button><button id="no">Decline</button></div>`
          : s.state === "approved"
            ? `<h3>Request ${s.req} approved</h3><p>Nothing has been sent yet. The agent has to send the same request again.</p>`
            : s.state === "declined"
              ? `<h3>Request ${s.req} declined</h3><p>The same request stays blocked for the rest of this session.</p>`
              : s.used
                ? "<h3>Approval used</h3><p>It worked once. If the agent asks again, you get a new request.</p>"
                : '<h3>Nothing is waiting</h3><p class="soft">Safe requests go straight through, so they never land on your desk.</p>';
      if (!busy && s.state === "waiting") {
        $("yes").onclick = () => decide(true);
        $("no").onclick = () => decide(false);
      }
      if (
        !busy &&
        focusTarget === c &&
        document.activeElement === document.body
      ) {
        (c.querySelector("button") || $("cta").querySelector("button"))?.focus({
          preventScroll: true,
        });
        focusTarget = null;
      }
    }
    const X = { ravi: "12.5%", bot: "37.5%", gate: "62.5%", tool: "87.5%" };
    function put(x, up) {
      const token = $("tok");
      const icon = (up ? $("boss") : $("gate"))
        .querySelector("svg")
        .getBoundingClientRect();
      token.style.left = X[x];
      token.style.top =
        icon.top -
        $("track").getBoundingClientRect().top +
        icon.height / 2 +
        "px";
    }
    const text = [
      "Requester asks for help",
      "AI agent asks to reset the password",
      "Rules engine checks and allows it",
      "Support system resets the password",
      "AI agent asks to change the MFA device",
      "Rules engine sees a risky pair and holds it",
      "Approver sees the request and decides",
      "AI agent sends the same request again",
      "Rules engine checks again and allows it once",
      "Support system changes the MFA device",
    ];
    function step(n) {
      $("tok").textContent = n || "";
      if (!n) return;
      s.step = n;
      [...$("steps").querySelectorAll("li")].forEach(
        (l, i) =>
          (l.className =
            i + 1 < n
              ? "done"
              : i + 1 === n
                ? "now" + (n === 6 || n === 7 ? " hold" : "")
                : ""),
      );
      $("stept").textContent = "Step " + n + " of 10: " + text[n - 1];
    }
    function show(x, up, c = "") {
      const t = $("tok");
      t.style.transition = "none";
      t.className = c;
      put(x, up);
      t.offsetWidth;
      t.style.transition = "";
      t.style.opacity = 1;
    }
    function act(el, c) {
      $(el).classList.remove(c);
      $(el).offsetWidth;
      $(el).classList.add(c);
    }
    function cta() {
      const h = $("cta");
      if (h.contains(document.activeElement)) focusTarget = h;
      h.replaceChildren();
      if (busy || auto) return;
      const add = (t, f, go) => {
        const b = document.createElement("button");
        b.textContent = t;
        if (go) b.className = "go";
        b.onclick = f;
        h.append(b);
      };
      if (s.ended) add("Try it yourself", () => start(), 1);
      else if (!s.reset) add("Next: reset the password", () => ask("reset"), 1);
      else if (s.state === "waiting") {
        add("Approve", () => decide(true), 1);
        add("Decline", () => decide(false));
      } else if (s.state === "approved")
        add("Next: send the same request again", () => ask("mfa"), 1);
      else if (s.used || s.state === "declined")
        add("Start over", () => start(), 1);
      else add("Next: change the MFA device", () => ask("mfa"), 1);
      if (focusTarget === h) {
        if (document.activeElement === document.body)
          h.querySelector("button")?.focus({ preventScroll: true });
        focusTarget = null;
      }
    }
    async function travel(ok, up, n) {
      const id = run,
        t = $("tok");
      step(n);
      act("bot", "talk");
      show("bot");
      await wait(n ? 650 : 150);
      put("gate");
      await wait(560);
      if (id !== run) return;
      step(n && n + 1);
      if (ok) {
        $("track").classList.add("open");
        await wait(n ? 700 : 280);
        put("tool");
        await wait(560);
        if (id === run) step(n && n + 2);
        await wait(n ? 650 : 0);
      } else {
        t.classList.add("held");
        await wait(n ? 800 : 420);
        if (up) {
          put("gate", 1);
          await wait(420);
          if (id === run) step(n && n + 2);
          await wait(500);
        }
      }
      if (id !== run) return;
      $("track").classList.remove("open");
      t.style.opacity = 0;
    }
    async function ask(tool) {
      if (busy) return;
      busy = true;
      nodes.forEach((e) => e.classList.remove("on"));
      root.querySelector(".stage").scrollIntoView({ block: "nearest" });
      if (full) $("verdict").textContent = "";
      draw();
      const id = run;
      const risky = tool === "mfa" && s.reset,
        ok = !risky || s.state === "approved";
      await travel(
        ok,
        !ok && s.state === "none",
        tool === "reset" && s.step === 1
          ? 2
          : tool === "mfa" && s.step === 4
            ? 5
            : tool === "mfa" && s.step === 7 && s.state === "approved"
              ? 8
              : 0,
      );
      if (id !== run) return;
      if (ok) {
        const byApproval = risky;
        await add(names[tool], byApproval ? "Allowed by approval" : "Allowed");
        if (tool !== "read") s.changes++;
        if (tool === "reset") s.reset = true;
        if (byApproval) {
          s.state = "none";
          s.used = true;
          say(
            "It went through, once.",
            "Send it again, and the rules engine will hold it again.",
          );
        } else if (tool === "reset")
          say(
            "Allowed. Normal work goes straight through.",
            "Now change the MFA device for the same user.",
          );
        else if (tool === "mfa")
          say(
            "Allowed, because nothing risky came before it.",
            "On its own this is ordinary work. Start over, reset the password first, and see the difference.",
          );
        else say("Allowed.", "Reading a ticket changes nothing.");
      } else if (s.state === "declined") {
        await add(names[tool], "Declined, not sent", 1);
        say(
          "Declined, and not sent.",
          "The approver already said no to this exact request.",
          1,
        );
      } else if (s.state === "waiting") {
        await add(names[tool], "Still held, not sent", 1);
        say(
          "Still waiting for the approver.",
          "Asking again doesn't speed it up.",
          1,
        );
      } else {
        s.state = "waiting";
        s.used = false;
        s.req = "R-" + ++s.n;
        await add(names[tool], "Held, not sent", 1);
        say(
          "Held. The support system never saw this request.",
          "The password was already reset in this session. The approver decides.",
          1,
        );
      }
      busy = false;
      draw();
    }
    async function decide(yes) {
      if (busy) return;
      if (full && $("card").contains(document.activeElement))
        focusTarget = $("card");
      busy = true;
      cta();
      nodes.forEach((e) => e.classList.remove("on"));
      root.querySelector(".stage").scrollIntoView({ block: "nearest" });
      const id = run;
      s.state = yes ? "approved" : "declined";
      $("boss").classList.remove("asks");
      if (yes) {
        show("gate", 1);
        await wait(100);
        put("gate");
        await wait(450);
        $("tok").style.opacity = 0;
      } else {
        act("boss", "no");
        await wait(700);
      }
      if (id !== run) return;
      await add(
        "Approver decided on " + s.req,
        yes ? "Approved" : "Declined",
        !yes,
      );
      if (id !== run) return;
      yes
        ? say(
            "Approved, but nothing has been sent.",
            "The agent now sends the same request again.",
          )
        : say(
            "Declined.",
            "The change never happens. The record shows who was asked and what they said.",
            1,
          );
      busy = false;
      draw();
    }
    async function verify() {
      let p = "start";
      for (const [i, l] of s.log.entries()) {
        const f = await print(p, l);
        if (f !== l.fp) {
          draw(i);
          $("verdict").textContent =
            `Line ${i + 1} was changed after it was written.`;
          return;
        }
        p = l.fp;
      }
      $("verdict").textContent =
        `All ${s.log.length} line${s.log.length > 1 ? "s are" : " is"} intact.`;
    }
    function tamper() {
      const i = Math.max(
          0,
          s.log.findLastIndex((l) => l.held),
        ),
        l = s.log[i];
      l.res = l.held ? "Allowed" : "Never happened";
      l.held = 0;
      s.tampered = true;
      draw();
      $("verdict").textContent =
        "One line now says something else. Can you tell which? Check the record.";
    }
    async function start(animate = true) {
      const id = ++run;
      busy = true;
      s = {
        log: [],
        changes: 0,
        reset: false,
        state: "none",
        used: false,
        n: 0,
        step: 1,
        tampered: false,
      };
      $("tok").style.opacity = 0;
      $("track").classList.remove("open");
      if (full) $("verdict").textContent = "";
      await add(names.read, "Allowed");
      if (id !== run) return;
      say(
        'Ravi: "I can\'t sign in."',
        "Start with the password reset. Then try the MFA device.",
      );
      draw();
      step(1);
      if (!animate) {
        busy = false;
        draw();
        return;
      }
      act("ravi", "talk");
      show("ravi");
      await wait(500);
      put("bot");
      await wait(600);
      if (id !== run) return;
      $("tok").style.opacity = 0;
      busy = false;
      draw();
    }
    root
      .querySelectorAll("[data-t]")
      .forEach((b) => (b.onclick = () => ask(b.dataset.t)));
    if (full) {
      $("again").onclick = () => start();
      $("check").onclick = verify;
      $("tamper").onclick = tamper;
    }
    const who = {
      ravi: [
        "Requester",
        "I have a problem and ask for help. In this story, Ravi can't sign in.",
      ],
      bot: [
        "AI agent",
        "I read the ticket and send requests. I can't change anything myself or approve my own requests.",
      ],
      gate: [
        "Rules engine",
        "I check each request against fixed rules and remember this session. I'm not AI, so nobody can talk me round.",
      ],
      boss: [
        "Approver",
        "Only risky requests reach me. I see every detail before I decide, and my approval works once.",
      ],
      tool: [
        "Support system",
        "I do the actual work: passwords and MFA devices. A held request never reaches me.",
      ],
    };
    const pause = (ms) => new Promise((r) => setTimeout(r, ms));
    let shown = 0,
      story = 0,
      idle;
    for (const k in who)
      $(k).onclick = async () => {
        if (busy) return;
        const n = ++shown;
        nodes.forEach((e) => e.classList.toggle("on", e.id === k));
        say(...who[k]);
        $("say").scrollIntoView({ block: "nearest" });
        if (k === "gate") {
          $("track").classList.add("open");
          await wait(700);
          if (!busy) $("track").classList.remove("open");
        } else if (k === "boss") {
          act("boss", "talk");
          $("boss").classList.add("asks");
          await wait(1100);
          if (s.state !== "waiting") $("boss").classList.remove("asks");
        } else if (k === "ravi") {
          act("ravi", "talk");
          step(0);
          show("ravi");
          await wait(80);
          if (!busy) put("bot");
          await wait(600);
          if (!busy) $("tok").style.opacity = 0;
        } else act(k, k === "tool" ? "flash" : "talk");
        await pause(3500);
        if (n === shown) $(k).classList.remove("on");
      };
    const playing = () => auto;
    function halt() {
      story++;
      auto = false;
      if (!busy) cta();
      $("play").textContent = "Play the story";
    }
    async function play() {
      const n = ++story;
      auto = true;
      $("play").textContent = "Stop the story";
      root.querySelector(".stage").scrollIntoView({ block: "nearest" });
      await start();
      if (n !== story) return;
      for (const f of [
        () => ask("reset"),
        () => ask("mfa"),
        () => decide(true),
        () => ask("mfa"),
        () => ask("mfa"),
      ]) {
        await pause(2600);
        if (n !== story) return;
        await f();
      }
      await pause(2600);
      if (n !== story) return;
      s.ended = true;
      say(
        "That's the whole story.",
        "Safe work went straight through. Risky work waited for a person. A second try was held again.",
      );
      halt();
      return true;
    }
    $("play").onclick = () => (playing() ? halt() : play());
    if (!full) {
      root.addEventListener("pointerdown", event => {
        if (playing() && !event.target.closest("#play")) halt();
      }, true);
    }
    if (full) {
      const kiosk = () => location.hash === "#kiosk";
      const restartIdle = () => {
        clearTimeout(idle);
        if (kiosk() && !playing()) {
          idle = setTimeout(async () => {
            if (await play()) restartIdle();
          }, 30000);
        }
      };
      const interrupt = (event) => {
        if (
          playing() &&
          (kiosk() || event.type === "pointerdown") &&
          !event.target.closest("#play")
        )
          halt();
        restartIdle();
      };
      const mode = () => {
        document.body.classList.toggle("kiosk", kiosk());
        if (kiosk()) window.scrollTo(0, 0);
        else if (playing()) halt();
        restartIdle();
      };
      $("play").onclick = async () => {
        if (playing()) halt();
        else {
          clearTimeout(idle);
          if (!(await play())) return;
        }
        restartIdle();
      };
      document.addEventListener("pointerdown", interrupt, true);
      document.addEventListener("keydown", interrupt, true);
      window.addEventListener("hashchange", mode);
      mode();
    }
    if (playOnOpen) {
      const stage = root.querySelector(".stage");
      stage.tabIndex = -1;
      stage.focus({ preventScroll: true });
      play();
    } else {
      start(full);
    }
  }

  if (full) {
    initialize();
    return;
  }

  const launch = root.querySelector("#start-short-story");
  const status = root.querySelector("#short-story-status");
  launch.hidden = false;
  launch.addEventListener("click", async () => {
    if (launch.getAttribute("aria-disabled") === "true") return;
    launch.setAttribute("aria-disabled", "true");
    status.hidden = true;

    const style = document.createElement("link");
    style.rel = "stylesheet";
    style.href = "/assets/approval-explainer.css";
    const styled = new Promise((resolve, reject) => {
      style.addEventListener("load", resolve, { once: true });
      style.addEventListener("error", reject, { once: true });
    });
    document.head.append(style);

    try {
      const [response] = await Promise.all([fetch("/hold-and-approve.html"), styled]);
      if (!response.ok) throw new Error("Story unavailable");
      const doc = new DOMParser().parseFromString(await response.text(), "text/html");
      const playRow = doc.querySelector(".approval-explainer .play-row");
      const stage = doc.querySelector(".approval-explainer .stage");
      if (!playRow || !stage) throw new Error("Story markup missing");
      const tip = stage.querySelector(".tap");
      tip.lastChild.textContent = " to see what it does.";
      const container = root.querySelector("#short-story");
      container.append(playRow, stage);
      launch.setAttribute("aria-expanded", "true");
      launch.hidden = true;
      container.hidden = false;
      initialize({ playOnOpen: true });
    } catch {
      style.remove();
      launch.removeAttribute("aria-disabled");
      status.hidden = false;
      status.textContent = "The story couldn’t load. Try again or open the full explainer.";
    }
  });
})();
