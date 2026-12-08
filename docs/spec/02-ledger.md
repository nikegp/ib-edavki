# 02 Ledger: instruments, FIFO, corporate actions, transfers, options

The ledger turns IBKR rows into a list of **tax events** per instrument: acquisitions and disposals
with date, quantity, unit value in original currency and in EUR, and an acquisition-method code.
Chapters 03 and 04 turn those events into popisni listi.

## 1. Instrument identity

| ID | Rule | Conf. |
|---|---|---|
| LED-01 | An instrument is identified by `conid`. Rows without `conid` fall back to ISIN, then CUSIP, then `securityID`, then symbol. | I |
| LED-02 | Identity survives renames. Corporate actions of type `IC` (CUSIP/ISIN change), splits that issue a new conid/ISIN (`RS`/`FS` with an `.OLD` leg) and tender lines (`TO`, temporary `.TEN`/`.EXC` lines) link the old conid to the new one; all linked conids are one instrument. Chains (A→B→C) resolve to the latest member. | I |
| LED-03 | The label of an instrument is that of its **latest** member: ISIN and description as last reported. The symbol (trading code) is that of the most recent `Trade` row; when no trade follows an identity change, the symbol from before the change is kept (IBKR gives the new line of an ISIN change temporary symbols such as `1234567D` or `X.OLD`). | I (real data) |
| LED-04 | The same ISIN traded on several exchanges or in several currencies (different conids) is one instrument ("istovrstni kapital"). A share and its ADR are different instruments. | P (OQ-10) |
| LED-05 | Each option series (underlying, expiry, strike, right, multiplier) and each futures contract month is its own instrument. | I |

## 2. Classification

| ID | IBKR data | Treatment | Conf. |
|---|---|---|---|
| LED-10a | `STK`, sub-category `COMMON`, `PREFERRED`, `ADR`, `GDR`, `REIT`, `LTD PART`, `PUBLIC`, `RIGHT`, other | Doh-KDVP, `IsFond=false` | C / I |
| LED-10b | `STK` sub-category `ETF`; `FUND` | Doh-KDVP, `IsFond=true` | P (OQ-01) |
| LED-10c | `STK` that is legally an ETN or ETC (sub-category `ETN`/`ETC` if IBKR reports it, else `[[instrument]] treat_as="etn_etc"`) | D-IFI type 04 | C for D-IFI, P for the type (OQ-06) |
| LED-10d | `OPT`, `FOP` | D-IFI type 03 | C / I |
| LED-10e | `FUT` | D-IFI type 01 | C |
| LED-10f | `CFD`, `FXCFD` | D-IFI type 02 | C |
| LED-10g | `IOPT` (structured products, bank-issued warrants, turbos, certificates) | D-IFI type 03 | I |
| LED-10h | `WAR` (company-issued warrants) | D-IFI type 04 | P (OQ-05) |
| LED-10i | `BOND`, `BILL` | No capital-gains return. Interest goes to Doh-Obr (chapter 06). | C |
| LED-10j | `CASH` (spot FX) | Ignored: not taxed for a private individual | C |
| LED-10k | `CMDTY`, `CRYPTO`, anything else | Manual: listed in the messages with all rows; nothing is written for it | P (OQ-28) |
| LED-11 | A `[[instrument]]` override wins over LED-10. | I |
| LED-12 | Every instrument that is skipped or manual is named in the messages together with its asset category and the number of rows affected. | I |

## 3. Events from trades

| ID | Rule | Conf. |
|---|---|---|
| LED-20 | A trade is an acquisition if `quantity > 0`, a disposal if `quantity < 0`. Date = `tradeDate` (not settlement date). Unit value = `tradePrice × multiplier` in the trade currency, **without commissions, fees or taxes**. | C (date I) |
| LED-20a | `BOND` and `BILL`: `quantity` is the face amount and `tradePrice` is a percentage of face, so value = quantity × tradePrice ÷ 100 (the `multiplier` attribute is 1 and must not be used). Accrued interest is in the separate `accruedInt` attribute and is not part of the price. | C (real data) |
| LED-21 | The position per instrument is tracked for the taxpayer across all accounts. A trade that takes the position through zero (long → short or short → long) is split into a closing part and an opening part, regardless of what `openCloseIndicator` says. | I |
| LED-22 | Long position: acquisitions create lots, disposals consume the oldest lots first (FIFO by acquisition date, then time, then transactionID). Short position: disposals create short lots, covering acquisitions consume the oldest short lot first. | C (FIFO), I (tie-break) |
| LED-23 | Fills of one order are merged into one event only if they share `ibOrderID` (non-empty), account, instrument, trade date and direction. Merged quantity is the sum; unit value is the quantity-weighted average. Fills on different dates, or with an empty order id, are never merged. | I |
| LED-24 | Fractional quantities are kept exactly (up to 8 decimals in output). | I |
| LED-25 | `FracShare` trades (cash in lieu of a fraction after a corporate action) are ordinary disposals. | I |
| LED-26 | A disposal for which the ledger holds no (or not enough) lots is a **missing acquisition**. The tool then uses, in this order: a `[[lot]]` entry; the trade's `Lot` rows (open date from `openDateTime`, quantity, unit cost = `Lot.cost / quantity / multiplier`, flagged in the audit report as "IBKR cost basis, includes commissions"); otherwise it reports the disposal as incomplete and writes no list for that instrument. | I |
| LED-27 | Lots held 15 years or longer at disposal (shares and funds only) are exempt and are not written to Doh-KDVP; the audit report lists them. A disposal that consumes exempt and taxable lots is split. | C (exemption), P (presentation, OQ-13) |

