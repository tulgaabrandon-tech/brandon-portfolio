// BrandOn portfolio: page layouts (Volume direction).
// Each layout takes one page record from data.json. Layouts never hold content;
// they only arrange what the record gives them. Missing fields are skipped.

#import "lib.typ": *

#let get(p, k, d: none) = { let v = p.at(k, default: none); if v == none { d } else { v } }

// ---- Cover ---------------------------------------------------------------------
#let cover(p) = {
  let v = get(p, "variant")
  let bg = if v == "black" { "black" } else { "red" }
  ground(bg)
  at(cx(5), -rel(0.14), logo("mark", variant: if bg == "red" { "white" } else { "red" }, height: rel(1.25)))
  at(M, M, logo("logotype", variant: "white", height: rel(0.035)))
  let meta = (get(p, "title"), get(p, "edition_label"), get(p, "city")).filter(x => x != none)
  at(M, M + rel(0.06), block(width: span(4), text(font: sans, size: 8.5pt, weight: 500, fill: white, meta.join(linebreak()))))
  if get(p, "prepared_for") != none {
    at(M, M + rel(0.16), block(width: span(4), {
      block(below: 2mm, label(fill: white, get(p, "prepared_label", d: "Prepared for")))
      text(font: sans, size: 15pt, weight: 700, fill: white, p.prepared_for)
    }))
  }
  if get(p, "slogan") != none {
    // Bottom margin doubled: the script word's descenders hang below the baseline.
    let h = rel(0.42)
    at(M, H - 2 * M - h, frame(span(6), h, align(bottom,
      accented(p.slogan, get(p, "accent"), size: rel(0.08), fill: white)), id: "cover slogan"))
  }
}

// ---- Intro: agency name in Black, about text in light (brandbook p9) ----------------
#let intro(p) = {
  // Reading order: mark, headline (left), story (right, same top line), capabilities row (bottom).
  ground("white")
  at(M, M, logo("mark", height: rel(0.07)))
  let top = M + rel(0.17)
  let has-items = get(p, "items") != none and p.items.len() > 0
  let row-h = if has-items { 24mm } else { 0mm }
  let avail = H - M - row-h - top - 8mm
  at(M, top, frame(span(6) - G, avail, display(p.headline, size: rel(0.075)), id: "intro headline"))
  if get(p, "body") != none {
    at(cx(7), top + 1.5mm, frame(span(5), avail, body(size: 11.5pt, weight: 300, paras(p.body)), id: "intro body"))
  }
  if has-items {
    let y = H - M - row-h
    at(M, y, line(length: W - 2 * M, stroke: 0.5pt + ink))
    at(M, y + 3mm, text(font: sans, size: 7.5pt, weight: 700, fill: red, p.items_label))
    let n = p.items.len()
    let cw = (W - 2 * M - G * (n - 1)) / n
    for (i, it) in p.items.enumerate() {
      at(M + i * (cw + G), y + 10mm, block(width: cw, {
        num(size: 8pt, weight: 700, fill: red, if i < 9 { "0" + str(i + 1) } else { str(i + 1) })
        v(1.2mm, weak: true)
        body(size: 11pt, weight: 600, it)
      }))
    }
  }
  folio()
}

// ---- Capabilities ---------------------------------------------------------------------
#let capabilities(p) = {
  ground("black")
  at(M, M, label(fill: white, p.label))
  let items = p.items
  let size = if items.len() > 8 { rel(0.055) } else { rel(0.075) }
  at(cx(3), M, frame(span(9), H - 2 * M - 6mm, {
    for (i, it) in items.enumerate() {
      grid(columns: (span(1) + G, 1fr), align: (left + top, left + top),
        pad(top: size * 0.16, num(size: 9pt, fill: red, if i < 9 { "0" + str(i + 1) } else { str(i + 1) })),
        display(it, size: size, fill: white))
      v(size * 0.18)
    }
  }, id: "capabilities"))
  folio(fill: white)
}

