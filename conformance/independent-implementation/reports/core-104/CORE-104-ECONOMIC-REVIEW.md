# CORE-104 economic review

**State of 23 December 2026 · Synthetic data and a made-up market · Proposed, not activated**

**Answer.** The proposal can recognize useful work without creating money, a fee or a permission. At the start of this review its text and its first program did not yet hold that line in five places. They are corrected. What remains cannot be corrected by a program: nobody can see hidden common control from records alone, and a ranking that puts known providers first keeps newcomers out unless somebody chooses them on purpose.

An outside coding agent did the examination, its own programs included. It had the text and the first SDK, and no contact with their authors. The review checked its findings again. The programs and their results are in [economics/](economics/README.md). References to findings use E1 to E6.

## What stays separate

| Question | Where it is answered | Never follows from |
| --- | --- | --- |
| What does somebody offer? | Signed offer | Any other row |
| Was the work useful? | Independent observation of the result | An offer, a payment, a receipt of the provider |
| Was it carried out? | The owner of the effect | A signed success message |
| Who paid for it, and independently? | Reconciled sale after finality and maturity | The size of a transfer |
| What happened before? | Findings with a window and an expiry | A new name, a new release, a new terms document |
| Who bears the risk? | A bond under its own rules | A history |
| Is it permitted now? | Temporal Standing at the receiver | A history, a match, a payment |
| Is the payment final? | The rail | A message about the payment |
| Was it sponsored? | A label that stays visible | Silence. Not stated means unknown |
| Is it in dispute? | The owner of the dispute | Expiry or silence |

The outside agent compared all 45 pairs. Thirty-six were separate in the text and in the first SDK. Nine were weaker. Three of these came from defects E2 and E3 and are separate now. Six remain. In three pairs the local summary has one number for everything unknown: it does not say whether a result was missing, disputed or contradicted. The single records do. In the other three the program believes a label of the caller: that somebody checked the result, that an amount is a fee and no bond, that a payer is no sponsor.

## Findings

All were found against the text at `8ca5682` and the SDK at `bf867c8`.

| Finding | Severity | Requirement | Observed at first | Correction | State |
| --- | --- | --- | --- | --- | --- |
| E1 | P1 | SD-08 | A correction that moved to another unit or scope left the original fee in place | `correct()` refuses to change the identity of a row. An imported row that does so puts both histories on hold | Corrected in the SDK |
| E2 | P1 | SD-08 | A finished payment in the other direction, expired or fully refunded, removed a different and current fee | The search for circles uses the reconciled current state of each history | Corrected in the SDK |
| E3 | P1 | SD-08 | An expired disagreement made fresh work look unknown | It counts as expired. A provider with expired evidence is no longer shown like a newcomer | Corrected in text and SDK |
| E4 | P1 | SD-07 | Two different names for payers counted as two independent funders | Funders whose common control cannot be excluded MUST NOT count as independent | Corrected in the text. The SDK relies on the statement of the caller and says so |
| E5 | P1 | SD-06 | A result that could not be observed in full could not be stored | The profile defines `censored`: it counts as unknown and keeps its reason | Corrected in text and SDK. The summary has no count of its own for it |
| E6 | P2 | SD-07, SD-08 | The economic limits were plain sentences, not requirements | They are MUST NOT sentences now | Corrected in the text |

## Eighteen controlled cases

A case is *kept out* when the false support does not count, *bounded* when its effect has a limit, and *open* when only the caller can know the fact.

| Case | Result at first | After the correction |
| --- | --- | --- |
| A provider pays itself | kept out | kept out |
| Payments in a circle | kept out | kept out |
| Related parties, declared and not declared | open | open |
| The same evidence again, also under a second name | bounded | bounded |
| Several adapters claim one job | kept out | kept out |
| A large principal entered as a fee | open | open |
| Subsidized work | kept out | kept out |
| Concentrated capital | bounded | bounded |
| Reversed payment | bounded | bounded |
| Partial refund | bounded | bounded |
| Withdrawn evidence | bounded | bounded |
| Expired evidence and an expired disagreement | **wrong**, E3 | bounded |
| A dormant provider returns | bounded | bounded |
| A changed identity | open | open |
| A changed capability or changed terms | bounded | bounded |
| An established provider against a newcomer | bounded | bounded |
| A free service with verified use | bounded | bounded |
| A participant without any KNC | bounded | bounded |

Five things stay open in every implementation: common control that nobody declared, a source that appears under a second name, a gross amount entered as a fee, one order split into several units, and a change of control behind an unchanged name. A reader of records cannot detect them. It can refuse to assume the best. Under CORE-104 funders count as independent only when their common control can be excluded.

## Advantage of those who came first

A simulation with a made-up market asked how a better newcomer gets work. Five providers, 30 periods, 48 settings, 1,440 runs. The newcomer is better than every provider that was there before. The ranking is the illustrative one of the profile.

