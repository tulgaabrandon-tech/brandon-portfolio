// BrandOn portfolio: shared design system (Volume direction).
// Reads design tokens and the build data. No content lives here.

#let T = yaml("/design/tokens.yaml")
#let D = json(sys.inputs.at("data", default: "/build/demo/data.json"))
#let F = D.format

// ---- Colour --------------------------------------------------------------
#let red = rgb(T.colour.red)
#let ink = rgb(T.colour.ink)
#let grey = rgb(T.colour.grey)
#let mid = rgb(T.colour.mid)
#let rule = rgb(T.colour.rule)
#let white = rgb(T.colour.white)
#let grounds = (red: red, black: ink, white: white)
#let on(ground) = if ground == "white" { ink } else { white }

// ---- Geometry: trim box, bleed, 12-column grid -----------------------------
#let W = F.width_mm * 1mm
#let H = F.height_mm * 1mm
#let B = F.bleed_mm * 1mm
#let M = F.margin_mm * 1mm
#let G = F.gutter_mm * 1mm
#let NC = F.columns
#let COLW = (W - 2 * M - (NC - 1) * G) / NC
#let cx(n) = M + n * (COLW + G)
#let span(n) = n * COLW + (n - 1) * G
// size relative to page height, so other formats scale
#let rel(f) = H * f

// Place in trim coordinates (the bleed offset is added here).
#let at(x, y, body) = place(top + left, dx: B + x, dy: B + y, body)
// A rectangle that runs into the bleed when it touches a trim edge.
#let bleed-box(x, y, w, h) = {
  let x0 = if x <= 0mm { -B } else { x }
  let y0 = if y <= 0mm { -B } else { y }
  let x1 = if x + w >= W { W + B } else { x + w }
  let y1 = if y + h >= H { H + B } else { y + h }
  (x0, y0, x1 - x0, y1 - y0)
}

// ---- Type ---------------------------------------------------------------------
// A fallback family fills characters a face lacks (trial fonts are basic Latin).
#let with-fallback(f) = { let fb = D.type.at("fallback", default: none); if fb == none or fb == f { f } else { (f, fb) } }
#let sans = with-fallback(D.type.family)
#let sharp = with-fallback(D.type.sharp)
// "\n" in a text field is a deliberate line break.
#let lines(t) = if type(t) == str { t.split("\n").join(linebreak()) } else { t }
#let display(t, size: 60pt, fill: ink, weight: 900, leading: 0.24em) = text(
  font: sans, size: size, weight: weight, fill: fill, tracking: -0.03em)[#set par(leading: leading); #lines(t)]
#let body(t, size: 9.5pt, fill: ink, weight: 300) = text(
  font: sans, size: size, weight: weight, fill: fill)[#set par(leading: 0.6em, spacing: 1.1em); #t]
// paragraphs from a list of strings
#let paras(list) = list.map(x => [#x]).join(parbreak())
#let label(t, fill: ink) = text(font: sans, size: 7pt, weight: 600, tracking: 0.02em, fill: fill, t)
#let num(t, size: 8pt, weight: 700, fill: ink) = text(font: sharp, size: size, weight: weight,
  fill: fill, number-type: "lining", number-width: "tabular", t)

// ---- QA instrumentation ----------------------------------------------------------
// Every image and text frame leaves a <qa> record; engine/qa.py reads them.
#let qa(rec) = context [#metadata(rec + (page: here().page())) <qa>]

// Text frame that reports overflow instead of silently running past its box.
#let frame(w, h, content, id: "text") = context {
  let need = measure(block(width: w, content)).height
  if need > h + 0.5pt {
    qa((kind: "overflow", id: id, need_mm: need / 1mm, have_mm: h / 1mm))
  }
  block(width: w, height: h, content)
}

// Image in a frame. fit: cover (fills, may crop) | contain (whole image).
// Bento cells: one small corner radius on every image tile.
#let tile-radius = 2.5mm
#let img(im, w, h, fit: "cover", id: "image", radius: 0pt) = {
  qa((kind: "image", id: id, src: im.src, px_w: im.w, px_h: im.h,
      frame_w_mm: w / 1mm, frame_h_mm: h / 1mm, fit: fit))
  box(width: w, height: h, clip: true, radius: radius, {
    image(im.src, width: w, height: h, fit: fit)
    if im.at("placeholder", default: false) {
      place(top + right, dx: -7mm, dy: 7mm, text(font: sans, size: 5.5pt, weight: 600,
        fill: white.transparentize(25%), tracking: 0.04em)[PLACEHOLDER IMAGE])
    }
  })
}
// Image placed on the trim grid, extended into the bleed at trim edges.
#let img-at(im, x, y, w, h, fit: "cover", id: "image") = {
  let (bx, by, bw, bh) = bleed-box(x, y, w, h)
  at(bx, by, img(im, bw, bh, fit: fit, id: id))
}

