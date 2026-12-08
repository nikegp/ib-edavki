# 06 Doh-Obr

Schema: `Doh_Obr_2.xsd`, namespace `http://edavki.durs.si/Documents/Schemas/Doh_Obr_2.xsd`.
Research: [../research/doh-div-obr.md](../research/doh-div-obr.md).

Interest paid by Interactive Brokers is declared on Doh-Obr and taxed at 25 %; the 1,000 EUR
allowance for bank deposits does not apply (FURS Q&A names IB Central Europe and IB Ireland).

## 1. Which rows are interest

| ID | IBKR rows | Treatment | Type | Conf. |
|---|---|---|---|---|
| OBR-01 | `Broker Interest Received`, credit interest on cash ("ccy CREDIT INT FOR MMM-YYYY") | Interest paid by the IB entity of the account | `4` | C (taxable), P (code: OQ-24) |
| OBR-02 | Securities-lending income: `Broker Interest Received` "(SYEP) INTEREST", and positive `Broker Fees` rows whose description contains "SYEP" or "CYEP" | Interest paid by the IB entity | `4` | P (OQ-25) |
| OBR-03 | `Bond Interest Received` (coupons) | Interest paid by the bond issuer | `2` | C |
| OBR-04 | Distributions of instruments configured as interest-paying funds | Interest, payer = the fund | `7` | C |
| OBR-05 | `Broker Interest Paid`, negative `Broker Fees`, `Bond Interest Paid` (accrued interest bought), other fees | Not reported, never netted against income | — | I |
| OBR-06 | Accrued interest received when selling a bond | Manual: listed in the messages | — | P (OQ-26) |
| OBR-08 | Accrued interest paid when buying a bond (`Bond Interest Paid`, or `accruedInt` on the purchase trade) | Not deducted; a warning names the bond, the purchase date, the amount in original currency and in EUR, and the coupon it relates to | — | P (OQ-31) |
| OBR-09 | Report lacks `Bond Interest Received` rows while the ledger holds a coupon bond over a coupon date | Warning that coupons are missing and which Flex option to enable | — | I |
| OBR-07 | Only rows dated in the tax year (date part of `dateTime`; date the interest was credited). | C |

## 2. Withholding tax on interest

| ID | Rule | Conf. |
|---|---|---|
| OBR-10 | A `Withholding Tax` row without a security (`conid` empty) belongs to interest. It is attached to the interest row of the same account and currency whose description names the same month ("… FOR MMM-YYYY") and the same kind ("ON CREDIT INT" → the "CREDIT INT" row, not the SYEP row of that month). The tax row is often dated a day after the interest. If no month can be read, it goes to the interest row of the same account, currency and nearest earlier date. Several tax rows (corrections, refunds) accumulate on the same interest row. | I (real data) |
| OBR-13 | Foreign tax on interest above the treaty rate (Irish 20 % withheld by IB Ireland, treaty 5 %): the actual amount is written and a message states the creditable 5 % and that the excess is reclaimed from the Irish Revenue (form IC7 via IBKR). | P (OQ-20) |
| OBR-11 | A tax row that cannot be attached is reported in the messages; it never stops the run. | I |
| OBR-12 | The payer of broker interest is the IB entity that carried the account at the time: `AccountInformation.ibEntity` of the statement containing the row, resolved against the bundled entity table (valid-from/to dates; IB Central Europe merged into IB Ireland on 1 August 2024). Unknown entity: the row is written with the entity code as name and reported as missing payer data. | C / I |

## 3. Conversion and merging

| ID | Rule | Conf. |
|---|---|---|
| OBR-20 | Each amount is converted at the BS rate of its own date (IN-41, IN-42), using the same rate lookup as every other form. | C |
| OBR-21 | After conversion, rows with the same date, payer and type are merged (sums of value and tax). Rows of different payers (different IB entities or accounts under different entities) are never merged. | C (portal rule) |
| OBR-22 | Rounded to 2 decimals after merging; rows with value ≤ 0 are omitted; foreign tax is capped at the value with a message. | C |
| OBR-23 | Ordered by date, then payer. | I |

## 4. Bonds and bills

| ID | Rule | Conf. |
|---|---|---|
| OBR-30 | Discounted securities (`BILL`, zero-coupon bonds) sold or redeemed in the tax year: interest = (redemption or sale amount − purchase price) for the FIFO-matched quantity, in the instrument currency, converted at the BS rate of the redemption/sale date. Redemption comes from the `TM`/`BM` corporate action (`proceeds`); its date is the instrument's maturity date when that is within 7 days after the action (IBKR books the action the evening before the payment). Type `8`, payer = issuer (from SecurityInfo, e.g. US Treasury), `Country2` = issuer country. A negative result is not reported (message). A `[[bond]]` entry is not needed. | Owner decision (OQ-27) |
| OBR-31 | Coupon bonds: only coupons received are reported (OBR-03). Price gains are not taxed and not reported. | C |

## 5. Income from derivatives

| ID | Rule | Conf. |
|---|---|---|
| OBR-40 | Financing interest and dividend adjustments **received** on CFDs and other derivatives (cash rows of type `Dividends` / `Payment In Lieu Of Dividends` / `Broker Interest Received` whose `assetCategory` is `CFD`) are interest, type `8`, payer = the IB entity. They are not dividends. Amounts paid are not reported. | C (taxed as interest), I (type, detection) |
| OBR-41 | Fund distributions "in the form of interest" (money-market funds, and funds the user configures so): type `7`, payer = the fund (reference data as for dividends). | C |

## 6. Row content and document

| ID | Rule | Conf. |
|---|---|---|
| OBR-50 | `Interest`: `Date`, `IdentificationNumber` (max 30 characters), `Name`, `Address`, `Country` (payer, ISO-2), `Type`, `Value`, `ForeignTax` (`0.00` when none), `Country2` (source country = payer country; for coupons the issuer country), `ReliefStatement` (as DIV-39 using the interest article; else omitted). `TaxNumber` is never written for foreign payers. | C |
| OBR-51 | Header: `edp:taxpayer` only (no `edp:Workflow`). Body: empty `edp:bodyContent`, then `Doh_Obr` with `SelfReport=false`, `WfTypeU=false`, `Period`, `DocumentWorkflowID=O`, `Email`, `TelephoneNumber`, `ResidentOfRepublicOfSlovenia`, `Country`, then the `Interest` rows as children of `Doh_Obr`. | C |
| OBR-52 | The file validates against `Doh_Obr_2.xsd`. No file is written when there are no rows. | C / I |
