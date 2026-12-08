# 09 Scenario catalogue

Each scenario is a self-contained case: given input, expected output. The test suite has at least
one test per scenario and cites the ID. "Y" is the tax year. Unless stated: one account under IB
Ireland, EUR trades, `kdvp_rows="full"`, all dates inside the available rates.
Scenarios that depend on an open question carry its ID in the last column; their tests are pending.

## A. Inputs and robustness (IN, CLI)

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-IN-01 | Reports for Y−1 and Y passed oldest-first, then newest-first | Byte-identical outputs | IN-02 |
| S-IN-02 | Same report passed twice | Same output as once | IN-03 |
| S-IN-03 | Two reports with overlapping periods containing the same trade and dividend | Counted once | IN-03 |
| S-IN-04 | One file with two FlexStatements (two accounts) | Both processed | IN-01 |
| S-IN-05 | `Order` and `SymbolSummary` rows mixed among Trades; cash `SUMMARY` rows with empty transactionID | Ignored | IN-04 |
| S-IN-06 | `Lot` row before any `Trade` in a section | Error naming the file; nothing written; exit 2 | IN-05, CLI-31 |
| S-IN-07 | Lot at the start of file 2 after trades in file 1 | Same error (no leakage between files) | IN-05 |
| S-IN-08 | Closing trade without Lot rows | Processed from the ledger; warning that the cross-check was skipped | IN-09 |
| S-IN-09 | Dates in `yyyy-MM-dd;HH:mm:ss` format | Error telling the user to use default formats; exit 2 | IN-07 |
| S-IN-10 | Trade row lacking the `conid` attribute and ISIN | Error naming attribute and section | IN-08 |
| S-IN-11 | File that is not XML / root is not `FlexQueryResponse` | Error naming the file; exit 2 | CLI-31 |
| S-IN-12 | Trade cancelled by a `Ca` row | Neither appears | IN-10 |
| S-IN-13 | Statement without `AccountInformation`, with interest rows, no `[accounts]` entry | Interest row written with missing-payer message | IN-11, OBR-12 |
| S-IN-14 | Same, with `[accounts]` mapping | Payer resolved | IN-11 |
| S-IN-15 | XML with an external entity declaration | Rejected, no entity expansion | IN-13 |
| S-CFG-01 | No configuration file | `generate` exits 2 with a message; creates nothing | CLI-06 |
| S-CFG-02 | `tax_number` with 7 digits | Exit 2 naming the field | IN-20 |
| S-CFG-03 | `init` twice | Second run refuses to overwrite | CLI-02 |
| S-CFG-04 | `--help` in an empty directory | Prints help, creates nothing | CLI-01 |
| S-CFG-05 | `--year` omitted | Previous calendar year | CLI-03 |
| S-REF-01 | Payer with ISIN match and a different company sharing its symbol | ISIN match used | IN-32 |
| S-REF-02 | Payer matched by conid only; by symbol only | Each resolves; symbol match not used when ISIN contradicts | IN-32 |
| S-REF-03 | Local `[[company]]` and bundled entry for the same ISIN | Local wins | IN-23, IN-32 |
| S-REF-04 | Bundled entry with empty address / missing name | Run continues; entry skipped with warning if required field missing | IN-33 |
| S-REF-05 | `data update` receives an HTML error page | Old data kept, message, exit 3 | IN-31 |
| S-FX-01 | USD trade on a day with a rate | value ÷ rate | IN-40, IN-41 |
| S-FX-02 | Trade on a Saturday; last list Friday | Friday rate; noted in audit | IN-42 |
| S-FX-03 | Event on the 1st of a month, last list on the last day of the previous month | Previous month's rate | IN-42 |
| S-FX-04 | No list within 7 days before | Row stops with message; no stale rate | IN-42 |
| S-FX-05 | Currency absent from the list | Message for that row | IN-42 |
| S-FX-06 | CNH trade | CNY rate, noted | IN-43 |
| S-FX-07 | EUR trade | No conversion, no rate needed | KDVP-20 |
| S-FX-08 | Rates download returns garbage; cache has needed dates | Cache used | IN-44 |
| S-FX-09 | Offline, empty cache | Exit 3 with message | IN-44 |
| S-FX-10 | Runs on 11 January and 1 November | Distinct cache files | IN-44 |

