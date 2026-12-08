# 10 Defects of the pre-rewrite tool

Found by reading `ib_edavki.py` / `generators/doh_obr.py` (version 1.4.8) and confirmed by running
the tool end to end on synthetic reports, or by comparing it with real report structure and the
official sources. They are **not** fixed in the old code; the test suite marks the corresponding
scenarios as expected failures for the legacy tool. The rewrite must satisfy the cited rules.

## Wrong figures without any error

| ID | Defect | Evidence | Rule violated |
|---|---|---|---|
| B1 | A stock split present in two statements/reports is applied twice (the duplicate check never skips). | Purchase reported 20 @ 25 instead of 20 @ 50 | LED-50 |
| B2 | A trade that flips a position loses its opening half when that half is later closed. | Short list shows only the covering purchase; stock ends at 50 | LED-21 |
| B3 | Dividend payer lookup: a symbol match overrides ISIN and conid matches. | Sanofi dividend reported as Banco Santander (ES) with the bundled data | IN-32 |
| B4 | Doh-Obr rate fallback subtracts 1 from the date as an integer and its exit check is unreachable. | 120 USD reported as 120.00 EUR; or crash | IN-42, OBR-20 |
| B5 | Same-day interest of different accounts/IB entities is merged into one row of the first payer. | 10 + 30 → one row of 40.00 under IB Central Europe | OBR-21 |
| B6 | Withholding tax is matched only against dividends read so far; newest-first file order aborts with "CRITICAL ERROR". | Reproduced | IN-02, DIV-13 |
| B7 | Fills with the same (or empty) order id are merged across dates. | Lots of 2010 and 2023 merged into one dated 2010 | LED-23 |
| B21 | Shares that were not bought by a trade (spin-off, stock dividend, reverse-split replacement, transfer in) have closed lots with an empty opening transactionID. The tool prints "missing" and reports the sale **without a purchase row**. | Seen in real reports | LED-26, LED-54, LED-55 |
| B22 | FIFO is taken from IBKR's per-account closed lots, not computed per taxpayer across accounts. | By design of the old tool; FIFO is per taxpayer by law | LED-22 |
| B23 | Expired or cash-settled options are closed at trade price 0 even when cash was paid at settlement. | Reported by users (research X3) | LED-84 |
| B24 | Negative `Broker Fees` rows are netted against same-day interest; positive securities-lending income on a day without other interest is kept, negative-only days dropped. No source supports netting. | Code reading | OBR-05 |
| B25 | Tax rows are matched to dividends by date, symbol and description similarity; the exact `actionID` link is ignored. | Real data: every dividend/tax row carries `actionID` | DIV-10 |

## Wrong in specific setups

| ID | Defect | Rule violated |
|---|---|---|
| B8 | `-t` with `-y` other than the current year shifts to the wrong year (`-t -y 2025` in 2026 gives 2023). | CLI-12 |
| B9 | One malformed split record stops reading all later splits of that statement. | LED-67 |
| B10 | A company name with parentheses in a split description crashes the run. | LED-50 |
| B11 | Downloads have no error handling or timeout; an error page is saved and reused (rates for the day, relief statements for 30 days); offline with a stale relief file crashes. | IN-31, IN-44 |
| B12 | Rate cache name is not zero-padded (11 January and 1 November collide). | IN-44 |
| B13 | Doh-KDVP `IsResident` is always `true`. | KDVP-51 |
| B14 | Short futures options get D-IFI type 04; long ones get 03. | IFI-11 |
| B26 | Test mode writes `DocumentWorkflowID=I`, which a secondary source describes as *samoprijava* (self-disclosure). | CLI-11 |
| B27 | ETFs and funds are always `IsFond=false`. | LED-10b (pending OQ-01) |
| B28 | Bundled data errors: treaty reference for Finland (paragraph), Switzerland (typo "5/137"), Japan; outdated addresses of IB Ireland and IB UK; IB Central Europe not end-dated. | IN-30 |
| B29 | Broker interest is written with type `2` (interest on debt securities). | OBR-01 (pending OQ-24) |

## Crashes and unclear errors on incomplete input

| ID | Defect | Rule violated |
|---|---|---|
| B15 | The error path for a malformed lot date uses undefined variables and crashes. | CLI-33 |
| B16 | `Lot` before any `Trade` crashes; the last trade leaks across files. | IN-05 |
| B17 | Reports without Closed Lots crash with `KeyError`. | IN-09 |
| B18 | A trade with an empty description crashes Doh-KDVP generation. | KDVP-30 |
| B19 | One empty field in local or downloaded company data crashes every run. | IN-33 |
| B20 | ISIN change chains are followed one step only. | LED-02 |
| B30 | Running `--help` for the first time writes `taxpayer.xml` and exits. | CLI-01 |
| B31 | Passing the same or overlapping reports doubles trades and dividends. | IN-03 |

