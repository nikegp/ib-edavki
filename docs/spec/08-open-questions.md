# 08 Open questions

Questions the official sources do not settle. For each: what is known, the options, and the
**interim default** the tool uses until the owner decides. Tests for the affected rules are marked
*pending* in the test suite and reference the question ID. Where more than one answer is
implementable, the choice is a key in `[options]` of the configuration.

Rule for interim defaults: follow a published FURS source when one exists; otherwise choose the
reading that does not understate tax; otherwise keep what the pre-rewrite tool did.

## Decided by the owner (2026-12-08)

These are no longer pending. Tests for them are normal tests, not pending ones. The alternatives
stay available as `[options]` switches.

| Question | Decision |
|---|---|
| OQ-02 option expired worthless | closing row at unit value 0 on the expiry date |
| OQ-03 option exercised / assigned | option closed at 0 on D-IFI; shares at the strike on Doh-KDVP |
| OQ-04 leverage flag | futures `true` (written options stay `false`, interim) |
| OQ-09a spin-off shares | cost 0, acquisition date = spin-off date, code `H` |
| OQ-09b stock dividend | not a dividend; the new shares have cost 0 (code `D`, acquired on the action date) and are taxed when sold; tax withheld on them is not credited (revised 2026-12-08; first answer was (a), kept as `stock_dividend = "dividend"`) |
| OQ-12 rows on a list | `full`: open lots + all of the year's acquisitions and disposals |
| OQ-01 ETFs / funds | `IsFond=true` for IBKR sub-category `ETF` and asset class `FUND` |
| OQ-18 payment in lieu | dividend of the company (type 1) |
| OQ-25 securities-lending income | interest on Doh-Obr |
| OQ-27 T-bill / discount security held to redemption | interest = redemption amount − purchase price (from IBKR data, no auction data needed); type 8 |

## A. Decisions that change tax or what is filed