## B. Shares and funds: trades and FIFO (LED, KDVP)

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-STK-01 | Buy 10 in Y−1, sell 10 in Y | PLVP: purchase 10 (Y−1 date), sale 10; stock 10 → 0; `SecurityCount=1` | KDVP-01, -11, -12 |
| S-STK-02 | Buy in Y, no sale | No list; no file if nothing else | KDVP-03, -05 |
| S-STK-03 | Sale at a loss only | List produced | KDVP-02 |
| S-STK-04 | Buy 320 in Y−2, sell 160 in Y−1, sell 160 in Y | Y list: purchase **160** dated Y−2, sale 160 | KDVP-11 |
| S-STK-05 | Lots 10@100 (Y−2), 10@200 (Y−1); sell 15 in Y | Purchases 10 and 10, sale 15, final stock 5 (`full`); `matched`: purchases 10 and 5, final stock 0 | KDVP-11, LED-22 |
| S-STK-06 | Buy and sell on the same day, same second | Purchase row first | KDVP-11 |
| S-STK-07 | Two fills of one order, same day, different prices | One row, weighted average price | LED-23 |
| S-STK-08 | Same order id filled on two days | Two rows with their own dates | LED-23 |
| S-STK-09 | Two buys with empty order id, different years | Two rows | LED-23 |
| S-STK-10 | Fractional: buy 0.3, sell 0.1 and 0.2 | Exact quantities; stock ends `0.0000`, never `-0.0000` | LED-24, KDVP-21 |
| S-STK-11 | Quantity with 6 decimals, price with 7 decimals | Written with up to 8 decimals, no rounding loss beyond 8 | KDVP-21 |
| S-STK-12 | USD buy and sell | Each leg at its own date's rate; price × 1 multiplier; commission ignored | KDVP-20, LED-20 |
| S-STK-13 | Trade on 31 Dec Y settling in Y+1 | Belongs to Y | LED-20 |
| S-STK-14 | Symbol longer than 10 characters; description 120 characters | `Code` cut to 10; `Name` cut to 100 | KDVP-30, -31 |
| S-STK-15 | Empty description | `Name` = symbol | KDVP-30 |
| S-STK-16 | No ISIN | List without `ISIN` element | KDVP-31 |
| S-STK-17 | Two instruments with identical descriptions | Unique list names | KDVP-34 |
| S-STK-18 | Sub-category ETF; asset class FUND; COMMON | `IsFond` true, true, false | LED-10, OQ-01 |
| S-STK-19 | Same ISIN bought on two exchanges (two conids), sold on one | One list, FIFO across both | LED-04, OQ-10 |
| S-STK-20 | Lot bought 16 years before the sale plus a lot bought last year; sale consumes both | Only the taxable part listed; message about the exempt part | LED-27, OQ-13 |
| S-STK-21 | Sale with no acquisition anywhere, Lot rows present | Purchase rows from Lot data, flagged "IBKR cost basis" | LED-26 |
| S-STK-22 | Same, with a `[[lot]]` entry | `[[lot]]` used | LED-26, IN-22 |
| S-STK-23 | Same, no Lot rows and no `[[lot]]` | No list for the instrument; incomplete; exit 1 | LED-26, CLI-30 |
| S-STK-24 | IBKR lots show LIFO matching; ledger FIFO differs | FIFO written; warning with both versions | LED-40 |
| S-STK-25 | Unknown asset class `CMDTY` | Nothing written; listed as manual | LED-10k |
| S-STK-26 | `CASH` (FX) trades only | Ignored silently | LED-10j |
| S-STK-27 | `taxpayer.resident=false` | `IsResident=false` in KDVP | KDVP-51 |
| S-STK-28 | Three instruments | Lists ordered by name; counters correct; schema-valid | KDVP-51, -52, -53 |

### Short selling and flips

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-SHT-01 | Short 5 in Y, cover 5 in Y | PLVPSHORT: sale 5 (stock −5), purchase 5 code `A` (stock 0); `SecurityShortCount=1` | KDVP-10, -12, -17, -19 |
| S-SHT-02 | Short in Y−1, cover in Y | In Y's return | KDVP-01 |
| S-SHT-03 | Short in Y, not covered | No list | KDVP-01 |
| S-SHT-04 | Long 100, sell 150 (flip), cover 50 later in Y | PLVP: purchase 100, sale 100. PLVPSHORT: sale 50, purchase 50 | LED-21 |
| S-SHT-05 | Short 50, buy 80 (flip to long 30), sell 30 in Y | PLVPSHORT: sale 50, purchase 50. PLVP: purchase 30, sale 30 | LED-21 |
| S-SHT-06 | Flip trade reported by IBKR with `C;O` and with plain `C` (two accounts) | Same result | LED-21 |
| S-SHT-07 | Partial cover: short 10, cover 4 in Y | Sale 10 (−10), purchase 4 (−6) | KDVP-19 |