// ---- Section opener ----------------------------------------------------------------------
#let section(p) = {
  ground(get(p, "ground", d: "red"))
  if get(p, "no") != none {
    at(M - 1.5mm, M - rel(0.025), num(size: rel(0.6), weight: 900, fill: white, p.no))
  }
  let h = rel(0.3)
  at(M, H - M - h, frame(span(10), h, align(bottom, display(p.title, size: rel(0.11), fill: white)), id: "section title"))
  folio(fill: white)
}

// ---- Project opener -----------------------------------------------------------------------
#let meta-line(p) = (get(p, "client"), get(p, "category"), get(p, "year")).filter(x => x != none).map(str)

#let opener(p) = {
  ground("black")
  let ttl = display(p.name, size: rel(0.11), fill: white, leading: 0.2em)
  if get(p, "style") == "panel" {
    // light image: the title gets its own black band below the image
    let ih = rel(0.66)
    img-at(p.image, 0mm, 0mm, W, ih, id: "opener image")
    at(M, ih + M * 0.8, frame(span(8), H - ih - 1.8 * M, ttl, id: "opener title"))
    at(cx(9), ih + M * 0.8, block(width: span(3), label(fill: white, meta-line(p).join(linebreak()))))
  } else {
    img-at(p.image, 0mm, 0mm, W, H, id: "opener image")
    at(M, M, block(width: span(4), label(fill: white, meta-line(p).join(linebreak()))))
    let h = rel(0.36)
    at(M, H - M - h, frame(span(10), h, align(bottom, ttl), id: "opener title"))
  }
  if get(p, "no") != none {
    at(W - M - 20mm, M, box(width: 20mm, align(right, num(size: 9pt, fill: white, p.no))))
  }
  folio(fill: white)
}

// ---- Project info: image left, black panel right ----------------------------------------
#let info-panel(p, x, w) = {
  if get(p, "no") != none {
    at(x, M - rel(0.035), num(size: rel(0.26), weight: 900, fill: white, p.no))
  }
  let y = rel(0.4)
  at(x, y, frame(w, H - y - M - 6mm, {
    if get(p, "title") != none { display(p.title, size: rel(0.065), fill: white, leading: 0.2em); v(6mm) }
    if get(p, "summary") != none { body(size: 12.5pt, weight: 500, fill: white, p.summary); v(7mm) }
    let rows = get(p, "meta", d: ())
    if rows.len() > 0 {
      grid(columns: (span(1) + G, 1fr), row-gutter: 3mm, column-gutter: 0mm,
        ..rows.map(r => (label(fill: white.transparentize(40%), r.at(0)), body(size: 8.5pt, weight: 400, fill: white, r.at(1)))).flatten())
    }
  }, id: "info panel"))
}

#let info(p) = {
  ground("black")
  if get(p, "image") != none {
    img-at(p.image, 0mm, 0mm, cx(7) - G / 2, H, id: "info image")
    info-panel(p, cx(7) + 2mm, span(5) - 2mm)
  } else {
    info-panel(p, cx(4), span(6))
  }
  folio(fill: white, running: get(p, "running"))
}

// ---- Image pages ---------------------------------------------------------------------------
#let caption-at(p, fill: white) = {
  if get(p, "caption") != none {
    at(M, H - 8.5mm - 5mm, block(width: span(6), label(fill: fill, p.caption)))
  }
}

#let full(p) = {
  ground("black")
  img-at(p.image, 0mm, 0mm, W, H, id: "full image")
  caption-at(p)
  folio(fill: white, running: get(p, "running"))
}

#let pair(p) = {
  ground("black")
  let w = (W - G) / 2
  img-at(p.images.at(0), 0mm, 0mm, w, H, id: "pair left")
  img-at(p.images.at(1), w + G, 0mm, w, H, id: "pair right")
  folio(fill: white, running: get(p, "running"))
}

