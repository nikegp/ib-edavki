# 01 Inputs

## 1. IBKR Activity Flex reports

### 1.1 Required query setup

The Flex query must be an *Activity Flex Query* in XML with the default date format `yyyyMMdd`,
time format `HHmmss` and separator `;`. All accounts that existed in the period must be selected,
including closed and migrated ones.

| Section | Options | Needed for |
|---|---|---|
| Account Information | Account ID, IB Entity | payer of interest (Doh-Obr) |
| Trades | Executions + Closed Lots, all fields | KDVP, D-IFI |
| Option Exercises, Assignments and Expirations | all fields | cash-settled options (IFI-32) |
| Corporate Actions | all fields | splits, spin-offs, mergers, ISIN changes |
| Transfers | all fields | positions moved in or out |
| Cash Transactions | Dividends, Payment in Lieu, Withholding Tax, Broker Interest Received/Paid, Broker Fees, Bond Interest Received/Paid, Other Fees; Detail level | Doh-Div, Doh-Obr |
| Financial Instrument Information | all fields | names, ISIN, issuer country, sub-category |

One report per calendar year, for every year since the first acquisition of anything still held or
sold in the tax year, **plus** the report of the year after the tax year when it exists (late
withholding-tax corrections are booked there with the original date).

### 1.2 Parsing rules

| ID | Rule | Conf. |
|---|---|---|
| IN-01 | Input is one or more files with root `FlexQueryResponse`; each has `FlexStatements` with one `FlexStatement` per account. Any number of files and statements is accepted. | C |
| IN-02 | The result must not depend on the order of files, statements or rows. | I |
| IN-03 | Rows are de-duplicated across all inputs by `(accountId, transactionID)` for Trades, CashTransactions, CorporateActions and Transfers. The same file passed twice, or overlapping periods, yields the same result as non-overlapping input. | I |
| IN-04 | Only detail rows are used: Trades with `levelOfDetail="EXECUTION"` (elements `Trade`), closed lots (`Lot`, `CLOSED_LOT`), CashTransactions and CorporateActions with `levelOfDetail="DETAIL"`. `ORDER`, `SYMBOL_SUMMARY`, `ASSET_SUMMARY` and `SUMMARY` rows are ignored. A CashTransaction with an empty `transactionID` is a summary row. | C |
| IN-05 | A `Lot` row belongs to the nearest preceding `Trade` row in the same `Trades` section. A `Lot` with no preceding `Trade` is an input error (CLI-31). State never leaks between sections, statements or files. | C |
| IN-06 | `Lot.transactionID` is the transactionID of the **opening** trade (possibly in another account after a migration). It is empty for lots that were not opened by a trade (spin-off, stock dividend, transfer in). `Lot.quantity` carries the sign of the position (positive long, negative short). `Lot.openDateTime` may be date-only. | C (real data) |
| IN-07 | Date parsing: `yyyyMMdd;HHmmss` or `yyyyMMdd`. If a report uses another date or time format, the tool stops with a message telling the user to switch the Flex query to the default formats (CLI-31). No fallback guessing. | I |
| IN-08 | Missing attribute that a rule needs (for example `openCloseIndicator`, `isin`, `conid`, `transactionID`, `actionID` on old reports) is not a crash: the tool names the attribute, the section and what to enable in the Flex query. Attributes that are optional for a rule degrade as that rule states. | I |
| IN-09 | Closing trades (`openCloseIndicator` containing `C`) without any `Lot` row mean Closed Lots was not enabled. The tool continues (its own ledger does not need them) but reports that the cross-check (LED-40) was skipped for those trades. | I |
| IN-10 | Cancelled and corrected trades: a row whose `notes` contains `Ca` cancels the trade it references (`origTradeID` / same `tradeID`); both are removed. `transactionType` `TradeCancel` likewise. | I |
| IN-11 | `AccountInformation` gives `accountId` → `ibEntity`. If it is missing for an account that has interest rows, the entity is taken from configuration (`accounts`) or the tool reports it as missing data for Doh-Obr (OBR-12). | C |
| IN-12 | Numeric attributes use `.` as decimal separator. The `OptionEAE` section uses thousands separators (`21,792.73`); they are stripped there. | C |
| IN-13 | XML is parsed with entity expansion and external entities disabled. | I |

### 1.3 Row types used

- **Trade**: `accountId, assetCategory, subCategory, symbol, description, conid, isin, cusip, securityID,
  underlyingConid, underlyingSymbol, multiplier, strike, expiry, putCall, currency, tradeDate, dateTime,
  settleDateTarget, quantity, tradePrice, proceeds, ibCommission, buySell, openCloseIndicator, notes,
  transactionType, transactionID, tradeID, ibOrderID, origTradeID, exchange, issuerCountryCode`.
- **Lot**: as in IN-06, plus `cost`, `tradePrice` (cost per unit including commission), `fifoPnlRealized`.
- **CorporateAction**: `type, description, actionID, transactionID, dateTime, reportDate, conid, isin,
  symbol, assetCategory, quantity, proceeds, value, currency, accountId`.
- **CashTransaction**: `type, description, actionID, transactionID, dateTime, settleDate, reportDate,
  amount, currency, conid, isin, symbol, assetCategory, subCategory, issuerCountryCode, accountId`.