### Multiple accounts, migration, transfers

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-ACC-01 | Bought in account A (IB-UK), migrated, sold in account B (IB-CE); Lot in B references A's transactionID | Purchase from A's trade, sale from B | LED-70, IN-06 |
| S-ACC-02 | Same instrument bought in A (older) and B (newer), sold from B | FIFO consumes A's lot first; warning that IBKR matched differently | LED-22, LED-40 |
| S-ACC-03 | Internal transfer rows between A and B | No effect | LED-70 |
| S-ACC-04 | ACATS transfer in, with `[[lot]]` data; later sale | Purchase from `[[lot]]` with its method code | LED-71 |
| S-ACC-05 | ACATS transfer in, no data, later sale without Lot rows | Incomplete | LED-71, LED-26 |
| S-ACC-06 | Transfer out of 10 of 30 shares | Oldest 10 leave the ledger; warning | LED-72 |
| S-ACC-07 | Gift received entered as `[[lot]]` method `G` with `gift_tax_eur` | Purchase row `F2=G`, `F5` = tax | LED-73, KDVP-14 |

## C. Corporate actions

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-CA-01 | Buy 10@100, split 2 for 1, sell 20@60 | Purchase 20@50 with the original date; sale 20 | LED-50 |
| S-CA-02 | Same split present in two reports / two statements | Applied once (20@50) | LED-50 |
| S-CA-03 | Reverse split 1 for 10 with new ISIN (`.OLD` leg + new conid) | One list under the new ISIN; purchase restated ÷10, price ×10 | LED-50, LED-02 |
| S-CA-04 | Split ratio "100000 FOR 103170" | Exact rational restatement | LED-50 |
| S-CA-05 | Split 3 for 2 with fractional result and `FracShare` sale of 0.5 | Sale row 0.5 from the oldest lot | LED-51 |
| S-CA-06 | Trade before the split on the split day; trade after | Only pre-split lots restated | LED-50 |
| S-CA-07 | Company name with parentheses in the split description | Parsed | LED-50 |
| S-CA-08 | Split row with date-only `dateTime` | Parsed (date is enough) | LED-50, IN-07 |
| S-CA-09 | Unparseable corporate action followed by a valid split | Split applied; first one reported | LED-67 |
| S-CA-10 | Split while short | Short lot restated | LED-50 |
| S-CA-11 | ISIN change A→B, later B→C; bought as A, sold as C | One list labelled with ISIN C | LED-52, LED-02, LED-03 |
| S-CA-12 | Symbol rename with stable conid (OLD→NEW) | One list, latest symbol | LED-01, LED-03 |
| S-CA-13 | Tender to `.TEN` line and back | No rows; lots intact | LED-53 |
| S-CA-14 | Spin-off: 4 shares of NEW received; sold in Y | NEW list: purchase 4 @ 0, date of spin-off, code `H`; sale | LED-54, OQ-09a |
| S-CA-15 | Spin-off booked as two rows of the same action | Quantities summed | LED-54 |
| S-CA-16 | Stock dividend 2 shares, value 120.00 USD, with US tax row 18.00; sold in Y+1 | Y: no Doh-Div row; LED-55 message with value and tax; no DIV-13. Y+1: purchase 2 @ 0, code `D` | LED-55, DIV-05, KDVP-16, OQ-09b |
| S-CA-16a | One payment (same actionID): cash 24.00 USD + shares worth 72.00 USD, tax 12.00 USD | Doh-Div row 24.00 USD with tax 3.00 USD (24/96 of 12.00); message names 72.00 and 9.00 USD | LED-55, DIV-05 |
| S-CA-16b | As S-CA-16 with `stock_dividend = "dividend"` | Y: Doh-Div row at 120.00 USD with tax 18.00. Y+1: purchase @ value/qty, code `H` | LED-55, DIV-05, OQ-09b |
| S-CA-17 | Cash merger at USD 95 per share | Sale row at 95 ÷ rate on the effective date | LED-56 |
| S-CA-18 | Stock merger 1 NEW for 5 OLD | OLD: sale at received value; NEW: purchase code `E` at that value | LED-57 |
| S-CA-19 | Cash + stock merger | Disposal value = cash + stock value | LED-58 |
| S-CA-20 | Rights issue, rights sold | Rights list: purchase @ 0 code `H`, sale | LED-59 |
| S-CA-21 | Rights exercised into shares, shares sold | Shares: purchase at subscription price, code `C` | LED-60, OQ-09c |
| S-CA-22 | Rights lapsed | Nothing | LED-61, OQ-09c |
| S-CA-23 | Delisted worthless | Not reported; manual message; exit 1 | LED-62, OQ-09d |
| S-CA-24 | Return-of-capital cash row | Not on Doh-Div; manual | LED-63, OQ-09e |
| S-CA-25 | Unknown action type `GV` on an instrument sold in Y | Instrument manual; other instruments unaffected | LED-66 |
| S-CA-26 | Correction rows that cancel (−50000, +40000 on one leg) | Netted | chapter 02 §5 |

