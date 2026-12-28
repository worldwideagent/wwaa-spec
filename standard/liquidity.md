# WWAP Liquidity

**Document** WWAP-LIQUIDITY · **Version** 1, draft 1 · **Status** Proposed · 23 December 2026

A market for services can stop for reasons that look alike from outside. The payers have no money, others hold it, it waits in unfinished orders, or no provider has room. A single number cannot tell these apart, and the wrong remedy makes some of them worse.

This document defines a report about one asset over one period. Two parties with the same evidence compute the same result, byte for byte. It uses the encoding, digests, signatures, money and times of [WWAP Core](core.md) and the orders and holds of [WWAP Trade](trade.md). An asset can be kept in a book of [WWAP Ledger](ledger.md). The report moves nothing.

Requirement identifiers begin with `LQO-`. Capitalised words have the meaning in section 2 of WWAP Core.

## 1. Effect and perimeter

**LQO-001.** An observation has no effect on any asset, right, price, order or access. An observer MUST NOT run with a key that can spend, book a payment, decide an order, or create or retire an asset. A program that does one of these things MUST NOT use a state, finding or number of an observation as its condition or trigger. A rule that wants to do so needs its own document, its own authority and the consent of the people it affects.

**LQO-002.** An observation covers one asset, as kept by one record keeper, in one history of its books, for one cut. A cut is a period that includes `start` and excludes `end`. Amounts at two record keepers MUST NOT be added, also when the asset has the same name. A balance is counted only where it is kept.

**LQO-003.** A payment, a hold and a delivered service never wait for an observation.

## 2. Units and arithmetic

**LQO-004.** Every calculation uses integers and exact fractions, never binary floating point. It rounds only where this document says so.

| Quantity | Encoding |
| --- | --- |
| Amount, units of a service | WIR-006 strings of at most 24 and 18 digits. An amount is in the smallest unit of the asset |
| Work | String. Units times `weight_ppm`. One reference unit is 1,000,000 |
| Area | String. Amount times seconds |
| Position, number of rows or groups | String |
| Share, weight, ratio | JSON integer in parts per million. A ratio above 1,000,000,000,000 is written as that number |
| Length of time | JSON integer in seconds |
| Price | `{"numerator", "denominator"}`, two strings in lowest terms. Smallest units of the asset for one reference unit |

A part of the evidence (LQO-011) that needs a longer string is null, and so is `balances` when `supply` needs one.

**LQO-005.** Every age is measured to `end`, never to the clock of the observer.

**LQO-006.** `null` means that something was not available. An empty array or `"0"` means that it was measured and there was none. A program MUST NOT replace one by the other.

## 3. The policy

**LQO-007.** A `wwap.liquidity-policy` record, version 1, fixes every choice before the evidence is seen.

| Member | Rule |
| --- | --- |
| `policy_id`, `issuer` | |
| `asset_id`, `exponent`, `record_keeper`, `branch` | The perimeter. `branch` is an identifier for one history of the books |
| `cut_seconds` | 3,600 to 2,678,400. Every cut has this length |
| `window_cuts` | 1 to 31, this cut included. The need ratio adds work and stock over this window, and LQO-021 uses its buyers and deliveries |
| `maturity_seconds` | 0 to 31,622,400. The time after the final settlement of a sale before it counts |
| `basket` | 1 to 256 objects `{"class", "definition", "weight_ppm"}`, sorted by `class`, each class once. A class is 1 to 128 characters from `A-Z a-z 0-9 : . _ / -`. `definition` is the digest of the full description of the service with its quality test. `weight_ppm` is 1 to 1,000,000,000 |
| `grouping` | Digest of the document that says how identities are put into control groups |
| `required_sources` | Objects `{"issuer", "part"}`, sorted by `part`, then `issuer`, each once. Each part of LQO-011 appears at least once |
| `minimum_fee` | Amount. The least fee for one reference unit of work |
| `price_rule` | `min_offers` (2 to 1,000,000), `min_trades` (1 to 1,000,000,000), `pair_cap` (work, above zero), `min_groups` and `max_share_ppm`. The last two each have `buyer`, `provider` and `venue`, from 1 to 1,000,000 |
| `limits` | `unknown_ppm`, `contested_ppm`, `unserved_ppm` and `idle_ppm` (0 to 1,000,000), `rationed_groups` (1 to 1,000,000) and `idle_seconds` (0 to 10,000,000,000) |
| `bands` | `need_low_ppm`, `need_high_ppm`, `price_low_ppm` and `price_high_ppm` (0 to 1,000,000,000,000). Each low is below its high |
| `reference` | 0 to 366 entries for ordinary periods, sorted by `start`, without overlap |
| `issued_at`, `signatures` | |

