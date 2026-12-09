// Shared kit for the Phase 2 art-direction samples.
// Page: 300 x 200 mm (3:2). 12 columns, 12 mm margins, 4 mm gutters.
// Colours mirror design/tokens.yaml (from the brandbook, see brand/BRAND.md).

#let W = 300mm
#let H = 200mm
#let M = 12mm
#let G = 4mm
#let COLW = (W - 2 * M - 11 * G) / 12

// x position of column n (0-based), width of a span of n columns
#let cx(n) = M + n * (COLW + G)
#let span(n) = n * COLW + (n - 1) * G

#let ink = rgb("#111111")
#let paper = rgb("#FFFFFF")
#let red = rgb("#DA1F34")
#let grey = rgb("#414042")
#let white = rgb("#FFFFFF")
#let mid = rgb("#6E6C68")
#let rule = rgb("#CFCCC6")

#let sans = "Geologica"
#let sharp = "Geologica Sharp"

#let ph-dir = "placeholders/"

// Placeholder image, cover-fit into a frame, with a small honest label.
#let ph(name, w, h, label: true, dark: false) = box(width: w, height: h, clip: true, {
  image(ph-dir + name + ".jpg", width: w, height: h, fit: "cover")
  if label {
    place(top + right, dx: -2.5mm, dy: 2.5mm,
      text(font: sans, size: 5.5pt, weight: 500, fill: white.transparentize(30%),
        tracking: 0.04em)[PLACEHOLDER IMAGE])
  }
})

// Absolute placement shorthand: everything is laid on the grid explicitly.
#let at(x, y, body) = place(top + left, dx: x, dy: y, body)

#let sample-note(t, fill: mid) = at(M, H - 7mm,
  text(font: sans, size: 5.5pt, fill: fill, tracking: 0.03em)[#t])

// Official artwork extracted from the brandbook. kind: mark | logotype | lockup
// variant: original | white | black | red
#let logo(kind, variant: "original", height: 8mm) = image(
  "../brand/logo/" + kind + "-" + variant + ".svg", height: height)
