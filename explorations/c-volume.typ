// Direction C: Volume
// Campaign energy. Black grounds, full-bleed images, Geologica at poster
// scale (Black weight, tight tracking) cropped by the page edge. Few words,
// very large. The brand accent colour, once known, becomes the one colour field.
#import "common.typ": *

#set page(width: W, height: H, margin: 0mm, fill: ink)
#set text(font: sans, fill: white, size: 8pt, weight: 400)
#set par(leading: 0.6em)

#let small(t, fill: white) = text(size: 6.5pt, weight: 600, tracking: 0.02em, fill: fill)[#t]

// 1 Cover -------------------------------------------------------------------
#at(M, M, rect(width: span(2), height: 10mm, stroke: (paint: white.transparentize(50%), dash: "dashed", thickness: 0.6pt),
  align(center + horizon, text(size: 6pt, fill: white.transparentize(30%))[Logo, from brandbook])))
#at(cx(8), M, block(width: span(2), small[Portfolio \ Edition 2026]))
#at(cx(10), M, block(width: span(2), small[Creative House \ Улаанбаатар]))
#place(bottom + left, dx: -3mm, dy: -18mm, text(size: 206pt, weight: 900, tracking: -0.05em)[BrandOn])
#pagebreak()

// 2 Project opener: full bleed ------------------------------------------------
#at(0mm, 0mm, ph("land-b", W, H))
#at(M, M, block(width: span(3), small[Client name \ Branding, Year]))
#at(cx(11), M, box(width: span(1), align(right, text(font: sharp, size: 9pt, weight: 700)[04])))
#at(M, H - M - 52mm, block(width: span(10), height: 52mm, align(bottom,
  text(size: 64pt, weight: 900, tracking: -0.035em)[#set par(leading: 0.22em); Project title \ set very large])))
#sample-note(fill: white.transparentize(40%))[Direction C: Volume. Full-bleed opener, title over the image.]
#pagebreak()

// 3 Asymmetric split -----------------------------------------------------------
#at(0mm, 0mm, ph("port-b", cx(7) - G / 2, H))
#at(cx(7) + 2mm, M - 6mm, text(font: sharp, size: 150pt, weight: 900, tracking: -0.04em)[04])
#at(cx(7) + 2mm, 112mm, block(width: span(4), {
  text(size: 13pt, weight: 500)[#set par(leading: 0.45em); A short, confident paragraph about the idea. Two or three sentences, never more.]
  v(8mm)
  grid(columns: (span(2) + G, span(2)), row-gutter: 3mm,
    small(fill: white.transparentize(45%))[Client], small(fill: white.transparentize(45%))[Services],
    [Client name], [Identity, campaign],
  )
}))
#sample-note(fill: white.transparentize(40%))[Direction C: Volume. Asymmetric split: image against a black panel.]
#pagebreak()

// 4 Statement (Mongolian) --------------------------------------------------------
#set page(fill: paper)
#set text(fill: ink)
#at(M, M, small(fill: ink)[Бидний тухай])
#at(M, 30mm, block(width: W - 2 * M, text(size: 54pt, weight: 900, tracking: -0.03em)[
  #set par(leading: 0.26em)
  Энд агентлагийн үзэл баримтлалыг илэрхийлсэн гол өгүүлбэр байрлана.]))
#at(cx(8), 150mm, block(width: span(4), text(size: 8.5pt)[
  Энэ хэсэгт BrandOn Creative House-ийн түүх, ажлын арга барил, багийн тухай товч танилцуулга орно. Текстийг та баталсны дараа л портфолиод оруулна.]))
#sample-note[Direction C: Volume. Statement page in Mongolian. Sample copy, not final text.]