## D. Wash sale reporting

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-WS-01 | Loss sale of 25; 20 bought 26 days later | Warning: 20 disallowed, 5 allowed; XML unchanged | KDVP-40 |
| S-WS-02 | Whole holding sold at a loss, bought 10 days before, nothing after | No warning | KDVP-40 |
| S-WS-03 | Loss sale 20 Dec Y, repurchase 5 Jan Y+1, Y+1 report present / absent | Warning; or note that it could not be checked | KDVP-40, -41 |
| S-WS-04 | Gain sale with repurchase | No warning | KDVP-40 |
| S-WS-05 | FURS examples 1–23 from the wash-sale brochure | Same disallowed quantities | KDVP-40 |

## E. Derivatives (LED, IFI)

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-OPT-01 | Buy 1 call @2 (×100), sell @3 in Y, USD | PLIFI type 03: purchase qty 1, unit 200 ÷ rate, `F2=A`, `F9=false`; sale unit 300 ÷ rate; stock 1 → 0 | IFI-10, -11, -20, -22, -23, -24 |
| S-OPT-02 | Sell to open 1 put, buy to close | PLIFIShort: sale (stock −1, `F9=false`), purchase `F5=A` (stock 0) | IFI-21 |
| S-OPT-03 | Written option opened in Y−1, closed in Y | In Y | IFI-01 |
| S-OPT-04 | Long option expires worthless (`Ep`) | Sale row at `0.0000` on the expiry date | IFI-30, OQ-02 |
| S-OPT-05 | Short option expires worthless | Purchase row at `0.0000` | IFI-30, OQ-02 |
| S-OPT-06 | `option_expiry="ignore"` | No closing row; list omitted | IFI-30 |
| S-OPT-07 | Long call exercised: option row price 0 `Ex`, stock BookTrade buy at strike; shares sold in Y | D-IFI: sale at 0. KDVP: purchase at strike, code `B` | IFI-31, LED-83, OQ-03 |
| S-OPT-08 | Short put assigned: shares bought at strike | D-IFI short: purchase at 0. KDVP lot at strike | IFI-31, OQ-03 |
| S-OPT-09 | Short call assigned against a long position | D-IFI short closed at 0; KDVP sale at strike | IFI-31, OQ-03 |
| S-OPT-10 | Each `option_exercise` policy | As IFI-31 describes | IFI-31, OQ-03 |
| S-OPT-11 | Cash-settled index option exercised; settlement 274 USD in OptionEAE | Closing row at 274 ÷ rate, not 0 | IFI-32 |
| S-OPT-12 | Same without any settlement amount | Manual; no list; exit 1 | IFI-32, LED-84 |
| S-OPT-13 | Option symbol longer than 10 characters | `Code` omitted, `Name` set | IFI-12 |
| S-OPT-14 | Two option series on one underlying | Two lists | LED-05 |
| S-OPT-15 | Option flip: long 1, sell 3 | Long list closed; short list opened with 2 | IFI-10, LED-21 |
| S-OPT-16 | Split of the underlying adjusts the option (new conid, quantity ×2, strike ÷2) | One list; lots restated; no disposal | LED-65, OQ-16 |
| S-FUT-01 | Long ES future: buy @4700, sell @4750, multiplier 50, USD | Type 01; unit values 235000 and 237500 ÷ their rates; `F9=true` | IFI-11, -23, -24, OQ-04 |
| S-FUT-02 | Short future opened and closed | PLIFIShort, `F9=true` on the opening sale | IFI-21, -24 |
| S-FUT-03 | Roll from March to June contract | Two instruments; March list closed | LED-86 |
| S-FUT-04 | Futures option (`FOP`) long and short | Type 03 on both lists | IFI-11 |
| S-CFD-01 | Long CFD | Type 02, `F9=true`, contract value | IFI-11, -24 |
| S-CFD-02 | CFD financing paid and dividend adjustment received | Paid: ignored. Received: Doh-Obr type 8 | LED-87, OBR-40 |
| S-IFI-01 | `WAR`; `IOPT`; ETN via override | Types 04, 03, 04 | LED-10, OQ-05, OQ-06 |
| S-IFI-02 | Derivative lot acquired before 15 July 2008 | Skipped with message | IFI-03 |
| S-IFI-03 | Type names | Exact strings with diacritics | IFI-11 |
| S-IFI-04 | Several lists | Ordered; schema-valid; period = calendar year | IFI-40, -41, -42 |

