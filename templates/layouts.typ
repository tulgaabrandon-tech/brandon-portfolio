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
  at(M, M + rel(0.06), block(width: span(4), label(fill: white, meta.join(linebreak()))))
  if get(p, "prepared_for") != none {
    at(M, M + rel(0.16), block(width: span(4), {
      label(fill: white)[Prepared for]
      linebreak()
      text(font: sans, size: 13pt, weight: 700, fill: white, p.prepared_for)
    }))
  }
  if get(p, "slogan") != none {
    let h = rel(0.42)
    at(M, H - M - h, frame(span(6), h, align(bottom,
      display(p.slogan, size: rel(0.088), fill: white)), id: "cover slogan"))
  }
}

// ---- Intro: agency name in Black, about text in light (brandbook p9) ----------------
#let intro(p) = {
  ground("white")
  at(M, M, logo("mark", height: rel(0.09)))
  let h = rel(0.42)
  at(M, H - M - h, frame(span(6), h, align(bottom, display(p.headline, size: rel(0.09))), id: "intro headline"))
  if get(p, "body") != none {
    at(cx(7), M, frame(span(5), H - 2 * M - 6mm,
      body(size: 15pt, weight: 200, paras(p.body)), id: "intro body"))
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
    at(M, H / 2 + rel(0.1), block(width: W - 2 * M, align(center,
      text(font: sans, size: 14pt, weight: 700, fill: white, p.slogan))))
  }
}

#let LAYOUTS = (
  cover: cover, intro: intro, capabilities: capabilities, section: section,
  opener: opener, info: info, full: full, pair: pair, trio: trio, row: row,
  framed: framed, text: textpage, clients: clients, contact: contact, closing: closing,
)
