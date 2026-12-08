# 04 D-IFI

Schema: `D_IFI_4.xsd`, namespace `http://edavki.durs.si/Documents/Schemas/D_IFI_4.xsd`.
Law: ZDDOIFI as amended by ZDDOIFI-B (flat 25 % from tax year 2026, no holding-period schedule, no
20-year exemption). Research: [../research/d-ifi.md](../research/d-ifi.md).

## 1. Scope

| ID | Rule | Conf. |
|---|---|---|
| IFI-01 | One popisni list per instrument of class LED-10c–10h with a taxable event in the tax year: for a long position a disposal dated in the year, for a short position a closing acquisition dated in the year. A short opened in an earlier year and closed in the tax year belongs to the tax year. | C / I |
| IFI-02 | The return is produced also when there are only losses. | C |
| IFI-03 | Instruments acquired before 15 July 2008 are outside the law; such lots are skipped with a message. | C |
| IFI-04 | No file is written when nothing qualifies. | I |

## 2. Lists

| ID | Rule | Conf. |
|---|---|---|
| IFI-10 | Long positions: `TypeId=PLIFI` with `TSubItem` rows. Short positions (written options, short futures/CFDs): `TypeId=PLIFIShort` with `TShortSubItem` rows. Rows of the two kinds are never mixed in one `TItem`. A position that flips is split (LED-21). | C |
| IFI-11 | `Type` / `TypeName` by asset class: `FUT` → `01` "terminska pogodba"; `CFD`, `FXCFD` → `02` "finančne pogodbe na razliko"; `OPT`, `FOP`, `IOPT` → `03` "opcija in certifikat"; everything else → `04` "drugo". The same mapping applies to long and short lists. Labels are written exactly, with diacritics, UTF-8. | C (codes), P (label for 03 on the short list: OQ-07) |
| IFI-12 | `Name` = instrument description. `Code` = symbol truncated to 10 characters, written only when the symbol has at most 10 characters and is unique among the document's lists; otherwise omitted. `ISIN` only when exactly 12 characters. | I |
| IFI-13 | `HasForeignTax=false`. | I |
| IFI-14 | Row scope follows the same policy as KDVP-11 (`full` or `matched`), applied to derivative lots. | P (OQ-12) |

## 3. Rows

| ID | Rule | Conf. |
|---|---|---|
| IFI-20 | Long list, acquisition (`Purchase`): `F1` date, `F2` method, `F3` quantity, `F4` unit value EUR, `F9` leverage flag. Disposal (`Sale`): `F5` date, `F6` quantity, `F7` unit value EUR. Then `F8` running stock (≥ 0). | C |
| IFI-21 | Short list, opening disposal (`Sale`): `F1` date, `F2` quantity, `F3` unit value EUR, `F9` leverage flag. Closing acquisition (`Purchase`): `F4` date, `F5` method, `F6` quantity, `F7` unit value EUR. Then `F8` running stock (≤ 0). | C |
| IFI-22 | Method code list for D-IFI: `A` purchase, `B` inheritance, `C` gift, `D` other. A trade is `A`. (The XSD annotations for this type are those of Doh-KDVP and do not apply.) | C |
| IFI-23 | Quantity = number of contracts (or units). Unit value = `tradePrice × multiplier` ÷ BS rate of the event date, without commissions. For futures and CFDs this is the full contract value; margin is irrelevant. | C |
| IFI-24 | Leverage flag `F9`, set on the opening row only: `true` for `CFD`/`FXCFD`, for `FUT`, and for leveraged certificates when configured; `false` for bought options, `FOP`, plain certificates, ETN/ETC, warrants. Written options: `false`. | C (CFD, long options), P (futures, written options: OQ-04) |
| IFI-25 | Number format: quantity 4–8 decimals; unit value 4–8 decimals; unsigned; `F8` may carry `-`. A unit value of `0.0000` is valid. | C |
| IFI-26 | Rows are chronological; opening before closing on equal timestamps. | C |

## 4. Life-cycle events

| ID | Rule | Conf. |
|---|---|---|
| IFI-30 | Option expired worthless: closing row dated on the expiry date with unit value `0.0000` (LED-82). Policy `option_expiry="disposal"` (default) or `"ignore"` (no closing row; the list is omitted if nothing else closes in the year). | P (OQ-02) |
| IFI-31 | Option exercised or assigned with physical delivery: closing row at unit value `0.0000` on that date (LED-83); the shares enter Doh-KDVP at the strike. Policy `option_exercise="close_at_zero"` (default), `"ignore"` (no D-IFI row), or `"fold_premium"` (no D-IFI row; premium adjusts the share value). | P (OQ-03) |
| IFI-32 | Cash-settled option: closing row at the settlement amount per contract ÷ rate (LED-84). Never `0` when cash was paid; manual if the amount is unknown. | I |
| IFI-33 | Futures closed, rolled or cash-settled: LED-85/86. | C |
| IFI-34 | Contract adjustments after a corporate action of the underlying: LED-65. | P (OQ-16) |

## 5. Document

| ID | Rule | Conf. |
|---|---|---|
| IFI-40 | Header as KDVP-50 plus `edp:Workflow/edp:DocumentWorkflowID=O`. Body: empty `edp:bodyContent`, then `D_IFI` with `PeriodStart=YYYY-01-01`, `PeriodEnd=YYYY-12-31`, `TelephoneNumber`, `Email`, then `TItem` elements. | C |
| IFI-41 | The file validates against `D_IFI_4.xsd`. | C |
| IFI-42 | Lists are ordered by name, long before short. | I |

## 6. Not computed by the tool

Tax (25 % flat from 2026), normalised costs (1 % + 1 %, or 0.25 % + 0.25 % with leverage, capped at
the gain) and loss offsetting within D-IFI are computed by FURS. The audit report shows an
informative estimate. Income **received** on derivatives (financing, dividend adjustments) is
interest and goes to Doh-Obr (OBR-40); amounts paid are not deductible anywhere.
