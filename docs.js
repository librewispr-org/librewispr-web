// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later
/* The search and the copy buttons in the documentation of LibreWispr.
Copyright (C) 2026 LibreWispr contributors
This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty. */
// Copy buttons, a mark for the part that is being read, and a search that happens on this page alone.
(() => {
  const draw = d => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("class", "icon"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); const p = document.createElementNS(s.namespaceURI, "path"); p.setAttribute("d", d); s.append(p); return s }
  const sheets = "M9 9h11v11H9zM5 15H4V4h11v1", tick = "m5 12.5 4.5 4.5L19 7.5"
  if (navigator.clipboard) for (const pre of document.querySelectorAll(".text pre")) {
    const b = Object.assign(document.createElement("button"), { className: "copy", type: "button", title: "Copy" }), block = Object.assign(document.createElement("div"), { className: "block" })
    const show = done => { b.replaceChildren(draw(done ? tick : sheets)); b.classList.toggle("done", done); b.setAttribute("aria-label", done ? "Copied" : "Copy these lines") }
    b.onclick = async () => { await navigator.clipboard.writeText(pre.querySelector("code").textContent.trim()); show(true); setTimeout(show, 1500, false) }
    show(false); pre.replaceWith(block); block.append(pre, b)  // outside of what can be scrolled, so that it stays in its corner
  }
  // The part that is being read is marked in "On this page".
  const parts = [...document.querySelectorAll(".parts a")].map(a => [a, document.getElementById(decodeURIComponent(a.hash.slice(1)))])
  const mark = () => { const at = parts.findLast(([, h]) => h.getBoundingClientRect().top < 140) || parts[0]; for (const [a] of parts) a.classList.toggle("now", a === at[0]) }
  if (parts.length) { mark(); addEventListener("scroll", mark, { passive: true }) }

  const box = document.querySelector(".search input"), list = document.querySelector(".search ol")
  const all = () => window.sections || new Promise(done => document.head.append(Object.assign(document.createElement("script"), { src: "search.js", onload: () => done(window.sections) })))
  const plain = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
  function snippet(text, words) {
    const low = plain(text), at = Math.max(0, Math.min(...words.map(w => low.indexOf(w)).filter(i => i >= 0), text.length)), from = Math.max(0, text.lastIndexOf(" ", Math.max(0, at - 30)))
    const out = document.createElement("span"), piece = (from ? "…" : "") + text.slice(from, from + 110).trim() + (text.length > from + 110 ? "…" : "")
    piece.split(new RegExp(`(${words.map(w => w.replace(/[^\p{L}\p{N}]/gu, "\\$&")).join("|")})`, "iu")).forEach((p, i) => out.append(i % 2 ? Object.assign(document.createElement("mark"), { textContent: p }) : p))
    return out
  }
  async function look() {
    const words = plain(box.value).split(/\s+/).filter(w => w.length > 1)
    const found = !words.length ? [] : (await all()).map(s => {
      const title = plain(s.title), of = plain(s.of), text = plain(s.text)
      const score = words.map(w => title.includes(w) ? 5 : of.includes(w) ? 3 : text.includes(w) ? 1 : 0)
      return [score.includes(0) ? 0 : score.reduce((a, b) => a + b), s]
    }).filter(f => f[0]).sort((a, b) => b[0] - a[0]).slice(0, 7)
    list.replaceChildren(...found.map(([, s]) => {
      const li = document.createElement("li"), a = Object.assign(document.createElement("a"), { href: `${s.page}.html${s.at ? "#" + s.at : ""}` })
      a.append(Object.assign(document.createElement("b"), { textContent: s.at ? `${s.of}: ${s.title}` : s.title }), snippet(s.text, words))
      li.append(a); return li
    }))
    if (words.length && !found.length) list.replaceChildren(Object.assign(document.createElement("li"), { textContent: "Nothing found. Try another word." }))
  }
  box.addEventListener("input", look)
  addEventListener("keydown", e => { if (e.key === "/" && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); box.focus() } if (e.key === "Escape" && document.activeElement === box) { box.value = ""; look() } })
})()
// @license-end
