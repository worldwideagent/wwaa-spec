# Contributing

Thank you for reading the specification closely. Errors, ambiguities, questions and proposals are all welcome.

## How changes reach a version

The PDF in `docs/` is generated from the publisher's sources, which are not in this repository. Each published version is therefore fixed. Nothing changes v5.3 or v5.6 in place.

- **Report a problem or ask a question:** open an issue. Name the PDF page (for example `p. 100`) and the section key shown under each page heading in the Markdown (for example `wire_flow`).
- **Propose new or replacement text:** open an issue, or a pull request that edits the Markdown to show the change. Such pull requests are a way to show proposed text and are not merged. GitHub collapses diffs of the generated Markdown, so also quote the old and new text in the pull request description. Accepted text is made in the sources and appears in the next version, with credit in its change notes.
- **Fix the Markdown conversion:** if the Markdown differs from the PDF, open an issue or a pull request against the scripts in `tools/`, and regenerate `docs/` with them rather than editing the generated files by hand.

## Terms

- **Licence.** Contributions to the specification text are made under [CC BY 4.0](LICENSE), and contributions of code or data examples are also dedicated to the public domain under [CC0 1.0](LICENSES/CC0-1.0.txt): the same terms the specification carries. Contributions to `tools/` are made under the [Apache License 2.0](tools/LICENSE).
- **Contributor agreement.** Before text you proposed is incorporated into a version, you will be asked to sign the Open Web Foundation Contributor License Agreement 1.0 (Copyright and Patent), naming the WWAA Master Specification as the specification it covers. This lets the published specification carry its planned royalty-free patent terms (see [`PATENTS.md`](PATENTS.md)). The agreement lets a contributor withdraw a contribution within 45 days of submitting it, so text is incorporated only after the agreement is signed and that period has passed. If you prefer not to sign, the idea may be rewritten independently or left out. Reporting an error does not need the agreement.
- **Sign-off.** Every commit in a pull request must carry a sign-off under the [Developer Certificate of Origin 1.1](https://developercertificate.org/), which certifies that you have the right to submit the work. `git commit -s` adds the line `Signed-off-by: Your Name <your e-mail>`; a GitHub noreply address is fine.
- **Names.** See [`TRADEMARKS.md`](TRADEMARKS.md).

Discussion should stay on the specification. Do not post personal data, credentials or confidential material in issues.