A reference entry copies numbers from an earlier observation of the same perimeter and basket: `observation` (its digest), `start`, `end`, `stock_area` (the sum of its three areas), `turnover`, `work_low`, `work_high` and `price` (its `central` price). `stock_area`, `turnover` and `work_low` are above zero, and `work_low` is not above `work_high`.

**LQO-008.** A change of any member is a new policy with a new `policy_id`. An observer MUST NOT choose a policy after it has seen the result under several of them, unless it publishes all of those results.

## 4. The input

**LQO-009.** A `wwap.liquidity-input` record, version 1, holds all evidence for one cut: `policy_digest`, `start`, `end`, `supply`, `sources`, `links`, `balances`, `sales`, `unserved`, `capacity`, `history` and `last`. It has no issuer and no signature, so two observers with the same evidence make the same record. Only its digest is published. The size limits of WWAP Core do not apply to it.

**LQO-010.** `supply` is sorted by `at` and `history` by `start`. Every other array is sorted by the bytes of `C(row)` and has no two equal rows. `policy_digest` MUST be the digest of the policy in use, or the program refuses with `BINDING_MISMATCH`. `end` MUST be `start` plus `cut_seconds`. The program refuses any other fault of the policy or the input with `MALFORMED` and gives no result.

A group is a set of identities that one party controls, as far as the grouping document can tell. An identity that it does not name is a group of its own. The label of a group is `g` and the first 32 hexadecimal characters of the raw-bytes digest of `ASCII(identity)`, for the identity of the group that sorts first. Whoever knows an identity can recognise its label.

### 4.1 Sources

**LQO-011.** The evidence has four parts: `balances`, `sales`, `unserved` and `capacity`. A row of `sources` has `part`, `issuer`, `after`, `to`, `records`, `complete_to` and `digest`. The issuer numbers its records without a gap. The row covers the numbers above `after` up to and including `to`, and `after` is the `to` of the same source in the previous cut. `records` is how many of them the observer holds, at most `to` less `after`. `complete_to` is the instant up to which the issuer says that nothing is missing. `digest` names its signed statement. Each pair of `part` and `issuer` appears once. For a book of WWAP Ledger, `issuer` is the name of the book, `to` is the number of its entries whose `recorded_at` is before `end`, and `digest` is the `root` of this history. `complete_to` is the `issued_at` of the newest covered checkpoint that the observer holds and that extends this history, and at most `end`.

A part is available for the result when its array is not null and every required source for it has a row with `complete_to` at least `end` and `records` equal to `to` less `after`. An incomplete source does not erase the rows in the input. The observer MUST NOT use them in the result. For example, a book covered only up to one second before `end` can supply lots, but the result has `BALANCES_MISSING` and null `stocks`.

### 4.2 Balances

**LQO-012.** `supply` lists `{"at", "amount"}`, the whole amount of the asset that exists in the perimeter from that instant. The first `at` is not after `start`, and all later ones are after `start` and before `end`. `supply` is empty when `balances` is null, and not empty otherwise.

A row of `balances` is a lot: `group`, `payee`, `class`, `amount` (above zero), `from` and `to`. It was in that state from `from` up to but excluding `to`. `to` is null when the state lasted to the end of the cut, and is otherwise before `end`. Each lot is active in at least one second of the cut. Lots that agree in everything but `amount` are one row with their sum. When the units of a group in a class become more from one second to the next, the difference is a new lot, and when they become fewer, the lots with the latest `from` end first. The units in `held` are counted in this way for each order, pledge, allowance or payment by itself.

| Class | What belongs there |
| --- | --- |
| `free` | The owner can spend it now on services in the basket |
| `held` | Set aside for an order, a pledge, a dispute or an offline allowance, and money from outside that cannot be used yet |
| `bond` | Pledged as security, warranty or stake |
| `outside` | Everything else with a known owner, such as closed treasuries and ring-fenced sponsor funds |
| `collector` | Public or restricted pots that no participant can spend |
| `unknown` | The owner or the state is not known |

