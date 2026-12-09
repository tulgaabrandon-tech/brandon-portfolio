// BrandOn portfolio: document entry point.
// engine/build.py writes build/<edition>/data.json and compiles this file with
// sys.inputs.data pointing at it. One page record = one page.

#import "lib.typ": *
#import "layouts.typ": LAYOUTS

#set document(title: D.at("title", default: "BrandOn Creative House"), author: "BrandOn Creative House")
#set page(width: W + 2 * B, height: H + 2 * B, margin: 0mm, fill: white)
#set text(font: sans, lang: D.at("lang", default: "en"), hyphenate: false)

#for (i, p) in D.pages.enumerate() {
  if i > 0 { pagebreak() }
  let f = LAYOUTS.at(p.layout, default: none)
  if f == none { panic("unknown layout: " + p.layout) }
  f(p)
}