#let trio(p) = {
  ground("black")
  let big = cx(8) - G
  let sh = (H - G) / 2
  img-at(p.images.at(0), 0mm, 0mm, big, H, id: "trio large")
  img-at(p.images.at(1), big + G, 0mm, W - big - G, sh, id: "trio top")
  img-at(p.images.at(2), big + G, sh + G, W - big - G, sh, id: "trio bottom")
  folio(fill: white, running: get(p, "running"))
}

// Row of 2 to 4 images inside the margins, heights from their aspect ratio.
#let row(p) = {
  ground("black")
  let ims = p.images
  let n = ims.len()
  let ratios = ims.map(i => i.w / i.h)
  let avail-w = W - 2 * M - (n - 1) * G
  let h = calc.min(avail-w / ratios.sum(), H - 2 * M - 10mm)
  let total = ratios.map(r => r * h).sum() + (n - 1) * G
  let x = (W - total) / 2
  let y = (H - h) / 2
  for (i, im) in ims.enumerate() {
    at(x, y, img(im, ratios.at(i) * h, h, id: "row " + str(i + 1)))
    x += ratios.at(i) * h + G
  }
  folio(fill: white, running: get(p, "running"))
}

// Whole image, never cropped, on a flat ground (logos, mockups, artwork).
#let framed(p) = {
  let g = get(p, "ground", d: "black")
  ground(g)
  let im = p.image
  let maxw = W - 2 * cx(1)
  let maxh = H - 2 * M - 14mm
  let r = im.w / im.h
  let (w, h) = if maxw / r <= maxh { (maxw, maxw / r) } else { (maxh * r, maxh) }
  at((W - w) / 2, (H - h) / 2 - 2mm, img(im, w, h, fit: "contain", id: "framed image"))
  caption-at(p, fill: on(g))
  folio(fill: on(g), running: get(p, "running"))
}

// ---- Text page ---------------------------------------------------------------------------------
#let textpage(p) = {
  ground("white")
  if get(p, "label") != none { at(M, M, label(p.label)) }
  at(M, M + rel(0.08), frame(span(5), rel(0.4), display(p.title, size: rel(0.07)), id: "text title"))
  at(cx(6), M + rel(0.08), frame(span(6), H - 2 * M - rel(0.08) - 8mm,
    body(size: 11pt, paras(p.paragraphs)), id: "text body"))
  folio(running: get(p, "running"))
}

// ---- Clients ---------------------------------------------------------------------------------------
#let clients(p) = {
  ground("white")
  at(M, M, label(p.label))
  at(M, M + rel(0.06), display(p.title, size: rel(0.11)))
  let names = p.names
  let cols = if names.len() > 24 { 4 } else { 3 }
  at(M, rel(0.42), frame(W - 2 * M, H - rel(0.42) - M - 6mm,
    columns(cols, gutter: G, {
      for n in names { text(font: sans, size: 13pt, weight: 700, n); linebreak() }
    }), id: "client list"))
  folio()
}

// ---- Contact -----------------------------------------------------------------------------------------
#let contact(p) = {
  ground("red")
  at(M, M, logo("mark", variant: "white", height: rel(0.09)))
  let h = rel(0.3)
  at(M, rel(0.25), frame(span(8), h, align(bottom, display(p.title, size: rel(0.13), fill: white)), id: "contact title"))
  at(M, rel(0.62), block(width: W - 2 * M, grid(columns: (1fr,) * 4, column-gutter: G,
    ..p.lines.map(l => {
      label(fill: white, l.at(0)); linebreak()
      text(font: sans, size: 13pt, weight: 600, fill: white, l.at(1))
    }))))
  folio(fill: white)
}

// ---- Closing ---------------------------------------------------------------------------------------------
#let closing(p) = {
  ground("black")
  let s = rel(0.14)
  at((W - s) / 2, (H - s) / 2 - rel(0.06), logo("mark", height: s))
  if get(p, "slogan") != none {
    at(M, H / 2 + rel(0.08), block(width: W - 2 * M, align(center,
      accented(p.slogan, get(p, "accent"), size: 18pt, fill: white))))
  }
}

