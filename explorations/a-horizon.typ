// Direction A: Horizon
// One fixed horizon line on every page, at the golden section (124 mm).
// Images stand on the horizon; text hangs from it. Quiet, light weights,
// generous paper. Inspired by the long horizontal line of the steppe.
#import "common.typ": *

#let HZ = 124mm
#set page(width: W, height: H, margin: 0mm, fill: paper)
#set text(font: sans, fill: ink, size: 8.5pt, weight: 300)
#set par(leading: 0.62em)

#let hzline(folio: none, section: none) = {
  at(0mm, HZ, line(length: W, stroke: 0.4pt + ink))
  if section != none { at(M, HZ + 3mm, text(size: 6.5pt, weight: 500, tracking: 0.02em)[#section]) }
  if folio != none {
    at(cx(11), H - 8.5mm, box(width: span(1), align(right,
      text(font: sharp, size: 6.5pt, weight: 500, number-type: "lining")[#folio])))
  }
}
#let label(t) = text(size: 6.5pt, weight: 500, fill: mid)[#t]
#let meta(k, val) = { label(k); linebreak(); text(size: 8pt, weight: 400)[#val]; v(2.2mm) }

// 1 Cover --------------------------------------------------------------
#at(M, M, rect(width: span(2), height: 10mm, stroke: (paint: rule, dash: "dashed", thickness: 0.6pt),
  align(center + horizon, text(size: 6pt, fill: mid)[Logo, from brandbook])))
#at(M, HZ - 48mm, block(width: span(10), height: 46mm, align(bottom,
  text(size: 64pt, weight: 200, tracking: -0.02em, )[#set par(leading: 0.28em); BrandOn \ Creative House])))
#hzline()
#at(M, HZ + 3mm, block(width: span(3))[#label[Edition] \ Portfolio, full credentials])
#at(cx(4), HZ + 3mm, block(width: span(3))[#label[Студи] \ Улаанбаатар, Монгол Улс])
#at(cx(8), HZ + 3mm, block(width: span(4))[#label[Contents] \ Introduction, Capabilities, Selected work, Clients, Contact])
#sample-note[Direction A: Horizon. Sample composition, placeholder content.]
#pagebreak()

// 2 Project opener -------------------------------------------------------
#at(cx(4), M, ph("land-a", span(8), HZ - M))
#at(M, M, text(font: sharp, size: 9pt, weight: 500)[03])
#at(M, M + 6mm, block(width: span(3), text(size: 8pt, fill: mid)[Brand identity]))
#hzline(folio: "24", section: none)
#at(M, HZ + 8mm, block(width: span(7), text(size: 38pt, weight: 300, tracking: -0.015em)[
  #set par(leading: 0.3em); Project title set large, \ two lines at most]))
#at(cx(8), HZ + 8mm, block(width: span(2))[
  #meta("Client", "Client name")
  #meta("Year", "Year")
  #meta("Category", "Branding")])
#at(cx(10), HZ + 8mm, block(width: span(2))[
  #meta("Services", [Strategy \ Identity \ Art direction])
  #meta("Credits", "Team names")])
#sample-note[Direction A: Horizon. Project opener: image stands on the horizon, title and metadata hang below it.]
#pagebreak()

// 3 Image sequence -------------------------------------------------------
#at(cx(1), HZ - 76mm, ph("port-a", span(3), 76mm))
#at(cx(5), HZ - 100mm, ph("land-b", span(7), 100mm))
#hzline(folio: "25", section: none)
#at(cx(1), HZ + 3mm, block(width: span(3), text(size: 7pt)[#label[01] \ Caption for the first image, one or two lines.]))
#at(cx(5), HZ + 3mm, block(width: span(4), text(size: 7pt)[#label[02] \ Caption for the second image.]))
#at(cx(5), HZ + 22mm, block(width: span(5), text(size: 11pt, weight: 300)[
  #set par(leading: 0.5em)
  A short passage of project narrative sits under the horizon when the work needs words. Most image pages carry none.]))
#sample-note[Direction A: Horizon. Images of different sizes share one baseline: the horizon.]
#pagebreak()

// 4 Statement / introduction (Mongolian) -----------------------------------
#at(M, M, label[Танилцуулга])
#at(M, HZ - 66mm, block(width: span(10), height: 62mm, align(bottom,
  text(size: 34pt, weight: 300, tracking: -0.01em)[
    #set par(leading: 0.36em)
    Энд агентлагийн үзэл баримтлалыг илэрхийлсэн гол өгүүлбэр байрлана. Өнгө, үзэмж, үнэ цэнэ.])))
#hzline(folio: "03", section: none)
#at(cx(4), HZ + 3mm, block(width: span(4))[
  Энэ хэсэгт BrandOn Creative House-ийн түүх, ажлын арга барил, багийн тухай товч танилцуулга орно. Текстийг та баталсны дараа л портфолиод оруулна.])
#at(cx(8), HZ + 3mm, block(width: span(4))[
  Монгол, англи хэлээр зэрэг гаргах боломжтой. Үсгийн хэв Geologica нь Өө, Үү зэрэг монгол кирилл үсгийг бүрэн дэмждэг.])
#sample-note[Direction A: Horizon. Editorial text page in Mongolian. Sample copy, not final text.]