| ID | Question | What is known | Options | Interim default |
|---|---|---|---|---|
| OQ-02 | Option expired worthless: is it a D-IFI disposal? | FURS brochure examples: value 0, loss recognised. A private FURS reply quoted on GitHub: expiry is not a disposal, no D-IFI. | (a) closing row at 0; (b) no row | (a), per the published brochure |
| OQ-03 | Option exercised / assigned into shares | No public guidance. Private FURS reply and the forwards brochure: no ZDDOIFI event, shares at strike (premium recognised nowhere). Pre-rewrite tool: option closed at 0 on D-IFI, shares at strike. Other countries fold the premium into the share value. | (a) close at 0 + shares at strike; (b) no D-IFI row + shares at strike; (c) fold premium into share value | (a) |
| OQ-04 | Leverage flag for futures and written options | Law memorandum: margin trading is leveraged and names futures. FURS futures examples compute with 1 % (not leveraged). Nothing on written options. With the flag, normalised costs are 0.25 % instead of 1 %, so tax is higher. | futures true/false; written options true/false | futures `true`; written options `false` |
| OQ-09a | Spin-off shares | Not addressed for foreign companies. Candidates: taxable division, dividend in kind, or zero-cost shares. IBKR keeps the parent's open dates. | (a) cost 0, date of spin-off; (b) dividend in kind at market value + cost = that value; (c) cost split from parent, parent dates | (a) |
| OQ-09b | Stock dividend of a foreign company | Statute taxes a distribution "in the form of shares" as a dividend; bonus shares from a capital increase have cost 0. IBKR withholds dividend tax on them. | (a) Doh-Div at market value, cost = that value; (b) no dividend, cost 0 (code D). Both tax the value once: (a) now as a dividend, (b) at sale as a gain. Using IBKR's cost (market value) without a dividend row taxes it never. Research ([../research/stock-dividends.md](../research/stock-dividends.md)): no FURS guidance or judgment on foreign stock dividends; a distribution declared in shares with no real cash alternative is closest to a capital increase from company funds (cost 0, art. 98(4)); a payment the holder could have taken fully in cash points to a dividend (art. 90(3), income made available). Example: US REIT special dividends declared entirely in shares, where the cash/stock election only reallocates the regular cash dividend (research section 11). | (b) |
| OQ-09c | Rights exercised or lapsed | Rights received have cost 0 and selling them is taxable. Exercise and lapse are not addressed. | exercise: new shares at subscription price (code C); lapse: nothing | as stated |
| OQ-09d | Delisted / worthless position removed by the broker | Abandonment is not a disposal (no loss). A payout on termination of the company is a disposal (possibly at 0) dated by the court decision. | (a) not reported; (b) disposal at 0 on the removal date | (a), listed as manual |
| OQ-09e | "Return of capital" distributions | A payout that reduces capital is a disposal (special list PLVPZOK needing resolution number, date and percentage). Broker label alone does not prove it. | (a) manual; (b) treat as dividend; (c) reduce cost basis | (a) |
| OQ-12 | Which acquisition rows belong on a list | Instructions: "every acquisition and every disposal". FURS Q&A 17: show the remaining stock of partly sold lots. Broker prefill rules: only acquisitions that close the disposals. The 30-day rule can only be assessed by FURS if later purchases are visible. | `full` (open lots + all of the year's rows) or `matched` (only consumed quantities; final stock 0) | `full` |
| OQ-18 | Payment in lieu of dividends | No FURS text. Paid by the borrower, not the company. | (a) dividend; (b) other income (different return, progressive rates) | (a), as the pre-rewrite tool |
| OQ-19 | Bond ETF / bond fund distributions | "In the form of interest" → interest; FURS gives a test only for money-market funds. | dividend type 4, or interest type 7, per instrument | dividend type 4 unless configured |
| OQ-25 | Securities-lending income (SYEP / CYEP) | No FURS text. IBKR calls it interest. | (a) interest on Doh-Obr; (b) other income | (a) |
| OQ-26 | Accrued interest received on selling a coupon bond | Statute: any compensation that is not principal is interest. No FURS example. | (a) manual; (b) report as interest type 2 | (a) |
| OQ-27 | Discount securities: method and code | FURS example is a straight-line day count; statute says constant yield. Type 2 or 8 not stated. | straight-line / constant yield; type 2 / 8 | straight-line, type 8 |
| OQ-31 | Accrued (vmesne) interest **paid** when buying a coupon bond. ZDoh-2 art. 87 taxes the coupon received; no line for interest paid; bond gains are exempt so it is not a KDVP cost either. **Undecided**: no FURS guidance yet. | (a) full coupon; (b) coupon minus accrued interest paid, from the next coupon of the same bond | (a) full coupon, plus a warning that shows the accrued interest paid, its date and bond, so it can be adjusted by hand |
| OQ-28 | Spot commodities, crypto, physically deliverable commodity futures | Physically settled commodity derivatives are outside ZDDOIFI; classification of deliverable exchange futures closed before delivery is not addressed. | manual, or include futures as type 01 | futures: type 01; `CMDTY`/`CRYPTO`: manual |

## B. Presentation questions (same tax, affect what eDavki shows or accepts)

| ID | Question | Interim default |
|---|---|---|
| OQ-01 | `IsFond` for ETFs. FURS treats fund shares as investment coupons; nothing ETF-specific. | `true` for IBKR sub-category `ETF` and asset class `FUND` |
| OQ-05 | Company-issued warrants (`WAR`): D-IFI or Doh-KDVP | D-IFI type 04 |
| OQ-06 | Type code for ETN/ETC, and how to detect them among `STK` rows | type 04; detection by override |
| OQ-07 | `TypeName` of type 03 on the short list: "opcija" (paper form) or "opcija in certifikat" (imports today) | "opcija in certifikat" |
| OQ-08 | Meaning of `F10` and whether to write it; presentation of partly disallowed losses | not written; wash-sale candidates reported in messages |
| OQ-10 | "Istovrstni kapital": same ISIN on two exchanges; share vs ADR | same ISIN = one instrument; ADR separate |
| OQ-11 | `DocumentWorkflowID` letters. `O` = original and `P` = correction are documented for Doh-Div/Doh-Obr. `I` (written by the pre-rewrite tool's test mode) is described by a secondary source as *samoprijava*. | always `O`; a `--correction` switch writing `P` is deferred until confirmed for all four forms |
| OQ-13 | A sale consuming both exempt (15+ years) and taxable lots | exempt part omitted, taxable part listed |
| OQ-14 | Exchange rate for days without a published list | last earlier list, at most 7 days back |
| OQ-15 | Sign of running stock on PLVPSHORT (the D-IFI example shows negative) | negative while short |
| OQ-16 | Option/futures contract adjustments after corporate actions | restate, no disposal |
| OQ-17 | `F2` code for acquisitions that are not purchases (assignment, spin-off, vesting) | `H` (`B` for option exercise/assignment, since it is a purchase at the strike) |
| OQ-20 | `ForeignTax` above the treaty rate: write actual or capped | actual, with a message |
| OQ-21 | Maximum length of `PayerIdentificationNumber` on Doh-Div (pre-rewrite tool cut to 12 characters; the XSD has no limit) | written in full; to be tested in eDavki |
| OQ-22 | Source country for ADRs and for companies taxed by a country other than their seat | country that levied the tax |
| OQ-23 | `ReliefStatement` content: treaty reference text (paper/CSV instructions) or DA/NE (XML instruction) | treaty reference text |
| OQ-24 | Type code for broker cash interest (2 in the pre-rewrite tool; 4 by statutory wording) | `4` |
| OQ-29 | Corrections that arrive after the return was filed (foreign-tax refunds, reversals of a prior-year dividend) | reported in messages when detected in a later report |

## C. To verify in eDavki before the first real filing

1. Import each generated form in the eDavki test environment (`beta.edavki.durs.si`) and note
   application-level validations (unique names, counters, identification-number length, `Code` rules).
2. `F10` behaviour: import a loss sale with a repurchase within 30 days with the flag true, false and absent.
3. Whether the D-IFI or Doh-KDVP schema version changes for the 2027 filing season (forms list on eDavki, January 2027).
4. The FURS public call for the 2026 deadline (expected 1 March 2027).
