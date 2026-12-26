// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later
/* The demonstration on the front page of librewispr.org.
Copyright (C) 2026 LibreWispr contributors
This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty. */
// The front page does what the app does: hold the key, and let go. It plays back dictations; it never asks for a microphone.
(() => {
  const mac = /Mac|iPhone|iPad/.test(navigator.platform), touch = matchMedia("(hover: none)").matches, still = matchMedia("(prefers-reduced-motion: reduce)").matches
  const get = id => document.getElementById(id), hold = get("hold"), pill = get("pill"), said = get("said"), typed = get("typed"), voice = [...get("voice").children], scene = document.querySelector(".scene")
  // What is said, piece by piece, and what comes out when you let go there.
  const talks = [
    [["um can you uh send me the draft", "Can you send me the draft?"], [" by friday", "Can you send me the draft by Friday?"], [" no wait thursday", "Can you send me the draft by Thursday?"]],
    [["so the meeting is at two thirty", "So the meeting is at 2:30."], [" no scratch that three o'clock", "So the meeting is at 3:00."], [" in the uh in the small room", "So the meeting is at 3:00 in the small room."]],
    [["open slash etc slash hosts", "Open /etc/hosts"], [" and um add a line", "Open /etc/hosts and add a line"], [" for the new server", "Open /etc/hosts and add a line for the new server"]],
  ]
  let turn = 0, held = false, since = 0, timer = 0, done = 0, alone = true, show = 0  // alone: nobody has tried it yet, so it plays by itself
  const bars = [...pill.children]
  hold.innerHTML = touch ? "<kbd>Hold this</kbd> to try it" : `Hold <kbd>${mac ? "Right Option" : "Right Ctrl"}</kbd> to try it`
  pill.dataset.is = "rest"

  function step() {
    const talk = talks[turn], words = talk.flatMap(([w], n) => w.trim().split(" ").map(x => [x, n])), now = Math.min(words.length, Math.floor((performance.now() - since) / 290) + 1)
    said.textContent = words.slice(0, now).map(w => w[0]).join(" ")
    done = words[now - 1][1] - (now < words.length && words[now][1] === words[now - 1][1] ? 1 : 0)
    const loud = now < words.length
    if (!still) bars.forEach((b, i) => b.style.height = (loud ? 5 + Math.random() * (i % 8 ? 20 : 9) : 4) + "px")
    if (!still) voice.forEach((b, i) => b.style.height = (loud ? 18 + Math.random() * (i % 6 ? 82 : 34) : 9) + "%")
    if (!loud && alone && held === "alone") { held = true; clearInterval(timer); timer = setTimeout(up, 700) }
  }
  function down(by) {
    if (by !== "alone") { alone = false; clearTimeout(show); if (held) { clearInterval(timer); clearTimeout(timer); held = false } } else if (held) return
    held = by === "alone" ? by : true; scene.classList.add("talking"); clearInterval(timer); clearTimeout(timer)
    typed.textContent = ""; said.textContent = ""; pill.dataset.is = "listen"; hold.setAttribute("aria-pressed", "true")
    since = performance.now(); step(); timer = setInterval(step, 80)
  }
  function up() {
    if (!held) return
    held = false; clearInterval(timer); clearTimeout(timer); hold.setAttribute("aria-pressed", "false"); scene.classList.remove("talking"); voice.forEach(b => b.style.height = "")
    bars.forEach(b => b.style.height = "")
    if (performance.now() - since < 500) { said.textContent = "Keep the key held down while speaking."; pill.dataset.is = "rest"; return }
    pill.dataset.is = "tidy"
    const out = talks[turn][Math.max(0, done)][1]
    timer = setTimeout(() => { typed.textContent = out; pill.dataset.is = "rest"; turn = (turn + 1) % talks.length; if (alone) again() }, 500)  // about as long as it takes
  }
  const again = () => { clearTimeout(show); show = setTimeout(() => { if (alone && near && !document.hidden) down("alone"); else if (alone) again() }, 3200) }
  let near = false  // the gnu or the letter is on the screen
  if (!still) { const seen = new Set(), eye = new IntersectionObserver(all => { for (const it of all) seen[it.isIntersecting ? "add" : "delete"](it.target); near = seen.size > 0 }, { threshold: 0.35 })
    eye.observe(document.querySelector(".speaker")); eye.observe(document.querySelector(".sheet")); again() }

  hold.addEventListener("pointerdown", e => { if (e.button) return; e.preventDefault(); hold.focus({ preventScroll: true }); hold.setPointerCapture(e.pointerId); down() })
  let pressed = false  // a key that is held repeats itself
  for (const what of ["pointerup", "pointercancel", "lostpointercapture"]) hold.addEventListener(what, up)
  hold.addEventListener("contextmenu", e => e.preventDefault())
  const ours = e => e.code === (mac ? "AltRight" : "ControlRight") || document.activeElement === hold && (e.code === "Space" || e.code === "Enter")
  addEventListener("keydown", e => { if (ours(e)) { if (e.code === "Space") e.preventDefault(); if (!pressed) down(); pressed = true } })
  addEventListener("keyup", e => { if (ours(e)) { pressed = false; up() } })
  addEventListener("blur", () => { pressed = false; if (!alone) up() })

  const system = /Win/.test(navigator.platform) ? "Windows" : /iPhone|iPad|Android/.test(navigator.userAgent) ? "" : mac ? "Mac" : /Linux/.test(navigator.platform) ? "GNU/Linux" : ""
  if (system) get("get").textContent = `Download for ${system}`
})()
// @license-end
