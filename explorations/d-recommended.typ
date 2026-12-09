// Direction D: Recommended. Horizon structure, brandbook voice.
// Structure from A: one horizon at the golden section (the brandbook builds its
// mark on the golden ratio). Type voice from the brandbook: Black against
// ExtraLight. Data discipline from B: numbered works, hairline tables, Sharp
// numerals. Moments from C: full red fields and full-bleed image breaks.
#import "common.typ": *

#let HZ = 124mm
#set page(width: W, height: H, margin: 0mm, fill: paper)
#set text(font: sans, fill: ink, size: 8.5pt, weight: 300)
#set par(leading: 0.62em)

#let num(t, size: 8pt, weight: 500, fill: ink) = text(font: sharp, size: size, weight: weight,
  fill: fill, number-type: "lining", number-width: "tabular")[#t]
#let label(t, fill: mid) = text(size: 6.5pt, weight: 500, fill: fill)[#t]
#let hzline(stroke: 0.4pt + ink) = at(0mm, HZ, line(length: W, stroke: stroke))
#let folio(n, fill: ink) = at(cx(11), H - 8.5mm, box(width: span(1), align(right, num(size: 6.5pt, fill: fill)[#n])))

#let table-rows(rows, w) = block(width: w, {
  for (k, val) in rows {
    grid(columns: (span(1) + G, 1fr), label(k), text(weight: 400)[#val])
    v(1.6mm)
    line(length: 100%, stroke: 0.3pt + rule)
    v(1.6mm)
  }
})

// 1 Cover ---------------------------------------------------------------------
#at(M, M, logo("logotype", variant: "black", height: 6.5mm))
#at(W - M - 96mm, HZ - 96mm, logo("mark", height: 96mm))
#hzline()
#at(M, HZ + 6mm, text(size: 34pt, tracking: -0.02em)[#text(weight: 900)[Portfolio] #text(weight: 200)[2026]])
#at(cx(8), HZ + 6mm, block(width: span(2))[#label[Edition] \ Full credentials])
#at(cx(10), HZ + 6mm, block(width: span(2))[#label[Web] \ brand-on.mn])
#sample-note[Direction D: Recommended. Cover: the mark rises on the horizon.]
#pagebreak()

// 2 Introduction on red ---------------------------------------------------------
#at(0mm, 0mm, rect(width: W, height: H, fill: red))
#at(M, M, logo("mark", variant: "white", height: 12mm))
#at(M, HZ - 70mm, block(width: span(9), height: 66mm, align(bottom,
  text(size: 54pt, weight: 900, fill: white, tracking: -0.03em)[
    #set par(leading: 0.24em)
    Creativity thrives \ only in freedom.])))
#hzline(stroke: 0.5pt + white)
#at(M, HZ + 4mm, label(fill: white)[About])
#set text(fill: white)
#at(cx(4), HZ + 4mm, block(width: span(4), text(size: 9.5pt, weight: 300)[
  BrandOn Creative House is a creative agency founded in 2019 by three friends who wanted to create and distribute beautiful things without being confined by traditional work hours. The agency operates with an emphasis on freedom, allowing its team to work flexibly while focusing on delivering high-quality results.]))
#at(cx(8), HZ + 4mm, block(width: span(4), text(size: 9.5pt, weight: 300)[
  As of 2025, BrandOn Creative House has grown into an 8-person team, attracting the right talent and clients through its philosophy of creativity without force. The agency values beautiful execution and works with brands that align with its vision of quality and innovation.]))
#folio("02", fill: white)
#set text(fill: ink)
#pagebreak()

// 3 Project opener ----------------------------------------------------------------
#at(cx(4), M, ph("land-a", span(8), HZ - M))
#at(M, M, num(size: 9pt, weight: 700, fill: red)[004])
#at(M, M + 6mm, block(width: span(3), text(size: 8pt, fill: mid)[Brand identity]))
#hzline()
#at(M, HZ + 7mm, block(width: span(7), text(size: 32pt, weight: 900, tracking: -0.025em)[
  #set par(leading: 0.26em); Project title set in Black, \ two lines at most]))
#at(M, HZ + 37mm, block(width: span(6), text(size: 10pt, weight: 200)[
  A one or two sentence summary of the project in ExtraLight. Written from approved project information only.]))
#at(cx(8), HZ + 7mm, table-rows((
  ("Client", "Client name"),
  ("Year", num(weight: 400)[Year]),
  ("Services", "Strategy, identity"),
  ("Credits", "Team names"),
), span(4)))
#folio("24")
#sample-note[Direction D: Recommended. Project opener: Black title, ExtraLight summary, hairline data table.]
#pagebreak()

// 4 Image sequence on the horizon ---------------------------------------------------
#at(cx(1), HZ - 76mm, ph("port-a", span(3), 76mm))
#at(cx(5), HZ - 100mm, ph("land-b", span(7), 100mm))
#hzline()
#at(cx(1), HZ + 3mm, block(width: span(3), text(size: 7pt)[#num(size: 6.5pt)[4.1] \ Caption for the first image.]))
#at(cx(5), HZ + 3mm, block(width: span(4), text(size: 7pt)[#num(size: 6.5pt)[4.2] \ Caption for the second image.]))
#at(cx(5), HZ + 22mm, block(width: span(5), text(size: 12pt, weight: 200)[
  #set par(leading: 0.5em)
  When the work needs words, a short passage sits under the horizon. Most image pages carry none.]))
#folio("25")
#sample-note[Direction D: Recommended. Images of different sizes share one baseline: the horizon.]
#pagebreak()

// 5 Full-bleed break ------------------------------------------------------------------
#at(0mm, 0mm, ph("wide", W, H))
#at(M, H - 8.5mm, num(size: 6.5pt, fill: white)[4.3])
#at(M + 8mm, H - 8.5mm, text(size: 6.5pt, weight: 400, fill: white)[Full-bleed image as a deliberate break in the rhythm.])
#folio("26", fill: white)
#pagebreak()

// 6 Clients (Mongolian) ------------------------------------------------------------------
#at(M, HZ - 40mm, block(width: span(8), height: 36mm, align(bottom, {
  text(size: 34pt, weight: 900, tracking: -0.02em)[Харилцагчид]
  linebreak()
  text(size: 34pt, weight: 200, tracking: -0.02em)[Хамтран ажилласан]
})))
#hzline()
#for c in range(4) {
  at(cx(c * 3), HZ + 4mm, block(width: span(3), {
    for r in range(5) {
      grid(columns: (7mm, 1fr), num(size: 6.5pt, fill: mid)[#(c * 5 + r + 1)], [Үйлчлүүлэгчийн нэр])
      v(1.4mm)
      line(length: 100%, stroke: 0.3pt + rule)
      v(1.4mm)
    }
  }))
}
#folio("48")
#sample-note[Direction D: Recommended. Client list from the library, Mongolian labels. Sample copy.]
