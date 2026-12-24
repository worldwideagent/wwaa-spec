"""Fast layout and input checks without the 815-page collation."""
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

if __package__:
    from . import publish_563 as pub
else:
    import publish_563 as pub


class PublisherTests(unittest.TestCase):
    def make(self, text, name="first.md"):
        return pub.Insert(pub.ROOT/name, "# Test insert\n\n"+text)

    def render(self, book):
        ed = pub.Edition.__new__(pub.Edition)
        ed.books = {book.path: book}
        ed.labels = ["9"+pub.letters(i+1) for i in range(len(book.pages))]
        ed.index = {label: i for i, label in enumerate(ed.labels)}
        for page, label in zip(book.pages, ed.labels):
            page.label = label
        pdf, _ = pub.render(ed)
        for i, leaf in enumerate(book.pages):
            pub.check_layout(pdf.pages[i], leaf, i+1, len(book.pages))
        return pdf

    def test_wide_table_and_split_row(self):
        header = "| Identifier | Claim | Basis | Evidence | Decisions | Recovery |"
        cells = ["item "+str(i)+" "+("a long value "*110) for i in range(6)]
        book = self.make(header+"\n|"+" --- |"*6+"\n| "+" | ".join(cells)+" |")
        pdf = self.render(book)
        self.assertGreater(len(pdf.pages), 1)
        for page in pdf.pages:
            self.assertIn("Identifier", pub.flat(page.extract_text()))
        self.assertEqual(sum(p.extract_text().count("value") for p in pdf.pages), 660)

    def test_long_word(self):
        word = "abcdef"*1500
        pdf = self.render(self.make(word))
        self.assertGreater(len(pdf.pages), 1)
        actual = "".join(pub.flat(p.extract_text()).split("WWAA")[0] for p in pdf.pages)
        self.assertEqual(actual, "Testinsert"+word)

    def test_link_between_inserts(self):
        a = self.make("Visit [details](second.md#the-details).")
        b = self.make("## The details\n\nHello", "second.md")
        a.pages[0].label, b.pages[0].label = "7a", "8b"
        ed = pub.Edition.__new__(pub.Edition)
        ed.books = {a.path: a, b.path: b}
        ed.labels, ed.index = ["7a", "8b"], {"7a": 0, "8b": 1}
        self.assertIn("[details](#8b-the-details)", ed.insert_md(a))
        self.assertIn(pub.anchor("8b-the-details"), ed.insert_md(b))
        self.assertEqual(pub.render(ed)[1]["7a"][0][1], "#page-8b")
        with self.assertRaisesRegex(ValueError, "Missing heading"):
            ed.target(a, "second.md#missing")

    def test_typography_and_external_link(self):
        book = self.make(
            "> **Claim** and *limit* with `code`.\n\n"
            "1. [Read more](https://example.org/read)\n"
            "- Check the evidence → decide.\n\n"
            "```text\n  a = 1\n```"
        )
        page = book.pages[0]
        fonts = {run[3] for run in page.runs}
        self.assertTrue({"Helvetica-Bold", "Helvetica-Oblique", "Courier"} <= fonts)
        self.assertIn("https://example.org/read", {run[-1] for run in page.runs})
        self.assertIn("->", self.render(book).pages[0].extract_text())

    def test_missing_character(self):
        with self.assertRaisesRegex(ValueError, "U\\+1F9ED"):
            self.make("Unsupported compass 🧭")

    def test_changed_input(self):
        with tempfile.TemporaryDirectory(dir=pub.ROOT) as folder:
            path = Path(folder)/"master.md"
            path.write_bytes(b"before")
            pin = sha256(b"before").hexdigest()
            self.assertEqual(pub.pinned(path, pin), b"before")
            path.write_bytes(b"after")
            with self.assertRaisesRegex(ValueError, "Changed input"):
                pub.pinned(path, pin)


if __name__ == "__main__":
    unittest.main()