#let LAYOUTS = (
  cover: cover, intro: intro, capabilities: capabilities, section: section,
  opener: opener, info: info, full: full, pair: pair, trio: trio, row: row,
  framed: framed, text: textpage, clients: clients, contact: contact, closing: closing,
)

// =====================================================================================
// Case system (Dentsu edition and later): one title font, one fixed position for the
// title and text on every case page. Text column = columns 1 to 4; images to the right.
// =====================================================================================
#let case-text-w = span(4)
#let case-top = (
  meta: M, title: M + 6mm, ctx: M + 33mm, services: M + 45mm, blocks: M + 55mm,
)
#let case-title(t) = display(t, size: 30pt, leading: 0.22em)

#let case-meta(p) = at(M, case-top.meta, {
  if get(p, "no") != none { num(size: 7pt, fill: red, p.no); h(3mm) }
  if get(p, "client") != none { label(p.client) }
})

// Case page. Title always sits at the same place; everything under it flows and
// shows only what the project has. One block of text alone becomes a statement.
#let case(p) = {
  ground("white")
  case-meta(p)
  let has-film = get(p, "film") != none
  let tb = if has-film { H - M - 23mm } else { H - M - 6mm }
  let hl = get(p, "highlight")
  let statement = p.blocks.len() == 1 and hl == none
  let highlight-block = if hl != none {
    grid(columns: (auto, 1fr), column-gutter: 3mm, align: (left + bottom, left + bottom),
      num(size: 30pt, weight: 900, fill: red, hl.figure),
      pad(bottom: 1.8mm, body(size: 9.5pt, weight: 700, hl.label)))
    v(1.6mm, weak: true)
  }
  at(M, case-top.title, frame(case-text-w, tb - case-top.title, {
    case-title(p.name)
    v(5mm, weak: true)
    if get(p, "context") != none { body(size: 11pt, weight: 300, p.context); v(2.5mm, weak: true) }
    if get(p, "services") != none { label(fill: mid, D.labels.services + ":  " + p.services) }
    v(8mm, weak: true)
    if statement {
      text(font: sans, size: 13pt, weight: 300, fill: ink)[#set par(leading: 0.62em); #p.blocks.first().text]
    } else {
      for b in p.blocks {
        text(font: sans, size: 7.5pt, weight: 700, fill: red, b.label)
        v(1.4mm, weak: true)
        if b.key == "result" and hl != none { highlight-block }
        if b.text != none { body(size: 9.5pt, weight: 400, b.text) } else if D.draft { needed(lower(b.label)) }
        v(3.4mm, weak: true)
      }
      if hl != none and not p.blocks.any(b => b.key == "result") { highlight-block }
    }
  }, id: "case text"))
  if has-film { at(M, H - M - 19mm, block(width: case-text-w, film-block(p.film))) }
  for (i, t) in p.tiles.enumerate() { tile(t, id: "case tile " + str(i + 1)) }
  let stats = get(p, "stats", d: ())
  if stats.len() == 0 and get(p, "stats_needed", d: false) and D.draft {
    // the numbers row, waiting for its figures
    stats = range(4).map(_ => (figure: "00", label: none))
  }
  if stats.len() > 0 {
    let a = p.area
    let n = stats.len()
    let sx = get(p, "stats_x", d: a.x) * 1mm          // numbers line up with the images
    let sw = a.x * 1mm + a.w * 1mm - sx
    let cw = (sw - G * (n - 1)) / n
    for (i, st) in stats.enumerate() {
      at(sx + i * (cw + G), p.stats_y * 1mm, block(width: cw, {
        if st.label == none {
          num(size: 26pt, weight: 900, fill: rgb("#D9D7D2"), st.figure)
          v(1mm, weak: true)
          needed("number")
        } else {
          num(size: 26pt, weight: 900, fill: red, st.figure)
          v(1mm, weak: true)
          body(size: 8.5pt, weight: 500, st.label)
        }
      }))
    }
  }
  folio(running: none)
}