## Found while writing the test suite (2026-12-08)

Each is pinned by a test marked `legacy_xfail("<ID>")`; running `pytest --driver=legacy` shows them
as expected failures. "Design" marks behaviour the owner or the spec deliberately changed, as
opposed to a defect.

| ID | Defect | Rule |
|---|---|---|
| B32 | Lists only the quantities consumed by the year's disposals (design: owner chose full lists, OQ-12). | KDVP-11 |
| B33 | Always writes all four forms, also when a form has no content. | KDVP-05, IFI-04, DIV-41, OBR-52 |
| B34 | Rounds quantities and unit values to 4 decimals (fractional shares lose precision; the schema allows 8). | KDVP-21 |
| B35 | Two instruments with the same description get identical list names. | KDVP-34 |
| B36 | Lists lots held 15 years or longer, which are exempt and must not be on the return. | LED-27 |
| B37 | Spot commodities and other unsupported classes are skipped without a "handle manually" message. | LED-12 |
| B38 | Lists are not ordered by name. | KDVP-53, IFI-42 |
| B39 | List names longer than 100 characters are written in full, which is schema-invalid. | KDVP-30 |
| B40 | A list is labelled with the ISIN/symbol/name of its oldest trade, not the current one (after reverse splits, renames, ISIN changes). | LED-03 |
| B41 | Stock dividends: when the US tax row has no cash dividend to attach to, the run aborts; when a cash dividend shares the payment, the whole tax (including the part withheld on the shares) is credited against the cash dividend. | LED-55, DIV-05 |
| B42 | Disposals booked as corporate actions (cash merger, stock merger, cash-and-stock merger) are not reported at all. | LED-56–58 |
| B44 | A "Return of Capital" distribution is reported as a dividend. | LED-63 |
| B45 | The leverage flag F9 is always `false` (CFDs and, per owner decision, futures must be `true`). | IFI-24 |
| B46 | Dividend adjustments on CFDs are reported as dividends instead of interest. | OBR-40 |
| B47 | Structured products (`IOPT`: certificates, turbos) are skipped. | LED-10g |
| B48 | Derivatives acquired before 15 July 2008 are reported. | IFI-03 |
| B49 | Two rows with the same payer and date are written separately; eDavki rejects that with a critical error. | DIV-21 |
| B50 | A withholding-tax row without its dividend aborts the whole run. | DIV-13 |
| B51 | A net tax refund larger than the tax is written as negative foreign tax. | DIV-12 |
| B52 | Unknown payer: the mandatory `PayerAddress` and `PayerCountry` are missing. | DIV-33, DIV-34 |
| B53 | Fund and ETF distributions are typed `1` instead of `4`. | DIV-04 |
| B54 | `SourceCountry` is the payer's country even when another country withheld the tax. | DIV-38 |
| B55 | Payer identification numbers longer than 12 characters are cut (pending OQ-21). | DIV-31 |
| B56 | Doh-Div and Doh-Obr headers lack `SelfReport` and `WfTypeU` from the FURS template. | DIV-40, OBR-51 |
| B57 | Foreign tax larger than the dividend is written as is; eDavki rejects it. | DIV-22 |
| B58 | A treaty relief statement is written even when no tax was withheld. | DIV-39 |
| B59 | Interest withholding booked a day after the interest (common for IB Ireland) is lost with a warning. | OBR-10 |
| B60 | Missing or unknown IB entity gives an interest row with an empty payer name. | OBR-12 |
| B61 | Bond coupons (`Bond Interest Received`) are ignored. | OBR-03 |
| B62 | T-bill / discount interest is not reported. | OBR-30 |
| B63 | A second withholding row for the same interest (charge + refund) is dropped. | OBR-10 |
| B64 | Reports with non-default date formats are not detected. | IN-07 |
| B65 | Unreadable files, missing attributes and entity declarations crash with a traceback. | CLI-31, IN-08, IN-13 |
| B66 | Cancelled trades are treated as real trades. | IN-10 |
| B67 | A missing exchange rate aborts the whole run instead of only that row. | IN-42 |
| B68 | Withholding corrections booked later with a new date (same actionID) are not linked to their dividend: they abort the run or are dropped. | DIV-10 |

## Earlier questions now answered

- Acquisition code `A` on short lists and on D-IFI is **correct** (those lists use the code list
  A purchase / B inheritance / C gift / D other; only the long Doh-KDVP list uses `B` for purchase).
- "Broker Fees" rows in real reports are positive securities-lending income (CYEP/SYEP), so including
  them as income is intended; only the netting of negative rows (B24) is a defect.