- **Transfer**: `type, direction, dateTime/date, conid, isin, symbol, quantity, transferPrice,
  positionAmount, company, account, transactionID, accountId`.
- **OptionEAE**: `transactionType, date, conid, quantity, tradePrice, proceeds, tradeID`.
- **SecurityInfo**: `conid, isin, symbol, description, assetCategory, subCategory, issuerCountryCode,
  multiplier, maturity, issueDate, underlyingConid`.

## 2. Configuration

One file, `ib-edavki.toml`, created by `ib-edavki init` (CLI-02). Sections:

| ID | Section | Content |
|---|---|---|
| IN-20 | `[taxpayer]` | `tax_number` (8 digits), `name`, `address`, `city`, `post_number`, `post_name`, `email`, `phone`, `resident` (bool, default true), `resident_country` (ISO-2, default `SI`). `tax_number` must match `[0-9]{8}`; other required fields must be non-empty. Validation errors name the field. |
| IN-21 | `[[instrument]]` overrides | Keyed by `isin` or `conid`: `treat_as` (`share`, `fund`, `etn_etc`, `certificate`, `warrant_equity`, `bond`, `discount_bond`, `money_market_fund`, `ignore`), `name`, `issuer_country`, `distribution` (`dividend` or `interest`). Overrides the automatic classification of LED-10. |
| IN-22 | `[[lot]]` manual acquisitions | For positions that entered the account without a trade (transfer in, gift, inheritance, employee plan): `isin` or `conid`, `date`, `quantity`, `unit_price`, `currency`, `method` (KDVP code letter), optional `gift_tax_eur`, `account`. Also used to supply acquisitions older than the earliest report. |
| IN-23 | `[[company]]` local payer data | `isin`, `conid`, `symbol`, `name`, `tax_number`, `address`, `country`. Takes precedence over bundled data. |
| IN-24 | `[[bond]]` discount-security data | `isin`, `issue_date`, `maturity_date`, `issue_price`, `nominal` (needed for OBR-30). |
| IN-25 | `[options]` policy switches | One key per open question of chapter 08 that has more than one implementable answer; each documents its default. |
| IN-26 | `[accounts]` | Optional `accountId → ibEntity` map (IN-11) and the list of accounts that belong to the taxpayer (default: all in the input). |

## 3. Bundled reference data

| ID | Rule | Conf. |
|---|---|---|
| IN-30 | `companies` (dividend payers: ISIN, conid, symbol, name, tax/ID number, address, country), `treaties` (country → MP reference, article/paragraph for portfolio dividends, dividend and interest treaty rates) and `ib_entities` (code → name, ID number, address, country, valid-from/to) ship inside the package. The tool runs with no network access except for exchange rates. | I |
| IN-31 | `ib-edavki data update` replaces the bundled copies with newer ones from the project's own repository (`nikegp/ib-edavki`), verifying that each file parses before it replaces the old one. A failed download or a file that does not parse leaves the previous data in place. | I |
| IN-32 | Lookup of a payer: ISIN first, then conid, then symbol; the first match wins; local `[[company]]` entries before bundled ones. A symbol match is used only when the entry has no ISIN and no conid that contradict the row. | I |
| IN-33 | A reference entry with an empty optional field is valid. An entry missing a required field (name, country) is skipped with a warning; it never stops the run. | I |

## 4. Exchange rates

| ID | Rule | Conf. |
|---|---|---|
| IN-40 | Source: Banka Slovenije daily list (ECB reference rates), units of foreign currency per 1 EUR. EUR amount = foreign amount / rate. | C |
| IN-41 | The rate of the transaction's own date is used: acquisition value at the acquisition date, disposal value at the disposal date, dividend/interest and its foreign tax at the date the income was received. | C |
| IN-42 | If no list was published for that date (weekend, TARGET holiday), the most recent earlier list is used, looking back at most 7 calendar days, and the substitution is recorded in the audit report. Beyond 7 days, or for a currency absent from the list, the tool stops for that row with a message (no stale or invented rate). | P (OQ-14) |
| IN-43 | `CNH` is converted with the `CNY` rate and the substitution is noted in the audit report. | I |
| IN-44 | Rates are cached in the user cache directory under a name that contains the ISO date (`bsrate-YYYY-MM-DD.xml`). A download is accepted only if it parses and contains the expected structure; otherwise the previous cache is kept and, if the needed dates are missing from it, the tool stops with a network message. Downloads use a timeout and the User-Agent `ib-edavki/<version>` (Banka Slovenije refuses Python's default one). Rates are needed only up to the last foreign-currency event of the tax year. | I |
| IN-45 | `--rates FILE` uses a given rates file and never touches the network (also used by tests). | I |
| IN-46 | Environment overrides: `IB_EDAVKI_CACHE_DIR` (rate cache folder; default the user cache dir), `IB_EDAVKI_DATA_DIR` (updated reference data; default the user data dir), `IB_EDAVKI_RATES_URL` (rates source; `https://` or `file://`). | I |
| IN-47 | A downloaded rates file is merged with the cache, not substituted: dates already cached are kept. A run needs rates only up to the last event date of the inputs. | I |