// Every film on one page: screenshot, title, QR and short link. Empty slots show
// what is still to add (draft editions only).
#let videos(p) = {
  ground("white")
  at(M, case-top.meta, logo("mark", height: 9mm))
  at(M, case-top.title + 6mm, case-title(p.title))
  let y0 = M + 36mm
  let cols = 2
  let cw = (W - 2 * M - G * 2) / cols
  let sw = 64mm
  let sh = sw * 9 / 16
  let rh = sh + 6mm
  for (i, vd) in p.items.enumerate() {
    let x = M + calc.rem(i, cols) * (cw + G * 2)
    let y = y0 + calc.floor(i / cols) * rh
    let shot = if vd.still != none {
      let s = img(vd.still, sw, sh, fit: "cover", id: "video " + str(i + 1), radius: tile-radius)
      if vd.url != none { link(vd.url, { s; place(center + horizon, play-icon(d: 12mm)) }) } else { s }
    } else {
      rect(width: sw, height: sh, fill: rgb("#F2F1EE"), stroke: none, radius: tile-radius,
        align(center + horizon, if D.draft { needed(D.labels.screenshot) }))
    }
    at(x, y, shot)
    at(x + sw + 5mm, y, block(width: cw - sw - 5mm, height: sh, {
      if vd.client != none { label(fill: mid, vd.client); v(1.2mm, weak: true) }
      text(font: sans, size: 12pt, weight: 800, fill: ink, vd.title)
      v(3mm, weak: true)
      if vd.url != none {
        link(vd.url, grid(columns: (17mm, 1fr), column-gutter: 4mm, align: (left + top, left + bottom),
          image(vd.qr, width: 17mm),
          {
            text(font: sans, size: 9pt, weight: 700, fill: red, D.labels.watch + "  →")
            linebreak()
            text(font: sans, size: 7.5pt, weight: 300, fill: ink, vd.short)
          }))
      } else if D.draft { needed(D.labels.link) }
    }))
  }
  folio()
}

// Posters and content: label at the case title position, handwritten caption, mosaic.
#let wall(p) = {
  ground("white")
  at(M, case-top.meta, {
    if get(p, "no") != none { num(size: 7pt, fill: red, p.no); h(3mm) }
    label((get(p, "client"), p.name).filter(x => x != none).join("  /  "))
  })
  if get(p, "caption") != none {
    at(M, case-top.title + 1mm, block(width: W - 2 * M, text(font: sans, size: 20pt, weight: 300, fill: ink, tracking: -0.01em, p.caption)))
  }
  for (i, t) in p.tiles.enumerate() { tile(t, id: "wall tile " + str(i + 1)) }
  folio()
}

// Small identities on one grid page.
#let brands(p) = {
  ground("white")
  at(M, case-top.meta, {
    if get(p, "no") != none { num(size: 7pt, fill: red, p.no); h(3mm) }
    label(D.labels.services + ":  Branding")
  })
  at(M, case-top.title, frame(W - 2 * M, 26mm, case-title(p.name), id: "brands title"))
  for g in p.groups {
    at(g.x * 1mm, p.top * 1mm - 13mm, block(width: g.w * 1mm, {
      text(font: sans, size: 11pt, weight: 800, fill: ink, g.name)
      if g.note != none { linebreak(); label(fill: mid, g.note) }
    }))
    for (i, t) in g.tiles.enumerate() { tile(t, id: g.name + " " + str(i + 1)) }
  }
  folio()
}

