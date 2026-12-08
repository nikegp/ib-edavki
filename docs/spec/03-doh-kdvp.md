# 03 Doh-KDVP

Schema: `Doh_KDVP_9.xsd`, namespace `http://edavki.durs.si/Documents/Schemas/Doh_KDVP_9.xsd`.
Research: [../research/doh-kdvp.md](../research/doh-kdvp.md).

## 1. Scope

| ID | Rule | Conf. |
|---|---|---|
| KDVP-01 | The return contains one popisni list per instrument of class LED-10a/10b that had at least one **taxable event of the tax year**: for a long position a disposal dated in the year; for a short position a covering acquisition dated in the year. | C |
| KDVP-02 | The return is produced also when every disposal is a loss or the result is zero. | C |
| KDVP-03 | Instruments with no taxable event in the year produce no list, even if bought in the year. | C |
| KDVP-04 | Debt securities, derivatives and exempt lots (LED-27) never appear. | C |
| KDVP-05 | If no instrument qualifies, no Doh-KDVP file is written and the summary says so. | I |

## 2. Lists and rows

| ID | Rule | Conf. |
|---|---|---|
| KDVP-10 | Long positions use `InventoryListType=PLVP` with element `Securities`; short positions use `PLVPSHORT` with `SecuritiesShort`. An instrument that was both long and short in the listed history gets two lists. | C |
| KDVP-11 | **Rows of a PLVP list** (default policy `kdvp_rows="full"`): (a) one purchase row per lot open at the start of the tax year, with its original acquisition date and the **remaining** quantity; (b) lots acquired earlier and fully consumed by this year's disposals are covered by (a); (c) every acquisition and every disposal dated in the tax year. Rows are in chronological order (date, then time, then transactionID); an acquisition precedes a disposal with the same timestamp. Policy `kdvp_rows="matched"` lists only the acquisitions consumed by the year's disposals (quantity = consumed part) followed chronologically by the disposals, so the final stock is 0. | P (OQ-12) |
| KDVP-12 | Running stock `F8` after each row = stock before + acquired − disposed. On PLVP it is never negative; on PLVPSHORT it is never positive (a sale makes it negative, the covering purchase brings it back toward 0). The final stock need not be 0 under `full`. | C (long), P (short sign, OQ-15) |
| KDVP-13 | `Row/ID` is the 0-based sequence number within the list. | I |
| KDVP-14 | Purchase row: `F1` date, `F2` method, `F3` quantity, `F4` unit value in EUR, `F5` gift/inheritance tax (`0.0000` unless a `[[lot]]` supplies it). `F11` is not written. | C |
| KDVP-15 | Sale row: `F6` date, `F7` quantity, `F9` unit value in EUR. `F10` is not written. The tool detects wash-sale situations itself and reports them (KDVP-40). | C (fields), P (F10, OQ-08) |
| KDVP-16 | `F2` on PLVP: `B` purchase; `D` capital increase from company funds and stock dividends (LED-55); `E` exchange in a merger (LED-57/58); `C` subscription (LED-60); `F` inheritance; `G` gift; `H` other (spin-off, rights received, stock dividend under `stock_dividend = "dividend"`, employee plan unless configured). Shares bought through option exercise or assignment are `B` (a purchase at the strike). | C (list), P (choice of H, OQ-17) |
| KDVP-17 | `F2` on PLVPSHORT uses the short code list: `A` purchase, `B` inheritance, `C` gift, `D` other. A covering purchase is `A`. | C |
| KDVP-18 | All quantities and unit values are unsigned. Direction is expressed only by the `Purchase`/`Sale` element. | C |
| KDVP-19 | PLVPSHORT rows: each short sale (`Sale`: `F6`, `F7`, `F9`) and each covering purchase (`Purchase`: `F1`–`F5`), chronological. Rows listed: short lots open at the start of the year (remaining quantity), plus the year's sales and covers. | C |
| KDVP-20 | Unit values: trade price × multiplier ÷ BS rate of the trade date (IN-41), no commissions. EUR trades are not converted. | C |
| KDVP-21 | Number format: quantity with 4 to 8 decimals (trailing zeros beyond the 4th removed); unit value with 4 to 8 decimals; `F5` with 4 decimals; `.` separator; no sign, no exponent, no grouping. | C |

## 3. List header

| ID | Rule | Conf. |
|---|---|---|
| KDVP-30 | `KDVPItem/Name` and `Securities/Name`: instrument description (LED-03), max 100 characters; if empty, the symbol; never missing. | C |
| KDVP-31 | `ISIN` when known (12 characters); `Code` = symbol truncated to 10 characters. | C |
| KDVP-32 | `IsFond` per LED-10a/10b. | P (OQ-01) |
| KDVP-33 | `HasForeignTax=false`, `HasLossTransfer=false`, `ForeignTransfer=false`, `TaxDecreaseConformance=false`. | C |
| KDVP-34 | List names are unique within the document: if two lists would carry the same `Name`, the ISIN or symbol is appended in parentheses. | I |

## 4. Wash-sale report

| ID | Rule | Conf. |
|---|---|---|
| KDVP-40 | For every loss-making disposal the tool checks for acquisitions of the same instrument within 30 days before or after (61-day window), across year boundaries when the data is available, following the FURS method: quantitative, chronological, and not applied when the whole holding was sold and nothing was bought within 30 days after. Affected sales are listed in the messages with the disallowed quantity. The XML is not changed (FURS applies the rule in assessment). | C (rule), P (OQ-08) |
| KDVP-41 | If the tax-year+1 report is not among the inputs, the messages state that purchases in January after a December loss sale could not be checked. | I |

## 5. Document

| ID | Rule | Conf. |
|---|---|---|
| KDVP-50 | `edp:Header/edp:taxpayer`: `taxNumber`, `taxpayerType=FO`, `name`, `address1`, `city`, `postNumber`, `postName`. Then `edp:AttachmentList`, `edp:Signatures` (empty), `body` with empty `edp:bodyContent` and `Doh_KDVP`. | C |
| KDVP-51 | `KDVP`: `DocumentWorkflowID=O`, `Year`, `PeriodStart=YYYY-01-01`, `PeriodEnd=YYYY-12-31`, `IsResident` from configuration, `TelephoneNumber`, the five required counters (`SecurityCount` = number of PLVP lists, `SecurityShortCount` = number of PLVPSHORT lists, the others 0), `Email`. Element order as in the schema. | C |
| KDVP-52 | The file validates against `Doh_KDVP_9.xsd`. Encoding UTF-8. | C |
| KDVP-53 | Lists are ordered by instrument name, long lists before short lists. | I |

## 6. What the tool does not compute

Tax, normalised costs (1 % + 1 %, capped), holding-period rates and loss offsetting are computed by
FURS. The audit report (CLI-20) shows an *informative* estimate per disposal: FIFO-matched gain,
holding period, rate (25 % under 5 years, 20 % from 5, 15 % from 10, exempt from 15) and normalised
costs, clearly labelled as an estimate.
