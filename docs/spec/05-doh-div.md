# 05 Doh-Div

Schema: `Doh_Div_3.xsd`, namespace `http://edavki.durs.si/Documents/Schemas/Doh_Div_3.xsd`.
Research: [../research/doh-div-obr.md](../research/doh-div-obr.md).

## 1. Which rows are dividends

| ID | Rule | Conf. |
|---|---|---|
| DIV-01 | CashTransactions of type `Dividends` and `Payment In Lieu Of Dividends` whose date (date part of `dateTime`) lies in the tax year are dividend candidates, whichever report contains them. | C |
| DIV-02 | Payments in lieu are reported as dividends of the underlying company. | P (OQ-18) |
| DIV-03 | A row whose description marks it as return of capital is not a dividend (LED-63, manual). | P (OQ-09e) |
| DIV-04 | Distributions of instruments classified as funds (LED-10b) are dividends of type `4`; if the instrument is configured `distribution="interest"` or `treat_as="money_market_fund"`, they are interest (OBR-41) and not on Doh-Div. All other dividends are type `1`. | C (rule), P (bond ETFs: OQ-19) |
| DIV-05 | Stock dividends (LED-55) are not dividends. Withholding tax booked against the payment is split by value between the cash part (credited on the cash dividend's row) and the shares (not credited; stated in the LED-55 message); a payment made only in shares produces no row. With `stock_dividend = "dividend"` they produce a dividend row at market value with the whole tax. | P (OQ-09b, owner) |
| DIV-06 | Fees booked against a dividend (`Other Fees` "… - FEE", ADR fees) are not deducted and not reported. | I |

## 2. Grouping, reversals, withholding tax

| ID | Rule | Conf. |
|---|---|---|
| DIV-10 | Rows that share an `actionID` form one **payment group**: its dividend rows, payment-in-lieu rows and withholding-tax rows, whatever their dates and accounts (real reports contain withholding corrections booked a year later, with the original `actionID` but the correction's own date, sometimes in the new account after a migration). The group belongs to the year of its dividend. Without `actionID` (old reports) a group is formed from rows with the same instrument and date; a tax row joins the dividend whose description it starts with (description up to " - xx TAX"), else the only dividend of that instrument and date. | C (real data), I (fallback) |
| DIV-11 | Gross amount of a group = sum of its dividend and payment-in-lieu amounts, including negative reversal rows. A group whose gross is ≤ 0 is dropped (fully reversed). | I |
| DIV-12 | Foreign tax of a group = −(sum of its `Withholding Tax` amounts), i.e. tax withheld minus refunds, including corrections reported in later statements with the original date. If the net is negative it is reported as 0 and a message explains the refund. | C (date), I (net) |
| DIV-13 | A withholding-tax row that cannot be placed in any group is reported in the messages with its description and amount; processing continues. It never aborts the run and never depends on file order. | I |
| DIV-14 | If the foreign tax exceeds the treaty rate for the source country (bundled treaty table), the actual amount is still written and a message states the creditable share and that the excess must be reclaimed abroad. | P (OQ-20) |
| DIV-15 | If the tax-year+1 report is absent, the messages state that late withholding corrections may be missing. | I |
| DIV-16 | A withholding row dated in the tax year whose group's dividend is in an earlier year is counted with that dividend (for the earlier year) and listed in the messages, because the earlier return may need a correction (OQ-29). | I (real data) |

## 3. Conversion and merging

| ID | Rule | Conf. |
|---|---|---|
| DIV-20 | Gross and foreign tax are converted to EUR at the BS rate of the dividend's date (the same date for the tax, whenever the tax row was booked). | C |
| DIV-21 | After conversion, groups with the same date, same payer (identification number, else name), same type and same source country are merged into one row (sums). eDavki rejects two rows with the same payer identification number and date. | C (portal rule) |
| DIV-22 | Rows are rounded to 2 decimals after merging. A row whose rounded value is ≤ 0 is omitted. Foreign tax is never written larger than the value; if it would be, it is capped at the value with a message. | C |
| DIV-23 | Rows are ordered by date, then payer name. | I |

## 4. Row content

| ID | Field | Rule | Conf. |
|---|---|---|---|
| DIV-30 | `Date` | Date the dividend was received (date part of `dateTime`). For stock dividends the effective date of the action. | C |
| DIV-31 | `PayerIdentificationNumber` | Payer's tax or registration number from reference data, written as stored; omitted when unknown. | C, P (length: OQ-21) |
| DIV-32 | `PayerName` | Company name from reference data; fallback: the instrument description; last fallback: the symbol. Mandatory. | C |
| DIV-33 | `PayerAddress` | From reference data. When unknown the row is still written with the country name as address and the payer is listed under "missing payer data" in the messages. | C (mandatory), I (fallback) |
| DIV-34 | `PayerCountry` | ISO-2 country of the payer's seat: reference data, else `issuerCountryCode`, else the ISIN prefix. | C |
| DIV-35 | `Type` | `1` or `4` (DIV-04). | C |
| DIV-36 | `Value` | Gross EUR, 2 decimals, > 0. | C |
| DIV-37 | `ForeignTax` | EUR, 2 decimals; `0.00` when none. | C |
| DIV-38 | `SourceCountry` | Country that levied the withholding tax (the "xx TAX" suffix of the tax row) when there is one; else the payer country. | P (OQ-22) |
| DIV-39 | `ReliefStatement` | When foreign tax > 0 and a treaty with the source country applies: `"<MP reference>, <paragraph> odstavek <article>. člena"` from the bundled table (max 100 characters). Otherwise the element is written empty. | P (OQ-23) |

## 5. Document

| ID | Rule | Conf. |
|---|---|---|
| DIV-40 | Header: `edp:taxpayer` (as KDVP-50), `edp:Workflow/edp:DocumentWorkflowID=O`. Body: `Doh_Div` with `Period` (tax year), `EmailAddress`, `PhoneNumber`, `ResidentCountry`, `IsResident`, `SelfReport=false`, `WfTypeU=false`; then the `Dividend` elements as **siblings** of `Doh_Div`. | C |
| DIV-41 | The file validates against `Doh_Div_3.xsd`. No file is written when there are no rows. | C / I |
| DIV-42 | Messages list every payer without reference data (symbol, ISIN, conid) so the user can add `[[company]]` entries. | I |