// ---- Awards ----------------------------------------------------------------------------
#let awards(p) = {
  ground("black")
  at(M, case-top.meta, logo("mark", variant: "red", height: 9mm))
  at(M, case-top.title + 6mm, display(p.title, size: 30pt, fill: white))
  let y0 = H * 0.36
  let rh = (H - y0 - M - 6mm) / p.items.len()
  for (i, a) in p.items.enumerate() {
    let y = y0 + i * rh
    at(M, y, line(length: W - 2 * M, stroke: 0.5pt + white.transparentize(70%)))
    at(M, y + 4mm, num(size: 22pt, weight: 300, fill: white, a.year))
    at(cx(3), y + 3mm, display(a.name, size: 24pt, fill: white))
    at(cx(9), y + 5mm, block(width: span(3), text(font: sans, size: 13pt,
      weight: if a.win { 800 } else { 400 }, fill: if a.win { red } else { white }, a.result)))
  }
  folio(fill: white)
}

// ---- Showreel ----------------------------------------------------------------------------
#let showreel(p) = {
  ground("black")
  at(M, case-top.meta, label(fill: white, p.title))
  let f = p.film
  at(M, H * 0.3, display(p.watch, size: 40pt, fill: white))
  if f != none and f.url != none {
    at(W - M - 60mm, H * 0.28, link(f.url, play-icon(d: 60mm)))
    at(M, H - M - 30mm, block(width: span(6), film-block(f, fill: white, qr-size: 24mm)))
  } else {
    at(M, H - M - 22mm, needed("showreel link (unlisted YouTube or Vimeo recommended)", fill: white))
  }
  folio(fill: white)
}

// ---- The one handwritten divider -----------------------------------------------------------
#let divider(p) = {
  ground("black")
  at(M, M, logo("lockup", variant: "redwhite", height: 14mm))
  // Script is reserved for the slogan word: section titles stay in the sans display cut.
  at(M, H - M - 40mm, block(width: span(8), display(p.text, size: 72pt, fill: white)))
  at(M, H - M - 52mm, line(length: span(1), stroke: 2pt + red))
  if get(p, "no") != none { at(M, H - M - 60mm, num(size: 9pt, weight: 700, fill: red, p.no)) }
  // what this part holds, in order: a contents line for the reader
  let names = get(p, "names", d: none)
  if names != none and names.len() > 0 {
    at(cx(10), H - M - 52mm, block(width: span(3), {
      for nm in names { text(font: sans, size: 9pt, weight: 500, fill: white, nm); linebreak() }
    }))
  }
  folio(fill: white)
}

// ---- How we work ------------------------------------------------------------------------------
#let howwework(p) = {
  ground("white")
  at(M, case-top.meta, logo("mark", height: 9mm))
  at(M, case-top.title + 6mm, frame(span(6), 26mm, case-title(p.title), id: "hww title"))
  let y = H * 0.38
  let col(n, lab, content) = at(cx(n), y, frame(span(3), H - y - M - 6mm, {
    text(font: sans, size: 7pt, weight: 700, fill: red, lab)
    v(2.5mm, weak: true)
    content
  }, id: "hww " + lab))
  col(0, p.team_label, {
    if p.team_size != none { num(size: 34pt, weight: 900, str(p.team_size)); v(1mm) } else { needed("team size"); v(2mm) }
    if p.roles != none { body(size: 9pt, p.roles.map(r => if type(r) == dictionary { str(r.count) + "  " + r.role } else { r }).join(linebreak())) } else { needed("roles") }
  })
  col(3, p.process_label, {
    if p.process != none {
      for (i, s) in p.process.enumerate() {
        grid(columns: (7mm, 1fr), num(size: 8pt, fill: red, "0" + str(i + 1)), body(size: 9pt, weight: 500, s))
        v(2mm, weak: true)
      }
    } else { needed("the steps we follow") }
  })
  col(6, p.turnaround_label, if p.turnaround != none { body(size: 9pt, p.turnaround) } else { needed("typical turnaround") })
  col(9, p.tz_label, {
    num(size: 34pt, weight: 900, "UTC+8")
    v(1mm)
    text(font: sans, size: 12pt, weight: 700, fill: red, "One hour behind Tokyo")
    v(3mm)
    if p.time_zone != none { body(size: 9pt, p.time_zone) }
  })
  folio()
}