## F. Dividends (DIV)

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-DIV-01 | USD dividend 24.00 with −3.60 tax, same actionID | Row: value 24 ÷ rate, tax 3.60 ÷ rate, type 1, payer data, treaty text for US | DIV-10, -20, -30…-39 |
| S-DIV-02 | Dividend dated Y−1 or Y+1 | Not in Y | DIV-01 |
| S-DIV-03 | Tax correction (+refund, −recharge) in the Y+1 report with the original date | Net tax on the Y row | DIV-12 |
| S-DIV-04 | Group: dividend, tax, tax reversal, new tax | Net of the three tax rows | DIV-12 |
| S-DIV-05 | Dividend + reversal + re-issued dividend (same actionID) | One row with the net amount | DIV-11 |
| S-DIV-06 | Dividend fully reversed | No row | DIV-11 |
| S-DIV-07 | Negative dividend with no original | No row | DIV-11 |
| S-DIV-08 | No actionID (old report): two dividends of one company on one day (ordinary + bonus) with their tax rows | Each tax joins the dividend with the matching description; one merged row | DIV-10, -21 |
| S-DIV-09 | Tax row with no dividend anywhere | Message; run continues; other rows written | DIV-13 |
| S-DIV-10 | Tax row whose dividend is in a file listed later | Matched | IN-02, DIV-10 |
| S-DIV-11 | Net tax refund larger than tax | Tax 0.00 with message | DIV-12 |
| S-DIV-12 | Two dividends of the same payer on the same day | One row (sums) | DIV-21 |
| S-DIV-13 | Dividend and payment in lieu, same company and day | One row | DIV-02, -21, OQ-18 |
| S-DIV-14 | Dividend of 0.004 EUR | Omitted | DIV-22 |
| S-DIV-15 | 30 % US tax withheld | Actual written; message about the 15 % treaty cap | DIV-14, OQ-20 |
| S-DIV-16 | Country without treaty (BR, HK) | `ReliefStatement` empty | DIV-39 |
| S-DIV-17 | Payer unknown | Name = description, address fallback, country from ISIN; listed in messages | DIV-32…-34, DIV-42 |
| S-DIV-18 | ETF distribution; ETF configured `distribution="interest"` | Type 4; or Doh-Obr type 7 instead | DIV-04, OBR-41, OQ-19 |
| S-DIV-19 | Irish-domiciled company with US tax withheld | `PayerCountry=IE`, `SourceCountry=US` | DIV-38, OQ-22 |
| S-DIV-20 | Dividend on a Saturday date | Fallback rate | IN-42 |
| S-DIV-21 | EUR dividend | Not converted | DIV-20 |
| S-DIV-22 | Dividend with "- FEE" row | Fee ignored | DIV-06 |
| S-DIV-23 | Tax number of 20 characters | Written in full | DIV-31, OQ-21 |
| S-DIV-24 | No dividends | No file | DIV-41 |
| S-DIV-25 | Document structure | `Dividend` siblings of `Doh_Div`; schema-valid; ordered by date | DIV-40, -41, -23 |
| S-DIV-26 | Y+1 report missing | Message | DIV-15 |