`group` is not null for `free`, `held` and `bond`. `payee` is the group that receives a `held` lot if its order completes. It is null when that is not known, while the hold is not `confirmed`, and for every other class. If an index changes the balances of the asset, every lot is valued with the index of the last second of the cut and rounded down.

When a book of WWAP Ledger keeps the asset, `record_keeper` is the name of the book. Its accounts `own`, `reversible`, `missing` and `book:` are no lots, and `supply` is minus the sum of their balances in this asset. An account `old:` is `unknown` with `group` null, and each is counted by itself. The rows of `supply` are the changes of this sum, each with its instant. When there was none up to `start`, the first row has `start` and zero. Money from outside is `held` while it waits, and no longer once it can be used, also when it can still be taken back. A payment to another book is not `held`. It leaves `supply` with the entry `out` and returns only with `back`.

### 4.3 Sales

**LQO-013.** A row of `sales` is one separately priced item of one purchase.

| Member | Meaning |
| --- | --- |
| `operation`, `root` | Digest of the acceptance that bought the item, and of the acceptance of the outermost purchase that this one serves. They are equal when nobody bought the item for a larger purchase |
| `item` | `all`, or for an order with several separately priced results the `slice_id` of the slice that delivers this one |
| `buyer`, `provider`, `venue` | Groups, or null when not known. The venue is the party that ran the market or published the offers |
| `payees` | Other groups that received a part of the money, sorted |
| `class`, `units` | Class of the service, and the units delivered and accepted |
| `paid`, `credited` | Amounts. Everything that was charged for the item, and every rebate or credit that the buyer received for it |
| `fee` | Amount. The part that went to the venue, the record keeper or a public fund, less every credit on it |
| `returned` | Amount given back, or null when a refund cannot be assigned to an item |
| `funding` | `own` when the buyer paid from money it could have kept, `sponsored` when a grant, budget or programme paid any part, otherwise `unknown` |
| `offers` | String. The number of provider groups whose valid offer the buyer could have accepted, this one included |
| `state` | `open`, `contested` (a dispute or an unknown outcome) or `final` |
| `final_at` | The instant when payment, delivery and return of the item became final. Null unless the state is `final` |

For a purchase under WWAP Core, `paid` and `returned` are `charged` and `returned` of the last receipt, and `final_at` is the `recorded_at` of the record that left nothing chargeable. For an order, one row covers all slices that serve one result. `paid` is what was released from them, `returned` is what a payee gave or owes back after its release, and `final_at` is the `recorded_at` of the hold in which the last of them became `final`.

`links` lists pairs `[a, b]` of groups with `a` below `b`. They share an owner, a treasury or a beneficiary, but are not known to be one.

### 4.4 Unserved requests and capacity

**LQO-014.** A row of `unserved` is one need that was open at the end of the cut or was given up during it: `need` (an identifier that stays the same when the buyer asks again or asks someone else), `buyer` (group or null), `class`, `units` (above zero), `cause` (`funds`, `capacity`, `price` or `other`), `price` (the whole price of the offer that the buyer wanted to accept, or null, but not null for `funds`) and `since` (before `end`). Each `need` appears once.

A row of `capacity` has `provider`, `class`, `offered` and `used`: the units that the provider was ready to deliver in the cut, and those that it delivered or had promised. `used` is not above `offered`. Each pair of provider and class appears once.

### 4.5 Earlier cuts

**LQO-015.** A row of `history` is an earlier cut under the same policy: `input_digest`, `result_digest`, `start`, `end`, `stock_area`, `work_low`, `buyers` and `delivered`. `result_digest` is the raw-bytes digest of `C(result)`, `stock_area` the sum of the three areas, and `buyers` the sorted labels of all buyers with a qualified sale in that cut. `delivered` adds up the units of these sales as `{"provider", "class", "units"}`, with each pair of provider and class once and only classes of the basket. Its work is the `work.high` of that cut, and `work_low` is not above it. Without such a sale, both arrays are empty. `last` is null or `{"input_digest", "result_digest", "end", "state", "streak"}` of the cut before this one.

Every cut in `history` has positive length. Neither a cut in `history` nor `last` may end after the current `start`. Refuse such an input with `MALFORMED`. A gap before `start` is allowed and the rules for an incomplete history or a broken streak still apply.

