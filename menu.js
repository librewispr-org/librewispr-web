// @license magnet:?xt=urn:btih:1f739d935676111cfff4b4693e3816e664797050&dn=gpl-3.0.txt GPL-3.0-or-later
/* The menu of librewispr.org on small screens.
Copyright (C) 2026 LibreWispr contributors
This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty. */
// The menu opens and closes by itself, without this script. This closes it also after a choice, with Esc, and when something else is touched.
(() => {
  const menu = document.querySelector(".nav details")
  menu.addEventListener("click", e => { if (e.target.closest("a")) menu.open = false })
  addEventListener("pointerdown", e => { if (menu.open && !menu.contains(e.target)) menu.open = false })
  addEventListener("keydown", e => { if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus() } })
  menu.addEventListener("focusout", e => { if (e.relatedTarget && !menu.contains(e.relatedTarget)) menu.open = false })
})()
// @license-end