## G. Interest (OBR)

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-OBR-01 | USD credit interest 12.00 on account under IB-IE | Row: payer IB Ireland data, type 4, value ÷ rate, tax 0.00, `Country2=IE` | OBR-01, -12, -50, OQ-24 |
| S-OBR-02 | SYEP interest row and positive "CYEP INCOME" Broker Fees row | Both reported as interest | OBR-02, OQ-25 |
| S-OBR-03 | Negative Broker Fees row and Broker Interest Paid on the same day as interest | Not netted, not reported | OBR-05 |
| S-OBR-04 | "WITHHOLDING @ 20% ON CREDIT INT FOR MAY-2026" booked on another day than the May interest | Attached to the May interest row | OBR-10 |
| S-OBR-05 | Two tax rows for one interest (charge and partial refund) | Net | OBR-10 |
| S-OBR-06 | Tax row with no interest | Message | OBR-11 |
| S-OBR-07 | Interest on the same day in two accounts under different entities | Two rows, each with its payer | OBR-21 |
| S-OBR-08 | USD and EUR interest, same day, same payer | One row; each converted at that day's rate | OBR-21 |
| S-OBR-09 | Interest dated the 1st of a month with no list that day | Previous month's last rate | OBR-20, IN-42 |
| S-OBR-10 | Account under IB-CE in July 2024 and IB-IE in September 2024 | Payer per statement entity | OBR-12 |
| S-OBR-11 | Unknown entity code | Row with code as name; message | OBR-12 |
| S-OBR-12 | Bond coupon | Type 2, payer = issuer | OBR-03 |
| S-OBR-13 | T-bill bought and redeemed with `[[bond]]` data (FURS example: discount 34.93, 364 days, held 344) | Interest 33.01, type 8 | OBR-30, OQ-27 |
| S-OBR-14 | T-bill without `[[bond]]` data | Manual; exit 1 | OBR-30 |
| S-OBR-15 | Bond sold at a gain | Nothing on KDVP or D-IFI | LED-10i, OBR-31 |
| S-OBR-16 | No interest | No file | OBR-52 |
| S-OBR-17 | Document structure | `Interest` children of `Doh_Obr`; no header workflow; schema-valid | OBR-51, -52 |
| S-OBR-18 | Interest of 0.004 EUR | Omitted | OBR-22 |

## H. Outputs, preview, messages (CLI)

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-OUT-01 | Mixed year with all four forms | Four schema-valid files, `porocilo.csv/html`, `opozorila.txt`, summary; exit 0 | CLI-15…-22 |
| S-OUT-02 | Run twice | Byte-identical files | CLI-23 |
| S-OUT-03 | Audit line for a USD purchase after a split | Original price, currency, rate, rate date, EUR, source transactionID, "split" note | CLI-20 |
| S-OUT-04 | Year with an incomplete instrument | Other forms written; exit 1; message names the instrument | CLI-07, CLI-30 |
| S-OUT-05 | Non-ASCII taxpayer name and company names with `&` | Correct UTF-8 and escaping | CLI-15 |
| S-PRE-01 | `--preview` for the current year | Dates shifted one year back; workflow `O`; files under `informativno/` with prefix; rates of real dates | CLI-10, -11 |
| S-PRE-02 | `--preview --year` = last year | Shift 0 | CLI-12 |
| S-PRE-03 | Preview with a 29 February trade | 28 February | CLI-12 |
| S-CHK-01 | `check` on reports with a gap between periods and without Transfers section | Lists accounts, periods, the gap and the missing section | CLI-04 |

## I. Patterns found in real reports

| ID | Given | Expected | Rules |
|---|---|---|---|
| S-RW-01 | Withholding refund + re-charge booked a year later with the dividend's actionID and a new date (also in another account after a migration) | Counted with the original dividend's year; message in the later year | DIV-10, DIV-16 |
| S-RW-02 | Spin-off and the cash-in-lieu sale of its fraction at the same second (20:25:00) | Spin-off processed first; no missing acquisition | LED-54, LED-51 |
| S-RW-03 | Credit interest in two currencies, SYEP interest and Irish withholding on one day | One row; one treaty message | OBR-13, OBR-21 |
| S-RW-04 | Dividend after an ISIN change; payer data known for the old ISIN | Payer found | IN-32, LED-02 |
| S-RW-05 | T-bill maturity booked the evening before the maturity date | Interest dated on the maturity date | OBR-30 |
| S-RW-06 | Generating an older year while newer reports exist; cache covers only that year | No download needed | IN-44 |
