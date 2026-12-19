// SPDX-License-Identifier: Apache-2.0
// Extracts a PDF's document attributes, outline, page text and text layout with
// macOS PDFKit, and writes them as one JSON file for pdf_to_markdown.py.
//
// For every page the layout lists its visual text lines in PDFKit's reading
// order. Each line carries its font size, bounding box and "segments": runs of
// text separated by a wide horizontal gap, such as table cells that share a
// baseline. Link annotations are listed with their target URLs and boxes.
//
// Usage: swift extract_pdf.swift <input.pdf> <output.json>
//    or: swiftc -O -o extract_pdf extract_pdf.swift && ./extract_pdf <in> <out>
import Foundation
import PDFKit

struct Glyph { let index: Int; let rect: CGRect }

func r1(_ v: CGFloat) -> Double { (Double(v) * 10).rounded() / 10 }

func lines(of page: PDFPage) -> [[String: Any]] {
    guard let plain = page.string else { return [] }
    let text = plain as NSString
    // PDFKit's characterBounds(at:) counts characters without the line breaks
    // that page.string inserts, so map each string index to that index.
    var glyphIndex = [Int](repeating: 0, count: text.length + 1)
    var skipped = 0
    for i in 0..<text.length {
        glyphIndex[i] = i - skipped
        let c = text.character(at: i)
        if c == 10 || c == 13 { skipped += 1 }
    }
    var out: [[String: Any]] = []
    var loc = 0
    while loc < text.length {
        var end = 0, contentsEnd = 0
        text.getLineStart(nil, end: &end, contentsEnd: &contentsEnd, for: NSRange(location: loc, length: 0))
        let range = NSRange(location: loc, length: contentsEnd - loc)
        loc = end
        if range.length == 0 { continue }
        var sizes: [CGFloat: Int] = [:]
        if let sel = page.selection(for: range), let attr = sel.attributedString {
            attr.enumerateAttribute(.font, in: NSRange(location: 0, length: attr.length)) { value, sub, _ in
                if let f = value as? NSFont { sizes[(f.pointSize * 10).rounded() / 10, default: 0] += sub.length }
            }
        }
        let size = sizes.max { $0.value < $1.value }?.key ?? 0
        // Group the glyphs of this PDFKit line into visual lines. Glyphs of normal
        // height are grouped by vertical centre; spaces and thin glyphs such as
        // underscores join the group of the glyph before them (else after them).
        var glyphs: [Glyph] = []
        for i in range.location..<(range.location + range.length) {
            let rect = page.characterBounds(at: glyphIndex[i])
            let ch = text.character(at: i)
            let isSpace = ch == 32 || ch == 9 || ch == 160
            glyphs.append(Glyph(index: i, rect: (isSpace || rect.isEmpty || rect.width <= 0) ? .null : rect))
        }
        var centres: [CGFloat] = []
        var assign = [Int](repeating: -1, count: glyphs.count)
        for (k, g) in glyphs.enumerated() where !g.rect.isNull && g.rect.height >= max(1.0, size * 0.3) {
            let mid = g.rect.midY
            if let c = centres.firstIndex(where: { abs($0 - mid) < max(1.5, size * 0.45) }) {
                assign[k] = c
            } else {
                centres.append(mid)
                assign[k] = centres.count - 1
            }
        }
        if centres.isEmpty { centres.append(0) }
        var last = -1
        for k in glyphs.indices {
            if assign[k] >= 0 { last = assign[k] } else if last >= 0 { assign[k] = last }
        }
        var next = -1
        for k in glyphs.indices.reversed() {
            if assign[k] >= 0 { next = assign[k] } else { assign[k] = next >= 0 ? next : 0 }
        }
        for c in centres.indices {
            let members = glyphs.indices.filter { assign[$0] == c }.map { glyphs[$0] }
            let solid = members.filter { !$0.rect.isNull }
            guard !solid.isEmpty else { continue }
            // Split the visual line into segments at wide horizontal gaps.
            var segments: [[Any]] = []
            var chars: [unichar] = []
            var segRect = CGRect.null
            var prev = CGRect.null
            func flush() {
                let s = String(utf16CodeUnits: chars, count: chars.count).trimmingCharacters(in: .whitespaces)
                if !s.isEmpty && !segRect.isNull { segments.append([r1(segRect.minX), r1(segRect.maxX), s]) }
                chars.removeAll()
                segRect = .null
            }
            for g in members {
                if !g.rect.isNull && !prev.isNull {
                    let gap = g.rect.minX - prev.maxX
                    if gap > max(6.0, size * 1.2) || gap < -size * 2 { flush() }
                }
                chars.append(text.character(at: g.index))
                if !g.rect.isNull { segRect = segRect.union(g.rect); prev = g.rect }
            }
            flush()
            if segments.isEmpty { continue }
            let box = solid.filter { $0.rect.height >= max(1.0, size * 0.3) }.reduce(CGRect.null) { $0.union($1.rect) }
            let b = box.isNull ? solid.reduce(CGRect.null) { $0.union($1.rect) } : box
            out.append([
                "y": r1(b.minY), "top": r1(b.maxY), "h": r1(b.height), "size": Double(size),
                "x0": r1(b.minX), "x1": r1(b.maxX), "segs": segments,
            ])
        }
    }
    return out
}

let args = CommandLine.arguments
guard args.count == 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage: extract_pdf <input.pdf> <output.json>\n".data(using: .utf8)!)
    exit(2)
}

var attrs: [String: String] = [:]
for (k, v) in doc.documentAttributes ?? [:] { attrs["\(k)"] = "\(v)" }

var outline: [[String: Any]] = []
func walk(_ node: PDFOutline, _ level: Int) {
    for i in 0..<node.numberOfChildren {
        guard let child = node.child(at: i) else { continue }
        var page = -1
        if let dest = child.destination, let p = dest.page { page = doc.index(for: p) }
        outline.append(["title": child.label ?? "", "level": level, "page": page])
        walk(child, level + 1)
    }
}
if let root = doc.outlineRoot { walk(root, 1) }

var pages: [String] = []
var layout: [[String: Any]] = []
for i in 0..<doc.pageCount {
    guard let page = doc.page(at: i) else { pages.append(""); layout.append([:]); continue }
    pages.append(page.string ?? "")
    var links: [[Any]] = []
    for a in page.annotations {
        if let url = a.url {
            let b = a.bounds
            links.append([url.absoluteString, r1(b.minX), r1(b.minY), r1(b.maxX), r1(b.maxY)])
        }
    }
    layout.append(["lines": lines(of: page), "links": links])
}

let out: [String: Any] = [
    "attributes": attrs, "page_count": doc.pageCount, "outline": outline, "pages": pages, "layout": layout,
]
let data = try JSONSerialization.data(withJSONObject: out, options: [.sortedKeys])
try data.write(to: URL(fileURLWithPath: args[2]))
print("pages \(doc.pageCount), outline entries \(outline.count)")