## 4. Cross-check against IBKR closed lots

| ID | Rule | Conf. |
|---|---|---|
| LED-40 | For every closing trade that has `Lot` rows, the tool compares its own FIFO match (open dates and quantities, split-adjusted) with the lots. Differences are reported as a warning that names the instrument and both versions; the tool's own FIFO is still what is written. Typical causes: a non-FIFO lot-matching method in the account, two accounts open at the same time, missing history. | I |

## 5. Corporate actions

Corporate actions are recognised by `type` when present and by the description pattern otherwise.
Legs of one action share `actionID` (fallback: same description prefix and `dateTime`). Rows of one
leg are netted per `(actionID, conid)`; correction rows that cancel out are dropped. Ratios are
parsed from the text between the action keyword and the last parenthesis group, which is located
from the right so that names containing parentheses or commas do not break parsing.

| ID | Action | Ledger effect | Reported | Conf. |
|---|---|---|---|---|
| LED-50 | Forward split `FS`, reverse split `RS` ("SPLIT a FOR b") | Not a disposal. Every open lot (long or short) is restated: quantity × a/b, unit value × b/a, dates unchanged. With an `.OLD` leg the identity moves to the new conid (LED-02). A split is applied exactly once per (instrument, effective date, ratio), however many reports, statements, accounts or actionIDs contain it. Restated lot quantities are rounded to 8 decimals and scaled so that their sum equals the position IBKR booked after the action (old quantity + added shares, or the new leg's quantity; IBKR rounds to 4 decimals); the rounding difference goes to the most recent lot. A remaining position whose absolute size is below 0.0001 after a disposal is treated as zero. | Nothing at the split. Later sales show restated purchase rows. | C (not a disposal), I (restating) |
| LED-51 | Cash in lieu of fractions after a split | The `FracShare` sale disposes of the fractional quantity from the oldest lot. | Sale row | I |
| LED-52 | ISIN/CUSIP change `IC`, rename, exchange change | Identity link only. | Nothing | I |
| LED-53 | Tender / voluntary election `TO` into a temporary line and back | Identity link only; lots unchanged. | Nothing | I |
| LED-54 | Spin-off `SO` | New lots in the received instrument: quantity as booked, acquisition date = effective date of the action, unit value 0, method `H`. Parent lots unchanged. | Purchase rows when the spun-off shares are sold | P (OQ-09a) |
| LED-55 | Stock dividend `SD` / `HI` / "STOCK DIVIDEND" | Treated like bonus shares from a capital increase out of company funds: no Doh-Div row (DIV-05); new lots with acquisition date = effective date, unit value 0, method `D`; the gain is taxed when they are sold. A message states the market value and any tax withheld on the shares, which is not credited. With `stock_dividend = "dividend"`: a Doh-Div row at market value (`value`) and unit value = `value / quantity`, method `H`. | purchase rows on sale; message | P (OQ-09b, owner) |
| LED-56 | Cash merger, acquisition, liquidation payout `TC` "MERGED(...) FOR ccy x PER SHARE", "ACQUIRED FOR" | Disposal of the whole position on the effective date at `proceeds / quantity` per unit. | Sale row | C |
| LED-57 | Stock merger `TC` "MERGED(...) WITH isin a FOR b" | Disposal of the old instrument at the market value of what is received (`value` of the received leg ÷ old quantity) and acquisition of the new instrument on the same date at `value / quantity`, method `E`. | Sale row; purchase rows on later sale | I |
| LED-58 | Cash-and-stock merger | As LED-57; disposal value per unit = (cash `proceeds` + `value` of all received legs) ÷ old quantity. Each received instrument is acquired at its own `value / quantity`, method `E`. | Sale row | I |
| LED-59 | Rights issue `RI` | New lots in the rights instrument: date = effective date, unit value 0, method `H`. A later sale of the rights is an ordinary disposal. | Purchase + sale rows for rights sold | C |
| LED-60 | Rights exercised `SR` | Rights lots are removed without a disposal. New shares: acquisition on the subscription date at the subscription price, method `C`. | Purchase rows on later sale | P (OQ-09c) |
| LED-61 | A rights instrument (created by an `RI` action, or sub-category `RIGHT`) lapsed / removed with no proceeds (any type, including `DW`) | Removed, not reported (purchase value was 0). | Nothing | P (OQ-09c) |
| LED-62 | Delisted worthless `DW`, position removed with zero proceeds | Position removed. Not reported as a disposal; the message list shows it as "possible loss, decide manually". | Manual | P (OQ-09d) |
| LED-63 | Return of capital (cash row marked "Return of Capital") | Not a dividend row. Listed as manual. | Manual | P (OQ-09e) |
| LED-64 | Bond maturity `BM`, T-bill maturity `TM`, early call | Position removed; no capital-gains row. Interest per OBR-30/31. | Doh-Obr | C |
| LED-65 | Option or futures contract adjustment (split of the underlying: quantity/strike/multiplier change, `FS`/`RS`/`CC`/`CS` on a derivative) | Not a disposal. Open lots are restated so that total cost is unchanged; identity moves to the adjusted contract. | Nothing | P (OQ-16) |
| LED-66 | Any other `type` (`CO`, `CA`, `BC`, `CI`, `PI`, `OR`, `GV`, `TI`, `HD`, `ED`, `DI`, `UE`, ...) | No ledger change. The instrument is marked manual from that date: listed in messages, no list written for it in the year of a disposal after the action. | Manual | I |
| LED-67 | A corporate action whose text cannot be parsed is reported with its full description and treated as LED-66. It never aborts processing of other actions. | I |

## 6. Transfers

| ID | Rule | Conf. |
|---|---|---|
| LED-70 | Transfers between accounts of the taxpayer (`INTERNAL`/`INTERCOMPANY` between accounts present in the input, and IBKR entity migrations) are not disposals. Because the ledger is per taxpayer, they have no effect; lots keep date and value. | I |
| LED-71 | Transfer **in** from outside (ACATS, FOP, ATON, or internal from an account not in the input): the shares need acquisition data. Source order: `[[lot]]` entries, then `TransferLot` rows if they carry open date and cost, then LED-26. Without data the instrument is incomplete (LED-26). | I |
| LED-72 | Transfer **out** to outside: not a disposal by itself (own account elsewhere). The lots leave the ledger FIFO and the messages say so, because a gift or a transfer to another person is a taxable disposal the tool cannot see. | I |
| LED-73 | Gifts and inheritance received, and employee-plan shares, are entered as `[[lot]]` with method `G`, `F` or `H` and the unit value the law prescribes (value on which gift/inheritance tax was assessed, or market price on the acquisition day). | C |

## 7. Options and futures life cycle

| ID | Event (IBKR rows) | Ledger effect | Conf. |
|---|---|---|---|
| LED-80 | Buy to open / sell to close | Long derivative lot; acquisition = premium × multiplier, disposal likewise. | C |
| LED-81 | Sell to open / buy to close | Short derivative lot (LED-22). | I |
| LED-82 | Expiry worthless (`BookTrade`, `notes` contains `Ep`, price 0) | Closing event on the expiry date at unit value 0: disposal for a long option, covering acquisition for a short one. | P (OQ-02) |
| LED-83 | Exercise of a long option / assignment of a short option with physical delivery (`notes` `Ex` / `A`; option row at price 0 plus a `BookTrade` in the underlying at the strike) | Option leg: closing event at unit value 0 on that date. Underlying leg: ordinary acquisition or disposal at the strike (LED-20). The premium is not added to or deducted from the share value. | P (OQ-03) |
| LED-84 | Cash-settled exercise/expiry (index options; option row at price 0 but cash paid) | Closing event at unit value = cash settlement amount per contract (from `OptionEAE` "Cash Settlement" proceeds or the matching cash row). If the amount cannot be established, the instrument is manual. Price 0 is never written for an in-the-money cash settlement. | I |
| LED-85 | Futures | Opening and closing trades at `tradePrice × multiplier` (contract value). Daily variation margin is not an event. Cash settlement at expiry: closing event at final settlement price × multiplier. | C |
| LED-86 | Roll | Closing the old contract and opening the new one are independent events of two instruments. | I |
| LED-87 | CFD | As futures: contract value at open and close. Financing paid is ignored. Financing and dividend adjustments **received** are interest (OBR-40). | C |