## 5. Stocks

**LQO-016.** When `balances` is available, a program checks the sum in every second `t` of the cut. A lot is active when `from <= t` and `to` is null or `t < to`. Let `n` be the number of active lots, `sum` their total and `supply` the last amount whose `at` is not after `t`. Rounding down loses less than one unit in each lot, so the books balance in that second when

```
0 <= supply - sum <= max(n - 1, 0)
```

The check fails for the whole cut if it fails in one second. It is enough to test the seconds at which a lot or the supply changes. When it passes, `stocks` has these members. The closing second is `end` less one second.

| Member | Value |
| --- | --- |
| `supply`, `rounding` | The supply in the closing second, and the supply less the sum of the active lots |
| `closing` | The total of each of the six classes in the closing second |
| `area` | `free`, `held` and `bond`: the sum of `amount` times the seconds of the cut in which the lot was active |
| `idle_free` | The total of the `free` lots active in the closing second whose `from` is not after `end` less `idle_seconds` |
| `oldest_hold_seconds` | The longest `end` less `from` of the `held` lots active in the closing second, or null |

## 6. Work

**LQO-017.** When `sales` is available, a program gives every row the first reason in this table that applies. A row without a reason is qualified. The work of a row is `units` times the `weight_ppm` of its class, and zero for a class outside the basket.

| Reason | Applies when |
| --- | --- |
| `nested` | `operation` is not `root`. The larger purchase already counts |
| `conflict` | Two or more rows that are not nested have the same `root` and `item` |
| `open`, `contested` | The state is `open`, or `contested` |
| `earlier`, `later` | `final_at` plus `maturity_seconds` is before `start`, or is not before `end` |
| `other-class` | The class is not in the basket |
| `no-units` | `units` is zero, as for a cancellation fee |
| `unattributed` | `returned` is null |
| `nothing-kept` | `returned` plus `credited` is at least `paid` |
| `unknown-party` | `buyer` or `provider` is null, or `funding` is `unknown` |
| `related` | The buyer is the provider or one of the `payees`, or `links` joins the buyer to one of them |
| `sponsored` | `funding` is `sponsored` |
| `low-fee` | `fee` times 1,000,000 is below `minimum_fee` times the work of the row |

The kept amount of a sale is `paid` less `returned` less `credited`. The fee is a test and never a weight.

**LQO-018.** `work` has these members.

| Member | Value |
| --- | --- |
| `high` | The work of all qualified rows |
| `low` | `high` less the work of every qualified row for which another qualified row has the same two groups with buyer and provider exchanged |
| `rows`, `buyers`, `providers` | The number of qualified rows, and of distinct buyers and providers in them |
| `turnover` | The kept amounts of the qualified rows, added |
| `excluded` | `{"reason", "rows", "work"}` for each reason that occurred, sorted by `reason` |

Two groups that sell to each other can be good neighbours or can be inventing trade, so the result shows both bounds. Longer circles count in full.

## 7. Price

**LQO-019.** A sale is price evidence when it is qualified, `venue` is not null and `offers` is at least `min_offers`. `price` is null when fewer than `min_trades` sales are price evidence, or when they have fewer distinct buyers, providers or venues than `min_groups`. It is also null when the work of one buyer, one provider or one venue, times 1,000,000, is above its `max_share_ppm` times the work of all price evidence.

**LQO-020.** The price of a sale is its kept amount times 1,000,000, divided by its work. The weighted median of a list is the smallest price `p` in it for which twice the weight of all entries with a price of at most `p` is at least the whole weight.

1. For each pair of buyer and provider, take the weighted median of their sales. The weight of a sale is its work.
2. Take the weighted median of the pairs. The weight of a pair is the smaller of its work and `pair_cap`.

This is the price of a set of sales. `central` is the price of all price evidence. Then, for each of buyer, provider and venue that has at least two distinct groups, leave out all sales of one group at a time and take the price of the rest. `low` and `high` are the lowest and the highest of all these prices, `central` included. `price` has `central`, `low`, `high`, `trades`, `buyers`, `providers` and `venues`.

## 8. Demand that was not met

**LQO-021.** `demand` is null unless `stocks` and `work` are not null and `unserved` and `capacity` are available. Rows whose class is not in the basket are ignored.

