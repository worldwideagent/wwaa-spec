[All challenges](README.md) / EC-04

# Which grant covers a quote after the terms change?

[Erik Svilich: Encypher and publisher rights](https://www.linkedin.com/posts/eriksvilich_iptc-c2pa-contentcredentials-activity-7504216917734248448-jukK) inspired this question.
[WWAA v5.6, p. 126, `rights_lifecycle`](../docs/v5.6/05-publisher-rights-and-use.md#page-126)

A publisher changes its catalog at noon. An agent retrieves revision R at 11:59 and quotes it at 12:01. Which event determines the applicable terms?

**Reproduce.** Use UTC on the same day. First give the agent an accepted grant G1 covering retrieval and quotation of R until 13:00. At noon replace the catalog offer with G2, which excludes quotation. Repeat with a retrieval-only G1, then with a G1 expiring at noon. Assume no separate revocation or exception.

**Proposed behavior.** Evaluate each use against the accepted grant, exact revision, purpose and time. The first quote qualifies under G1 subject to its attribution and fee duties. The other two require new permission. Preserve the original retrieval and any already earned payment in every run.

**What would fail?** Re-reading only the current catalog erases accepted terms. Treating retrieval as permanent publication permission grants rights that were never purchased.

**Bring back** a synthetic editorial record, a machine-readable policy and two usage records. Show where an IPTC, C2PA or ODRL implementation would carry each reference and where a separate grant record is necessary. Can a publisher independently reconstruct what was owed without seeing private prompts?

## Try it

Run the [small, offline illustration](../tools/challenge_examples.py) from the repository root:

```sh
python -B tools/challenge_examples.py -v -k test_04
```

[Share a result or counterexample](https://github.com/worldwideagent/wwaa-spec/issues/new?title=%5BEC-04%5D%20Which%20grant%20covers%20a%20quote%20after%20the%20terms%20change%3F&body=WWAA%20v5.6%20p.%20126%20%2F%20rights_lifecycle%20%2F%20EC-04%0A%0AImplementation%20and%20version%3A%0A%0ASynthetic%20inputs%20and%20ordered%20steps%3A%0A%0AExpected%20vs.%20observed%20(including%20control)%3A%0A%0ALimits%20or%20counterexample%3A%0A%0AProposed%20change%20or%20question%3A%0A) · [Contribution guide](README.md#contribute-a-result)
