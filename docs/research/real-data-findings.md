# Observations from real IB Flex reports

Structure and format facts seen in real Activity Flex XML reports, confirming or correcting [ib-flex.md](ib-flex.md).
No account data, holdings, amounts or identifiers are recorded here; symbols in the examples are placeholders.

## Trades

- `Trade` rows have `levelOfDetail="EXECUTION"`; their `Lot` rows have `levelOfDetail="CLOSED_LOT"`.
- `transactionID` values are unique across yearly reports (no overlap between reports of different years).
- `transactionType`: `ExchTrade`, `FracShare` (cash-in-lieu of fractions).
- `openCloseIndicator`: `O`, `C`, and empty on `CASH` (FX) rows.
- `notes` seen: empty, `P` (partial), `FP`, `FP;P`, `L` (IB-ordered liquidation), `IA`, `AFx`, `AFx;P` (automatic FX on `CASH` rows).
- `dateTime` is `YYYYMMDD;HHMMSS`; `tradeDate` is `YYYYMMDD`.
- `ibOrderID` is never empty for non-`CASH` trades; one order never spans two trade dates.
- `conid` is stable across symbol renames.
- Trades in late December can settle in the next year.

## Lot rows

- A `Lot` follows its closing `Trade`; `Lot.dateTime` equals the parent's.
- `Lot.transactionID` is the transactionID of the **opening** trade, not of the parent. After an entity migration it refers to a trade in the **old** account.
- `Lot.quantity` is positive for closed long lots while the parent sell is negative; the lots always sum to the parent quantity.
- `openDateTime` is usually `YYYYMMDD;HHMMSS`, occasionally date-only.
- Shares not bought by a trade (spin-off shares, stock-dividend shares, reverse-split replacement lines) have lots with an **empty** `transactionID`. Some spin-off lots instead reference the parent's opening transactionID.

## Corporate actions

- `FS` forward split: one row, shares added, same conid. `"SYM(ISIN) SPLIT 4 FOR 1 (SYM, NAME, ISIN)"`.
- `RS` reverse split with ISIN change: two rows. One is for the new conid (qty > 0, new ISIN in the trailing parentheses). The other is for the old conid renamed `SYM.OLD` (qty < 0). Ratios can be odd, e.g. `SPLIT 100000 FOR 103170`.
- `SO` spin-off: a row for the new security, whose description starts with the **parent**: `"PAR(US…) SPINOFF  1 FOR 10 (CHILD, CHILD NAME, US…)"`. The quantity can be fractional, with proceeds 0 and value 0. One event can be booked as two rows. The cash-in-lieu `FracShare` trade can carry exactly the spin-off's timestamp.
- `HI` (choice dividend issue) / stock dividend: `"SYM (US…) STOCK DIVIDEND US… a FOR b (SYM, NAME, ISIN)"`. Quantity > 0 and `value` is the market value. A matching `Withholding Tax` cash row exists (`"… STOCK DIVIDEND … - US TAX"`).
- `IC` CUSIP/ISIN change: two rows (old conid qty < 0, new conid qty > 0). `dateTime` can fall in the previous year relative to `reportDate`. The new line can get a temporary numeric symbol such as `1234567D`; later trades use the original ticker again.
- `TO` tender: pairs of rows moving shares to `SYM.TEN` and back.
- `TM` (T-bill maturity) is dated the evening before the maturity date (`20:25`), with `reportDate` = maturity date.
- All rows: `levelOfDetail="DETAIL"`; `actionID` and `transactionID` present; `dateTime` typically `…;202500`; `reportDate` the next business day.

## Cash transactions

- Types seen: `Dividends`, `Withholding Tax`, `Payment In Lieu Of Dividends`, `Broker Interest Received`, `Broker Fees`.
- `actionID` is present on every dividend, withholding and payment-in-lieu row and groups them exactly. Typical groups:
  - 1 dividend + 1 tax;
  - 1 dividend + 3 tax rows (original, reversal, re-booking);
  - dividend + payment in lieu + taxes;
  - reversal and re-issue of the dividend.

  Interest and fee rows have no `actionID`.
- `Withholding Tax` rows include positive refunds and corrections. The source country is in the description suffix (`- US TAX`, `- CA TAX`, `- IE TAX`, `- FR TAX`, …).
- **Late corrections come in two shapes:**
  - (a) the original `dateTime` with a later `reportDate`, so they sit in the next year's report;
  - (b) the dividend's `actionID` with a **new** `dateTime` (the correction day, possibly a year later), sometimes in the new account after an entity migration.

  Linking must use `actionID`, and year N needs the year N+1 report.
- `dateTime` is `YYYYMMDD;HHMMSS` or date-only. `settleDate` equals the date of `dateTime`.
- Dividend descriptions:
  - `… CASH DIVIDEND USD 0.24 PER SHARE (Ordinary Dividend)`, also with `(Bonus Dividend)`, `(Limited Partnership)` or `- REVERSAL (Ordinary Dividend)`;
  - payment in lieu: `SYM(ISIN) PAYMENT IN LIEU OF DIVIDEND (Ordinary Dividend)`, which has its own tax rows.

  `exDate` and `issuerCountryCode` are often empty.
- `Broker Interest Received` includes securities-lending interest: `"USD IBKR MANAGED SECURITIES (SYEP) INTEREST FOR MMM-YYYY"`.
- `Broker Fees` rows can be **positive** securities-lending income (`"USD CYEP INCOME FOR MMM-YYYY"`, `"… (SYEP) FEES FOR …"`), not costs.
- Irish interest withholding (`IB-IE`): one row per currency per month, `"WITHHOLDING @ 20% ON CREDIT INT FOR MMM-YYYY"`. It is often dated a day after the interest and applies to credit interest, not to SYEP interest of the same month.

## Bonds and T-bills

- `BOND` / `BILL` trades: `quantity` = face amount, `tradePrice` in percent, `multiplier="1"`, value = quantity × price / 100. `accruedInt` is separate (negative = paid). T-bills use the CUSIP as symbol.

## Other

- Banka Slovenije's rate file returns HTTP 403 to Python's default User-Agent.
- FURS may ask why return values differ from the broker statement. The answer is the per-day Banka Slovenije conversion, so the tool produces an audit table (original price and currency → rate → EUR value, per row).