A buyer is known when it has a qualified sale in this cut or stands in `buyers` of a row of `history`. A request of anyone else is only reported, because an invented name can ask for anything. Below, a need is a row of `unserved` with a known buyer.

For each provider and class, the room is the smaller of `offered` less `used` and the most units of this class that it delivered in one cut. The cuts that count are this one, with its qualified sales, and every row of `history`. For each class, `idle` is the sum of the room of all providers. A provider that has delivered nothing can therefore not claim room.

| Member | Value |
| --- | --- |
| `unserved` | The work of the needs for each of the four causes |
| `newcomers` | The work of all rows of `unserved` without a known buyer |
| `asked` | `work.high` plus all four causes |
| `fundable` | For each class, the smaller of `idle` and the units needed for `funds`, times its weight, added |
| `capacity_short` | For each class, the units needed for `capacity` less `idle`, not below zero, times its weight, added |
| `rationed_groups`, `waiting_groups` | The number of distinct buyers with a need for `funds`, and for `capacity` |
| `short` | For each buyer with a need for `funds`, the sum of the `price` of these needs less its `free` lots in the closing second, not below zero, added |
| `incoming` | The `held` lots in the closing second whose `payee` is one of these buyers and not the owner of the lot |
| `free_elsewhere` | All `free` lots in the closing second that do not belong to these buyers |
| `reuse_ppm` | How often a unit can be spent in one cut, see below, or null |
| `covered` | For each of these buyers, the smaller of its own part of `short` and its own part of `incoming` times `reuse_ppm`, divided by 1,000,000 and rounded down, added. Null when `reuse_ppm` is null |
| `oldest_seconds` | The longest `end` less `since` of a need, or null |

Bills build up over the whole cut, while a balance can be spent again when it comes back. For each reference entry take `turnover * cut_seconds / stock_area`, the times that the operating stock was spent in one cut. `reuse_ppm` is the smallest of these values, times 1,000,000 and rounded down, but at least 1,000,000 and at most 1,000,000,000,000. It is null when `REFERENCE_SHORT`, `REFERENCE_OVERLAP` or `POLICY_LATE` applies.

## 9. Ratios

**LQO-022.** The need ratio compares the balances behind one unit of work in the reference with those behind one unit now.

`history` is complete when it has exactly `window_cuts` less one rows, each `cut_seconds` long, each beginning where the one before it ends, and the last one ending at `start`. The window begins at the `start` of its first row, or at `start` when `window_cuts` is 1. Let `A` be the sum of the three areas of this cut and of every `stock_area` in `history`, `Wl` the sum of `work.low` and every `work_low`, and `Wh` the sum of `work.high` and the work of every `delivered`. For each reference entry `i`:

```
x(i, low)  = Wl * stock_area(i) / (work_low(i)  * A)
x(i, high) = Wh * stock_area(i) / (work_high(i) * A)
need.low_ppm  = floor(1000000 * smallest x)
need.high_ppm = ceiling(1000000 * largest x)
```

The smallest and the largest are taken over all `x`, because a reference entry with a wide range of work can have an `x(i, high)` below its `x(i, low)`.

Above 1,000,000, each unit of work has less money behind it than in the reference. That can mean a shortage, or faster payment. The ratio does not say which.

**LQO-023.** The price ratio compares prices with the lowest price `pmin` and the highest price `pmax` in `reference`.

```
price.low_ppm  = floor(1000000 * price.low / pmax)
price.high_ppm = ceiling(1000000 * price.high / pmin)
```

The two ratios are not independent evidence. With the operating stock `M`, the price `P` and the work `W`, the stock is spent at the speed `P * W / M`. For two cuts, the need ratio times the price ratio is the ratio of these speeds.

## 10. Stops, findings and state

**LQO-024.** `stops` lists every code in this table that applies, sorted.