// ---- Clients: one-colour logos, international first --------------------------------------------
#let clients2(p) = {
  ground("white")
  at(M, case-top.meta, logo("mark", height: 9mm))
  at(M, case-top.title + 6mm, case-title(p.title))
  let ncol = 9
  let cw = (W - 2 * M) / ncol
  let ch = 14mm
  let y = H * 0.27
  for g in p.groups {
    at(M, y, label(fill: mid, g.label))
    y += 5mm
    for (i, c) in g.items.enumerate() {
      let x = M + calc.rem(i, ncol) * cw
      let yy = y + calc.floor(i / ncol) * ch
      let cell = if "logo" in c {
        // Optical sizing: equal visual weight, not equal box. Weight ~ area x ink
        // density, damped (perception is sublinear), so heavy solid logos shrink
        // and thin wordmarks grow. Very wide or tall logos are capped by the cell.
        let r = c.logo.w / c.logo.h
        let d = calc.max(c.logo.at("density", default: 0.35), 0.08)
        let area = 120.0 * calc.pow(0.35 / d, 0.55)
        let lh = calc.sqrt(area / r)
        let lh = calc.min(lh, ch / 1mm * 0.66, cw / 1mm * 0.8 / r)
        let lw = lh * r
        image(c.logo.src, width: lw * 1mm, height: lh * 1mm)
      } else {
        text(font: sans, size: 10pt, weight: 800, fill: ink, c.name)
      }
      at(x, yy, box(width: cw, height: ch, align(center + horizon, cell)))
    }
    y += calc.ceil(g.items.len() / ncol) * ch + 5mm
  }
  folio()
}

// ---- Contact: final page ----------------------------------------------------------------------------
#let contact2(p) = {
  ground("red")
  at(M, M, logo("lockup", variant: "white", height: 14mm))
  at(M, H * 0.3, display(p.title, size: 44pt, fill: white))
  if get(p, "slogan") != none {
    at(cx(6), H * 0.3 - 6mm, block(width: span(6), accented(p.slogan, get(p, "accent"), size: 30pt, fill: white)))
  }
  let n = p.lines.len()
  at(M, H * 0.66, block(width: W - 2 * M, grid(columns: (1fr,) * n, column-gutter: G,
    ..p.lines.map(l => {
      label(fill: white, l.label); v(1.5mm)
      if l.value != none {
        let v = text(font: sans, size: 13pt, weight: 600, fill: white, l.value)
        if l.label == "Email" { link("mailto:" + l.value, v) }
        else if l.label == "Web" { link("https://" + l.value, v) }
        else { v }
      } else { needed(lower(l.label), fill: white) }
    }))))
  if get(p, "city") != none { at(M, H - M - 4mm, label(fill: white, p.city)) }
  folio(fill: white)
}

// ---- Draft only: everything still missing, by page -------------------------------------------------
#let openitems(p) = {
  ground("white")
  at(M, case-top.meta, label(fill: red, D.labels.draft))
  at(M, case-top.title, display(p.title, size: 24pt))
  let cw = (W - 2 * M - 2 * 6mm) / 3
  for (k, col) in p.columns.enumerate() {
    at(M + k * (cw + 6mm), M + 22mm, frame(cw, H - 2 * M - 28mm, {
      for g in col {
        block(breakable: false, {
          text(font: sans, size: 7.5pt, weight: 700, fill: ink)[p#g.page  #g.what]
          v(1mm, weak: true)
          for it in g.items { text(font: sans, size: 7pt, weight: 300, fill: ink)[• #it]; linebreak() }
        })
        v(2.5mm, weak: true)
      }
    }, id: "open items " + str(k + 1)))
  }
  folio()
}

#let LAYOUTS = LAYOUTS + (
  case: case, videos: videos, wall: wall, brands: brands, awards: awards, showreel: showreel, divider: divider,
  howwework: howwework, clients: clients2, contact: contact2, openitems: openitems,
)