| Rule | Newcomer | Share of the first three after its arrival |
| --- | --- | --- |
| Always take the first row | Never gets a job, in every setting, also when trials are shown | 100 percent |
| Sometimes take the best unknown provider on purpose, 2 percent | Gets a trial job after a median of 1 period, never a normal one | 98 percent (median, 16 observers with private histories) |
| The same, 10 percent | At once (median 0), never a normal one | 92 percent |

So **showing** newcomers is not the same as **trying** them. SD-03 asks for an inspectable path for unfamiliar providers. A list that shows them at the end does not provide one. A deployment that claims to be open to newcomers has to say who takes the trial, how often, and who pays for it.

Shared histories made it worse. With 16 observers and 10 percent trials, the first three kept 99 percent when histories were shared and 92 percent when each observer had its own. One success removes the newcomer's trial status for everybody, and still leaves it behind.

The caps of the illustrative policy (eight useful units, three funding groups) limit how far a rich history can pull ahead. They do not bring a newcomer past a provider that has reached them. Nothing here says that the caps have good values. They are an example.

This is a property of the simulated rules. It says nothing about any real market.

## Where a rule belongs

| Rule | Place | Reason |
| --- | --- | --- |
| Unknown is not failed. A score or a match permits nothing. No new money, fee or score. | Protocol core | Another party relies on them, whatever policy is used. Already in SD-03, SD-04 and SD-07 |
| Finality, maturity, one net fee for each unit, declared independence | Negotiated profile | Applies only where an observer admits KNC as evidence |
| Useful, adverse and unknown stay apart. Free work can qualify | Negotiated profile | SD-06. The observer keeps its policy |
| Sponsored offers in their own list | Negotiated profile | NET-014 already demands the distinction |
| Order of results, caps of eight and three | Local policy. The SDK shows one example | No reader depends on the order of another reader |
| Share and budget of trials, better formulas for ranking | Research | The simulation shows the question, not the answer |

**What did not change.** KNC stays optional. Nobody needs a KNC balance to publish, search, work or earn a history. Issuance, the fixed Epoch-0 values, demurrage and settlement rules are untouched. The observatory stays read-only. Discovery adds no fee and no tax. A history permits nothing. Not every contribution has a price, and free work counts as fully as paid work.

## Risks

| Risk | What limits it | What remains |
| --- | --- | --- |
| Paying oneself, circles of payments, declared relations | Kept out of paid support | Undeclared relations |
| Repeating evidence, several adapters for one job, retries | One unit counts once | One order entered as several units |
| Buying a reputation with a large amount | The amount never ranks. Distinct funders count, up to a cap | Many small, really separate funders who coordinate |
| Large capital | Balance is never read | Capital can pay for many real trials |
| Subsidized work shown as demand | Labelled work counts as useful and not as paid | A subsidy without a label |
| Market capture by the first providers | Caps, separate lists, own policy for each observer, trials by choice | High concentration when everybody takes the first row |
| One directory that decides who is seen | Several sources, named coverage, own ranking by the reader | A reader who uses one source sees what that source shows |
| Abandoning a bad name | A new name starts at zero | Zero can be better than a bad history |

## Sources

| Kind of statement | Statement | Source |
| --- | --- | --- |
| Mathematical property | Any rule with the best possible long-run regret has to keep trying the options that look worse, again and again | Lai and Robbins, *Asymptotically efficient adaptive allocation rules*, 1985 |
| Mathematical property | Without a trusted authority, one party can appear as many, except under unrealistic assumptions about resources | Douceur, *The Sybil Attack*, 2002 |
| Economic theory | Where names are free, distrust of newcomers is a cost that everybody bears | Friedman and Resnick, *The Social Cost of Cheap Pseudonyms*, 2001 |
| Economic theory | Buyers who cannot see quality can drive good sellers out | Akerlof, *The Market for Lemons*, 1970 |
| Economic theory | A position sold by auction follows payment. It has to be told apart from relevance | Edelman, Ostrovsky and Schwarz, *Internet Advertising and the Generalized Second-Price Auction*, 2007 |
| Empirical finding | In a field experiment on eBay, buyers paid about 8 percent more to a seller with an established name than to the same seller under new names | Resnick, Zeckhauser, Swanson and Lockwood, *The Value of Reputation on eBay*, 2006 |
| Empirical finding | In an online experiment, visible popularity made success more unequal and harder to predict | Salganik, Dodds and Watts, *Experimental Study of Inequality and Unpredictability in an Artificial Cultural Market*, 2006 |
| Real allocation without a price in money | US food banks bid for donated food with an internal currency that has no value outside | Prendergast, *How Food Banks Use Markets to Feed the Poor*, 2017 |
| Simulation | The newcomer gets no job when everybody takes the first row | [incumbency.py](economics/incumbency.py) |
| Hypothesis | Private histories with a small, funded share of trials keep a market open at a bearable cost | Not tested outside the simulation |

The sources explain why a question matters. None of them examined WWAP, and none of them proves that a rule of this proposal works.

## What would have to be shown next

1. A real group of providers and buyers who agree to a share of trials, with the cost and the result published.
2. An independent check of common control for one funding source, with its error rate.
3. The same histories judged by two observers with different policies, and what each of them would have bought.
