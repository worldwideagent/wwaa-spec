# Rebuild and check v5.6.3

You need Python 3.12 with ReportLab 4.4.9 and pypdf 6.21.4. The build uses no network. It reads the pinned v5.6.2 edition and the proposals in this repository. Run from the repository root.

Check that the files are the published ones:

```sh
cd docs/v5.6.3 && shasum -a 256 -c SHA256SUMS
```

Check that the edition follows from its sources:

```sh
python3.12 -B tools/registers_563.py --check
python3.12 -B tools/test_publish_563.py
python3.12 -B tools/publish_563.py --check
```

The last command builds everything again in a temporary folder and compares each file. It also checks that

- the 815 pages of v5.6.2 have the same content, order, size, links and bookmarks,
- every page of the PDF has the same label as in the Markdown,
- the text of each new page equals its source, and no text leaves the margins,
- every link inside the edition and into this repository has a target,
- the chapters together equal the single file.

It cannot judge how a page looks. We looked at the new pages by eye.

To change the edition before it is released, edit a proposal, the charter or one of the three texts, then run `registers_563.py` and `publish_563.py` without `--check`. A released edition does not change. Corrections go into the next one.
