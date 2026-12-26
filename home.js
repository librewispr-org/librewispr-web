// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later
/* The sentences on the front page of librewispr.org that put themselves right, and the choice of a system for the download.
Copyright (C) 2026 LibreWispr contributors
This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty. */
// Without this script, the words that are not typed are struck out, and what is typed instead stands next to them.
(() => {
  const system = /Win/.test(navigator.platform) ? "windows" : /Mac|iPhone|iPad/.test(navigator.platform) ? "mac" : "linux"
  document.getElementById(system).checked = true

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return
  // Every word gets a box of its own, whose width can go to nothing.
  const talks = [...document.querySelectorAll(".talk")]
  const boxes = talk => [...talk.querySelectorAll(".part-of")]
  for (const talk of talks) {
    for (const part of talk.querySelectorAll("s, b")) {
      if (part.querySelector("code")) { part.classList.add("part-of"); continue }
      const words = part.textContent.match(/[^ ]+ */g)
      part.replaceChildren(...words.map((w, n) => Object.assign(document.createElement("span"), { className: "part-of", textContent: w })))
    }
  }
  const gone = box => box.closest("s") !== null
  const measure = talk => {  // how wide each word is, before anything moves
    talk.classList.remove("waits"); for (const box of boxes(talk)) { box.style.transition = "none"; box.style.width = "" }
    for (const box of boxes(talk)) box.dataset.width = Math.ceil(box.getBoundingClientRect().width)
  }
  const spoken = talk => { talk.classList.add("waits"); for (const box of boxes(talk)) box.style.width = gone(box) ? box.dataset.width + "px" : "0" }
  const typed = talk => {
    talk.classList.remove("waits")
    for (const box of boxes(talk)) { box.style.transition = ""; box.style.width = gone(box) ? "0" : box.dataset.width + "px"; if (gone(box)) box.style.opacity = "0" }
  }
  document.fonts.ready.then(() => {
    for (const talk of talks) { measure(talk); spoken(talk) }
    const seen = new IntersectionObserver(all => { for (const it of all) if (it.isIntersecting) { seen.unobserve(it.target); setTimeout(() => typed(it.target), 700) } }, { rootMargin: "0px 0px -30% 0px", threshold: 0.6 })
    for (const talk of talks) seen.observe(talk)
    let wide = innerWidth
    addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; for (const box of talks.flatMap(boxes)) if (!gone(box) && !box.closest(".waits")) box.style.width = "auto" } })
  })
})()
// @license-end