#let ground(name) = at(-B, -B, rect(width: W + 2 * B, height: H + 2 * B, fill: grounds.at(name)))

// ---- Brand artwork ------------------------------------------------------------------
// kind: mark | logotype | lockup; variant: original | white | black | red
#let logo(kind, variant: "original", height: 8mm) = image(
  "/brand/logo/" + kind + "-" + variant + ".svg", height: height)

// ---- Running elements ----------------------------------------------------------------
#let folio(fill: ink, running: none) = context {
  if D.numbering {
    let n = counter(page).get().first()
    at(W - M - 20mm, H - 8.5mm, box(width: 20mm, align(right, num(size: 6.5pt, weight: 600, fill: fill, str(n)))))
  }
  if running != none {
    at(M, H - 8.5mm, label(fill: fill, running))
  }
}

// ---- Script accent (Mrs Saint Delafield) -------------------------------------
// For notes, captions and the one divider. Latin only: never set Mongolian in it.
#let handf = with-fallback(D.type.hand)
// hand_scale (per type set) keeps script sizes comparable between script faces.
#let hand(t, size: 14pt, fill: red) = text(font: handf, size: size * D.type.at("hand_scale", default: 1.0),
  spacing: D.type.at("hand_spacing", default: 1.0) * 100%, fill: fill)[#set par(leading: 0.3em); #lines(t)]

// ---- Draft markers ---------------------------------------------------------------
// A missing fact. Visible in draft editions; QA fails a final edition that has any.
#let needed(what, w: auto, fill: red) = {
  qa((kind: "needed", what: what))
  box(width: w, stroke: 0.6pt + fill, inset: (x: 2.2mm, y: 1.8mm), radius: 0pt,
    text(font: sans, size: 7pt, weight: 600, fill: fill)[#upper(D.labels.needed): #what])
}

// ---- Film elements ----------------------------------------------------------------
#let play-icon(d: 14mm) = box(width: d, height: d, {
  circle(radius: d / 2, fill: white.transparentize(8%))
  place(top + left, dx: d * 0.4, dy: d * 0.3,
    polygon(fill: red, (0mm, 0mm), (d * 0.34, d * 0.2), (0mm, d * 0.4)))
})

// Tile from the planner: {image, x, y, w, h, link?}
#let tile(t, id: "tile", fit: "cover") = {
  let body = {
    img(t.image, t.w * 1mm, t.h * 1mm, fit: fit, id: id, radius: tile-radius)
    if t.at("link", default: none) != none {
      place(center + horizon, play-icon(d: calc.min(t.w, t.h) * 0.22mm))
    }
  }
  let content = if t.at("link", default: none) != none { link(t.link, body) } else { body }
  at(t.x * 1mm, t.y * 1mm, content)
}

// QR + handwritten call + short URL. film: {title, url, short, qr} (url may be none)
#let film-block(f, w: 80mm, fill: ink, qr-size: 17mm) = {
  if f == none { return }
  if f.url == none {
    needed((f.title + " link"), fill: if fill == ink { red } else { white })
    return
  }
  link(f.url, grid(columns: (qr-size, 1fr), column-gutter: 4mm, align: (left + top, left + horizon),
    image(f.qr, width: qr-size),
    {
      let c = if fill == ink { red } else { white }
      text(font: sans, size: 9pt, weight: 700, fill: c, D.labels.watch + "  →")
      v(1mm)
      text(font: sans, size: 7pt, weight: 600, fill: fill, f.title)
      linebreak()
      text(font: sans, size: 7pt, weight: 300, fill: fill, f.short)
    }))
}

#let draft-mark(fill: red) = if D.at("draft", default: false) {
  at(W / 2 - 15mm, H - 8.5mm, box(width: 30mm, align(center,
    text(font: sans, size: 6.5pt, weight: 700, tracking: 0.12em, fill: fill, D.labels.draft))))
}

// Folio with the draft mark added in draft editions.
#let folio-base = folio
#let folio(fill: ink, running: none) = { folio-base(fill: fill, running: running); draft-mark(fill: if fill == ink { red } else { fill }) }

// Display line with one word in the script face (the slogan: "Your partner in *Creativity*").
// The script word sits on the same baseline; scaled up so its x-height reads with the sans.
#let accented(t, accent, size: 40pt, fill: ink, scale: 1.2) = {
  if accent == none or not t.contains(accent) { return display(t, size: size, fill: fill) }
  let parts = t.split(accent)
  text(font: sans, size: size, weight: 900, fill: fill, tracking: -0.03em)[
    #set par(leading: if parts.at(0).ends-with("\n") { 1.1em } else { 0.3em })
    #lines(parts.at(0))#text(font: handf, weight: 400, tracking: 0em, size: size * scale,
      spacing: D.type.at("hand_spacing", default: 1.0) * 100%, accent)#lines(parts.slice(1).join(accent))]
}
