// Direction B: Index
// The portfolio as a catalogue raisonne. Every page carries a running data
// head; works are numbered; metadata lives in hairline tables; numerals use
// the Sharp voice of Geologica. Precise, archival, information-designed.
#import "common.typ": *

#set page(width: W, height: H, margin: 0mm, fill: white)
#set text(font: sans, fill: ink, size: 8pt, weight: 400)
#set par(leading: 0.6em)

#let num(t, size: 8pt, weight: 500) = text(font: sharp, size: size, weight: weight, number-type: "lining", number-width: "tabular")[#t]
#let small(t) = text(size: 6.5pt, weight: 500, fill: mid)[#t]
#let TOP = M + 12mm

#let head(no: none, title: none, cat: none, folio: none) = {
  at(M, M, block(width: W - 2 * M, {
    grid(columns: (span(3) + G, span(1) + G, span(4) + G, span(2) + G, span(2)),
      small[BrandOn Creative House],
      if no != none { num(size: 6.5pt)[No. #no] },
      if title != none { small(title) },
      if cat != none { small(cat) },
      align(right, num(size: 6.5pt)[#folio]))
    v(2mm)
    line(length: 100%, stroke: 0.4pt + ink)
  }))
}

#let table-rows(rows, w, kw: span(1) + G) = block(width: w, {
  line(length: 100%, stroke: 0.4pt + ink)
  for (k, val) in rows {
    v(1.6mm)
    grid(columns: (kw, 1fr), small(k), val)
    v(1.6mm)
    line(length: 100%, stroke: 0.3pt + rule)
  }
})

// 1 Cover: the index ------------------------------------------------------
#head(folio: "Edition 2026.1")
#at(M, TOP, rect(width: span(2), height: 10mm, stroke: (paint: rule, dash: "dashed", thickness: 0.6pt),
  align(center + horizon, text(size: 6pt, fill: mid)[Logo, from brandbook])))
#at(M, H - M - 52mm, block(width: span(5), height: 52mm, align(bottom, stack(spacing: 3mm,
  text(size: 13pt, weight: 500)[Selected work],
  num(size: 92pt, weight: 800)[#set par(leading: 0em); Index],
))))
#at(cx(6), TOP, block(width: span(6), {
  line(length: 100%, stroke: 0.4pt + ink)
  for i in range(1, 13) {
    v(1.9mm)
    grid(columns: (span(1) + G, span(3) + G, span(1) + G, 1fr),
      num[#("00" + str(i)).slice(-3)], [Project title], small[Category], align(right, num[#(4 + i * 4)]))
    v(1.9mm)
    line(length: 100%, stroke: 0.3pt + rule)
  }
}))
#sample-note[Direction B: Index. Sample composition, placeholder content.]
#pagebreak()

// 2 Project opener ------------------------------------------------------------
#head(no: "004", title: "Project title", cat: "Branding", folio: "24")
#at(M, TOP + 2mm, num(size: 120pt, weight: 200)[004])
#at(M, 92mm, block(width: span(5), {
  text(size: 22pt, weight: 500, tracking: -0.01em)[#set par(leading: 0.35em); Project title, \ up to two lines]
  v(6mm)
  table-rows((
    ("Client", "Client name"),
    ("Year", num[Year]),
    ("Category", "Branding"),
    ("Services", "Strategy, identity, art direction"),
    ("Credits", "Team names"),
  ), span(5))
}))
#at(cx(6), TOP, ph("port-a", span(6), H - TOP - M))
#sample-note[Direction B: Index. Project opener: number, title and a hairline data table beside one framed image.]
#pagebreak()

// 3 Figure grid --------------------------------------------------------------
#head(no: "004", title: "Project title", cat: "Branding", folio: "25")
#let fig(n, x, y, w, h, img) = {
  at(x, y, ph(img, w, h))
  at(x, y + h + 1.5mm, num(size: 6pt)[Fig. 4.#n])
}
#let RH = (H - TOP - M - 2 * 6mm) / 2
#fig(1, M, TOP, span(6), 2 * RH + 6mm, "tall")
#fig(2, cx(6), TOP, span(3), RH, "sq-a")
#fig(3, cx(9), TOP, span(3), RH, "sq-b")
#fig(4, cx(6), TOP + RH + 6mm, span(3), RH, "land-a")
#fig(5, cx(9), TOP + RH + 6mm, span(3), RH, "port-b")
#sample-note[Direction B: Index. Strict modular figure grid, every image numbered.]
#pagebreak()

// 4 Clients (Mongolian labels) -----------------------------------------------
#head(title: "Харилцагчид", folio: "48")
#at(M, TOP, block(width: span(3))[
  #text(size: 22pt, weight: 500)[Харилцагчид]
  #v(3mm)
  #text(size: 8pt, fill: mid)[Бидэнтэй хамтран ажилласан байгууллагууд. Жагсаалтыг баталсан мэдээллээс автоматаар бүрдүүлнэ.]
])
#for c in range(3) {
  at(cx(3 + c * 3), TOP, block(width: span(3), {
    line(length: 100%, stroke: 0.4pt + ink)
    for r in range(10) {
      v(2.2mm)
      grid(columns: (8mm, 1fr), num(size: 6.5pt)[#(c * 10 + r + 1)], [Үйлчлүүлэгчийн нэр])
      v(2.2mm)
      line(length: 100%, stroke: 0.3pt + rule)
    }
  }))
}
#sample-note[Direction B: Index. Client list as a table, generated from the library. Sample copy.]