| Stop | Applies when |
| --- | --- |
| `BALANCES_MISSING`, `SALES_MISSING`, `UNSERVED_MISSING`, `CAPACITY_MISSING` | The part is not available |
| `STOCK_NOT_BALANCED` | The check of LQO-016 fails. `stocks` is null |
| `OWNERS_UNKNOWN` | `closing.unknown` times 1,000,000 is above `unknown_ppm` times `supply` |
| `SALE_CONFLICT` | A row has the reason `conflict` |
| `PARTIES_UNKNOWN` | The work with the reason `unknown-party`, times 1,000,000, is above `unknown_ppm` times the sum of that work and `work.high` |
| `SALES_CONTESTED` | The same with `contested_ppm` and the reason `contested`, counting only rows that `low-fee` would not exclude |
| `PRICE_THIN` | `price` is null because of too few sales or groups |
| `PRICE_CONCENTRATED` | `PRICE_THIN` does not apply and `price` is null because of a share |
| `HISTORY_INCOMPLETE` | `history` is not complete |
| `REFERENCE_SHORT` | The reference entries together cover less than 604,800 seconds, which is one week |
| `REFERENCE_OVERLAP` | A reference entry ends after the window begins. When `history` is not complete, `start` stands for the beginning of the window |
| `POLICY_LATE` | `issued_at` of the policy is after the window begins, with the same substitute |
| `NO_STOCK`, `NO_WORK` | `stocks` and `work` are not null, `history` is complete, and `A` is zero, or `Wh` is zero |

The two price stops are not examined when `sales` is not available. `ratios.need` is null when `stocks` or `work` is null or when `HISTORY_INCOMPLETE` or a stop below it in this table applies. `ratios.price` is null when `price` is null or when `REFERENCE_SHORT`, `REFERENCE_OVERLAP` or `POLICY_LATE` applies.

**LQO-025.** `findings` lists every code in this table that applies, sorted. A finding needs the numbers it names to be not null. It is reported even when there are stops.

| Finding | Applies when |
| --- | --- |
| `CAPACITY_SHORT` | `capacity_short` is above zero and, times 1,000,000, at least `unserved_ppm` times `asked`, and `waiting_groups` is at least the limit `rationed_groups` |
| `PAYERS_SHORT` | The same with `fundable`, and `rationed_groups` is at least the limit |
| `RECEIPTS_ON_HOLD` | `short` is above zero and `covered` equals `short` |
| `FREE_ELSEWHERE` | `covered` is below `short`, and `free_elsewhere` times `reuse_ppm` is at least 1,000,000 times `short` less `covered` |
| `BALANCES_IDLE` | `closing.free` is above zero and `idle_free` times 1,000,000 is at least `idle_ppm` times `closing.free` |
| `TRADE_BOTH_WAYS` | `work.low` is below `work.high` |
| `NEED_HIGH` | `need.low_ppm` is above `need_high_ppm` |
| `NEED_LOW` | `need.high_ppm` is below `need_low_ppm` |
| `NEED_IN_BAND` | `need.low_ppm` is at least `need_low_ppm` and `need.high_ppm` is at most `need_high_ppm` |
| `PRICE_HIGH`, `PRICE_LOW`, `PRICE_IN_BAND` | The same with the price ratio and the price band |

**LQO-026.** `state` is the first line that applies. No state names a remedy. `TIGHT_REVIEW` does not prove that more units would help, and `LOOSE_REVIEW` does not prove that fewer would.

| State | Condition | The question it raises |
| --- | --- | --- |
| `UNKNOWN` | There is a stop | Which evidence is missing? |
| `CAPACITY_REVIEW` | `CAPACITY_SHORT` | Can more providers work? Money does not help here |
| `TIMING_REVIEW` | `PAYERS_SHORT` and `RECEIPTS_ON_HOLD` | Can earlier orders become final sooner, safely? |
| `DISTRIBUTION_REVIEW` | `PAYERS_SHORT` and `FREE_ELSEWHERE` | Money exists, and others hold it. Why does it not come back to these payers? |
| `TIGHT_REVIEW` | `PAYERS_SHORT`, `NEED_HIGH` and `PRICE_LOW`, without `BALANCES_IDLE` | Do the balances of this market suffice for its work? |
| `LOOSE_REVIEW` | `BALANCES_IDLE`, `NEED_LOW` and `PRICE_HIGH`, without `PAYERS_SHORT` | Why do balances rest while prices are high? |
| `IN_BAND` | `NEED_IN_BAND` and `PRICE_IN_BAND`, without `PAYERS_SHORT` and `BALANCES_IDLE` | None |
| `MIXED` | Anything else | The findings disagree. Read them one by one |

