// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later
/* The recording on the front page of librewispr.org.
Copyright (C) 2026 LibreWispr contributors
This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty. */
// Plays while it is on the screen, unless the reader has asked their system for less movement or has paused it. Without this script, its own buttons do the same.
(() => {
  const film = document.getElementById("film"), dark = matchMedia("(prefers-color-scheme: dark)"), still = matchMedia("(prefers-reduced-motion: reduce)")
  let paused = false, ours = false
  const poster = () => film.poster = `demo/call-${dark.matches ? "dark" : "light"}.webp`
  poster()
  dark.addEventListener("change", () => { poster(); film.load() })
  film.addEventListener("pause", () => { if (!ours) paused = true; ours = false })
  film.addEventListener("play", () => paused = false)
  new IntersectionObserver(([it]) => {
    if (it.isIntersecting && !paused && !still.matches) film.play().catch(() => {})
    else if (!it.isIntersecting && !film.paused) { ours = true; film.pause() }
  }, { threshold: 0.4 }).observe(film)
})()
// @license-end