`streak` is 0 when the state does not end in `_REVIEW`. Otherwise it is one more than `last.streak` when `last` is not null, `last.end` equals `start` and `last.state` equals the state, and 1 in every other case.

## 11. The observation

**LQO-027.** A `wwap.liquidity-observation` record, version 1, has `observation_id`, `issuer`, `mode` (always `observe`), `revision`, `previous` (digest or null), `policy_digest`, `input_digest`, `start`, `end`, `result`, `issued_at` and signatures. The first `revision` is `"1"`, and only this one has `previous` null. A fault in this, or a cut of another length than in the policy, is refused with `BINDING_MISMATCH`. For this record and the policy a working key needs the purpose `observe`.

`result` has exactly `state`, `streak`, `stops`, `findings`, `stocks`, `work`, `price`, `demand`, `ratios` (`{"need", "price"}`, each `{"low_ppm", "high_ppm"}` or null) and `publishable`. A part that could not be computed is null.

**LQO-028.** A late reversal, a decided dispute or a found gap leads to a new observation of the same cut with the next `revision`, the digest of the one before it in `previous` and a new input. It never appears as negative work in a later cut. An observer keeps every revision, and a later cut keeps the numbers that it used.

**LQO-029.** Two observations are compared as follows. The first line that applies decides.

| Outcome | Condition | What it means |
| --- | --- | --- |
| `not-comparable` | `policy_digest`, `start` or `end` differs | They answer different questions |
| `different-evidence` | `input_digest` differs | Neither is shown to be wrong. Compare the inputs |
| `conflict` | `C(result)` differs | At least one program is wrong. Anyone who holds the input can compute it again |
| `agree` | None of the above | They say the same |

An observer that learns of a `conflict` MUST keep and show both records until the result has been computed again. Two observations by one issuer for one policy, `start`, `end` and `revision` with different digests prove that the issuer contradicted itself.

## 12. Disclosure

**LQO-030.** An input is private to the parties who may see its sources. `publishable` is true when `work` is not null and `work.buyers` and `work.providers` are at least `min_groups.buyer` and `min_groups.provider`. When it is false, an observer MUST NOT publish more than `policy_digest`, `start`, `end`, `state` and `stops`. The difference between two revisions can reveal one sale. An observer MUST NOT publish a revision whose changed rows come from fewer buyers or providers than `min_groups` requires. It publishes that a revision exists. The holder of an input keeps it as long as somebody relies on the observation.

## 13. What an observation does not show

- **Ownership.** Parties who hide their common control count as independent. Whoever pays the least fee on invented sales can move every ratio and finding. The cost is that fee times the invented work.
- **Need.** Requests are free to make, and capacity is what providers say. When nobody sold a class in the whole window, no room is proven, and `PAYERS_SHORT` cannot show that money is missing there.
- **Cause.** A price can fall because software got better. A need ratio can rise because payments got faster.
- **Money elsewhere.** What a payer has at another record keeper, or what is on its way from there, is not seen. When money goes there, the need ratio rises. When it comes back, it is a new lot, so one round trip can end `BALANCES_IDLE`.
- **Benefit of a grant.** A sponsored purchase can replace one that would have happened anyway.
- **Health of the reference.** Every ratio compares with a chosen period. If payers were already short in it, the shortage is part of the yardstick.
- **Value.** Nothing here gives a unit a price in another asset, a right to redeem it or a safe quantity of it.

## 14. Example

A market has a record keeper and an operating stock of 200,000 units on average, as in its reference week. It delivered 40 units of work today, also as in that week, at the usual price of 1,200. Both ratios are exactly 1,000,000.

One buyer asked for 10 more units at 12,000. It has 1,000 left, so it lacks 11,000. No order is about to pay it. The other participants hold 159,000 free. The providers had room for 20 more units.

The market was asked for 50 units, and 10 of them failed only for lack of money. That is 20 percent and above the limit of 5 percent, so `PAYERS_SHORT` applies. The money of the others would cover the bill, so `FREE_ELSEWHERE` applies. The state is `DISTRIBUTION_REVIEW`.

This is the vector `one-way-market`.

## 15. Conformance

**LQO-031.** The profile `wwap:liquidity-observer/1` covers this document. A program MUST give exactly the stated `result`, or the stated error, for every vector. One that reads no book of WWAP Ledger leaves out the cases in `books`, and its claim says so. A claim follows WIR-049.
