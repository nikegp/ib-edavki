# IBKR Activity Flex Query XML - format research for a tax tool

Research date: 2026-12-08. Scope: Activity Flex Query (`type="AF"`) XML output only.

## 0. How to read this document

### Confidence labels

| Label | Meaning |
|---|---|
| **CONFIRMED** | Stated in IBKR's own documentation (URL given). |
| **SECONDARY (code)** | Encoded in an open-source parser (file/URL given). Not stated by IBKR. |
| **SECONDARY (data)** | Observed in real or real-format Flex XML published in public repos / GitHub issues (file/URL given). Stronger than code for "what the XML looks like", but only proves the cases that happened to be in the sample. |
| **INFERRED** | My own deduction from sample data (arithmetic or ID patterns). Must be confirmed on a real report. |
| **UNCLEAR** | No usable source found. |

Important limitation of IBKR's docs: the *Activity Flex Query Reference* lists **human-readable field names and one-line descriptions only**. It does **not** document XML element/attribute names, enumerated values (except the Codes table, the corporate-action type table and a few lists), signs, or ID semantics. Everything about XML attribute spelling and most enumerations is therefore SECONDARY at best.

### Sources

IBKR (official):

- [D1] Activity Flex Query Reference (index of all sections): https://www.ibkrguides.com/reportingreference/reportguide/activity%20flex%20query%20reference.htm
- [D2] Trades: https://www.ibkrguides.com/reportingreference/reportguide/tradesfq.htm
- [D3] Codes: https://www.ibkrguides.com/reportingreference/reportguide/codes_flex.htm
- [D4] Corporate Actions: https://www.ibkrguides.com/reportingreference/reportguide/corporate%20actionsfq.htm
- [D5] Cash Transactions: https://www.ibkrguides.com/reportingreference/reportguide/cash%20transactionsfq.htm
- [D6] Transfers (ACATS, Internal): https://www.ibkrguides.com/reportingreference/reportguide/transfersfq.htm
- [D7] Options, Exercises, Assignments and Expirations: https://www.ibkrguides.com/reportingreference/reportguide/options_exercises_expirations_fq.htm
- [D8] Account Information: https://www.ibkrguides.com/reportingreference/reportguide/account%20information%20activity%20flex.htm
- [D9] Financial Instrument Information: https://www.ibkrguides.com/reportingreference/reportguide/financialinstrumentinformationfq.htm
- [D10] Open Positions: https://www.ibkrguides.com/reportingreference/reportguide/open%20positionsfq.htm
- [D11] Delivery Configuration and General Configuration: https://www.ibkrguides.com/reportingreference/reportguide/delivery%20configuration%20and%20general%20configuration.htm
- [D12] Statement of Funds (activity codes): https://www.ibkrguides.com/reportingreference/reportguide/statement%20of%20fundsfq.htm
- [D13] Change in Dividend Accruals: https://www.ibkrguides.com/reportingreference/reportguide/change%20in%20dividend%20accrualsfq.htm
- [D14] Interest Accruals: https://www.ibkrguides.com/reportingreference/reportguide/interest%20accrualsfq.htm
- [D15] Securities Borrowed/Lent Activity: https://www.ibkrguides.com/reportingreference/reportguide/securities%20borrowedlent%20activityfq.htm
- [D16] SYEP Securities Lent fee details: https://www.ibkrguides.com/reportingreference/reportguide/securities%20borrowedlent%20fee%20detailsfq.htm
- [D17] Transaction Fees (formerly Transaction Tax): https://www.ibkrguides.com/reportingreference/reportguide/transactionfees_afq.htm
- [D18] Incoming/Outgoing Trade Transfers: https://www.ibkrguides.com/reportingreference/reportguide/incomingoutgoing%20trade%20transfersfq.htm
- [D19] Prior Period Positions: https://www.ibkrguides.com/reportingreference/reportguide/prior%20period%20positions.htm
- [D20] Currency Conversion Rate: https://www.ibkrguides.com/reportingreference/reportguide/currency%20conversion%20ratefq.htm
- [D21] Commission Details: https://www.ibkrguides.com/reportingreference/reportguide/commission%20detailsfq.htm
- [D22] Trades in the default activity statement (realized P/L note for exercised options): https://www.ibkrguides.com/reportingreference/reportguide/trades_default.htm
- [D23] Statements and Reports archived release notes (date formats, Type field, dateTime field, availability): https://www.ibkrguides.com/releasenotes/archive/statements-and-reports-archive.htm
- [D24] Create an Activity Flex Query: https://www.ibkrguides.com/clientportal/performanceandstatements/activityflex.htm
- [D25] Flex Queries overview: https://www.ibkrguides.com/clientportal/performanceandstatements/flex.htm
- [D26] Run a Flex Query: https://www.ibkrguides.com/clientportal/performanceandstatements/runflex.htm
- [D27] Flex Web Service v3: https://www.ibkrguides.com/clientportal/performanceandstatements/flex3.htm
- [D28] Reporting Integration guide (different product, but has official Asset Type, Transaction Type and Flag Code tables): https://www.interactivebrokers.com/campus/ibkr-reporting/reporting-integration/

Open-source parsers (code):

- [C1] `ibflex` (Python): https://github.com/csingley/ibflex/blob/master/ibflex/Types.py , https://github.com/csingley/ibflex/blob/master/ibflex/enums.py , https://github.com/csingley/ibflex/blob/master/ibflex/parser.py , https://github.com/csingley/ibflex/blob/master/tests/test_types.py
- [C2] `capgains` (Python, same author; corporate-action regexes and real description strings): https://github.com/csingley/capgains/blob/master/capgains/flex/regexes.py , https://github.com/csingley/capgains/blob/master/capgains/flex/reader.py , https://github.com/csingley/capgains/blob/master/tests/data/corpact_descriptions.txt
- [C3] Portfolio Performance IB Flex importer (Java): https://github.com/portfolio-performance/portfolio/blob/master/name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ibflex/IBFlexStatementExtractor.java
- [C4] jamsix/ib-edavki 1.4.8 (https://github.com/jamsix/ib-edavki): `ib_edavki.py`, `generators/doh_obr.py`, `ib-affiliates.xml`, `README.md`

Sample data (data):

- [S1] Portfolio Performance test files (35 anonymised user Flex files; a few are hand-edited/synthetic - e.g. `TEST` symbols, dates in the future): https://github.com/portfolio-performance/portfolio/tree/master/name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ibflex
- [S2] strategist-api `Flex.xml` (one IB-IE account, June 2022, with Trade/Order/Lot/SymbolSummary/AssetSummary rows and lot-level OpenPositions; looks real): https://github.com/marcomarchionni/strategist-api/blob/HEAD/src/main/resources/flex/Flex.xml
- [S3] JAL test data (28 `ibkr_*.xml` files, IBLLC-US account; real-format excerpts, some values obviously synthetic e.g. `actionID="SYNT-EXAMPLE-1"`): https://github.com/titov-vv/jal/tree/HEAD/tests/test_data
- [S4] opensteuerauszug sample with options/futures/FOP exercise, assignment, expiration, cash settlement: https://github.com/vroonhof/opensteuerauszug/blob/HEAD/tests/samples/import/ibkr/options_future_2025.xml
- [S5] XML snippets pasted by users in `jamsix/ib-edavki` issues: https://github.com/jamsix/ib-edavki/issues/2 , /35 , /55 , /92 , /94 , /98 , /102 , /106 , /120 , /136 , /138 , /149 , /177 , /181 (each cited below as S5#N)

Local copies of everything downloaded are under `(research workspace)/research/` (`src/`, `pp_xml/`, `jal_xml/`, `gh_xml/strategist/`, `fut_xml/`, `issues/`).

**Source explicitly rejected:** the Rust crate `clifton/ib-flex` (https://github.com/clifton/ib-flex). Its enum tables contradict IBKR's Codes table (e.g. it maps `Ae`, `Cr`, `W`, `Ex`=Expired, `O`=Exercise) and use invented corporate-action `type` strings ("Stock Split", "Reverse Split"...). Do not use it as evidence.

---

## 1. Overall XML structure

```
<FlexQueryResponse queryName="..." type="AF">
  <FlexStatements count="N">
    <FlexStatement accountId="U..." fromDate="..." toDate="..." period="..." whenGenerated="...">
      <AccountInformation .../>                      (single element, attributes only)
      <Trades> <Trade/> <Lot/> <Order/> <SymbolSummary/> <AssetSummary/> ... </Trades>
      <OptionEAE> <OptionEAE/> ... </OptionEAE>      (container and row share the name)
      <CorporateActions> <CorporateAction/> ... </CorporateActions>
      <CashTransactions> <CashTransaction/> ... </CashTransactions>
      <Transfers> <Transfer/> [<TransferLot/>] ... </Transfers>
      <InterestAccruals> <InterestAccrualsCurrency/> ... </InterestAccruals>
      <SLBActivities> <SLBActivity/> ... </SLBActivities>
      <SLBFees> <SLBFee/> ... </SLBFees>
      <SecuritiesInfo> <SecurityInfo/> ... </SecuritiesInfo>
      <OpenPositions> <OpenPosition/> ... </OpenPositions>
      <ConversionRates> <ConversionRate/> ... </ConversionRates>
      <ChangeInDividendAccruals> <ChangeInDividendAccrual/> ... </ChangeInDividendAccruals>
      <OpenDividendAccruals> <OpenDividendAccrual/> ... </OpenDividendAccruals>
      <TransactionTaxes> <TransactionTax/> ... </TransactionTaxes>
      <SalesTaxes> <SalesTax/> ... </SalesTaxes>
      <StmtFunds> <StatementOfFundsLine/> ... </StmtFunds>
      <UnbundledCommissionDetails> <UnbundledCommissionDetail/> ... </UnbundledCommissionDetails>
      <PriorPeriodPositions> <PriorPeriodPosition/> ... </PriorPeriodPositions>
      <TradeTransfers> <TradeTransfer/> ... </TradeTransfers>
      <TierInterestDetails> <TierInterestDetail/> ... </TierInterestDetails>
      <CFDCharges> <CFDCharge/> ... </CFDCharges>
      <FxTransactions> <FxTransaction/> ... </FxTransactions>
      <CashReport> <CashReportCurrency/> ... </CashReport>
      ...
    </FlexStatement>
  </FlexStatements>
</FlexQueryResponse>
```

- Data rows carry everything in XML **attributes**; containers carry only child elements. SECONDARY (code) [C1 Types.py docstring]; SECONDARY (data) [S1][S2][S3].
- A section container is present (possibly empty) only if the section is selected in the query; an attribute is present only if the field is selected. Every attribute is therefore optional for a parser. SECONDARY (code) [C1]; SECONDARY (data) - e.g. [S1] file 02 has no `ibOrderID`/`transactionID` on Trade rows; [S4] has ~20 attributes per Trade.
- Element/container names above: SECONDARY (code) [C1 `FlexStatement` class]; the ones used in [S1][S2][S3] are also SECONDARY (data). `PendingExcercises` is really spelled that way [C1].
- Section names in the Flex UI vs XML containers: "Financial Instrument Information" = `SecuritiesInfo`/`SecurityInfo`; "Options, Exercises, Assignments and Expirations" = `OptionEAE`; "Currency Conversion Rate" = `ConversionRates`; "Statement of Funds" = `StmtFunds`/`StatementOfFundsLine`; "Securities Borrowed/Lent Activity" = `SLBActivities`; "Securities Borrowed/Lent Fee Details" = `SLBFees`; "Incoming/Outgoing Trade Transfers" = `TradeTransfers`; "Transaction Fees" (renamed from "Transaction Tax" [D23]) = `TransactionTaxes`; "Commission Details" = `UnbundledCommissionDetails`; "Interest Details (Tiers)" = `TierInterestDetails`. SECONDARY (code) [C1] + CONFIRMED section list [D1].

### 1.1 `FlexQueryResponse`, `FlexStatements`, `FlexStatement`

| Element | Attribute | Meaning / observed values | Confidence |
|---|---|---|---|
| FlexQueryResponse | `queryName` | User's query name | SECONDARY (data) [S1] |
| FlexQueryResponse | `type` | `AF` = Activity Flex. (`TCF` for Trade Confirmation Flex is my recollection only - UNCLEAR.) | SECONDARY (data) [S1][C1 tests] |
| FlexStatements | `count` | Number of `FlexStatement` children | SECONDARY (data) |
| FlexStatement | `accountId` | Account the statement is for | SECONDARY (data) |
| FlexStatement | `fromDate`, `toDate` | Period covered, in the query's date format. Observed to be clipped to business days (e.g. `20170102`..`20171031`) and to the account's life | SECONDARY (data) [S1] |
| FlexStatement | `period` | `""` for custom date range; observed `LastBusinessDay`, `LastMonth`, `LastQuarter`, `YearToDate`, `LastNCalendarDays`, `Last365CalendarDays` | SECONDARY (data) [S1] |
| FlexStatement | `whenGenerated` | Date/time in the query's date-time format, e.g. `20230102;072914`. One newer sample shows `20261008;03:29:39 EDT` (time zone suffix) | SECONDARY (data) [S1 file 32] |

Multi-account output: when several accounts are selected, the response has **one `FlexStatement` per account** (`count="2"`), each with its own `AccountInformation`. SECONDARY (data) [S1 file 26] + SECONDARY (code) [C4 iterates all `FlexStatement`s and maps `accountId` -> `ibEntity`]. IBKR's "Run a Flex Query" page offers multi-account formats "Account-by-Account Bundle" (separate statements delivered together) and "All-in-One Summary" (consolidated) - CONFIRMED [D26]; [D11] calls them CONCATENATE ALL / CONSOLIDATED. How a consolidated statement labels `accountId` is UNCLEAR.

### 1.2 Which Trades options produce which rows

IBKR: in the Trades section you select one or more Levels of Detail from: **Symbol Summary, Executions, Orders, Asset Class, Closed Lots, Wash Sales**. CONFIRMED [D2].

| Flex option | XML element inside `<Trades>` | `levelOfDetail` | Confidence |
|---|---|---|---|
| Executions | `Trade` | `EXECUTION` | SECONDARY (data) [S1][S2][S3] |
| Orders | `Order` | `ORDER` | SECONDARY (data) [S2][S3] |
| Closed Lots | `Lot` | `CLOSED_LOT` | SECONDARY (data) [S2][S3][S5#181] |
| Symbol Summary | `SymbolSummary` | `SYMBOL_SUMMARY` | SECONDARY (data) [S2] |
| Asset Class | `AssetSummary` | `ASSET_SUMMARY` | SECONDARY (data) [S2] |
| Wash Sales | element name not seen in any sample (`WashSale`?); `levelOfDetail` value not seen | UNCLEAR |

Document order within `<Trades>` when everything is selected ([S2], SECONDARY (data)): `AssetSummary` (per asset class) -> `SymbolSummary` (per symbol and side) -> `Order` -> its `Trade` execution rows -> immediately after each closing `Trade`, its `Lot` rows. **Lot rows follow the closing Trade they belong to; there is no attribute on the Lot that names the closing trade** (the Lot's `tradeID`, `ibOrderID`, `ibExecID` are empty; its `transactionID` is the *opening* trade - see section 3). A parser must rely on document order (as [C4] does with `lastTrade`).

Summary rows duplicate the money of execution rows. A tax tool that selects several levels must use exactly one (normally `Trade` + `Lot`) and skip `Order`, `SymbolSummary`, `AssetSummary` ([C3] skips rows whose `levelOfDetail` contains `ASSET_SUMMARY`, `SYMBOL_SUMMARY` or `ORDER`).

---

## 2. Trades (`Trade` rows)

### 2.1 Attribute table

"Official field" is the label from [D2] (CONFIRMED descriptions). XML attribute names are SECONDARY (code) [C1] and, where marked (d), also seen in sample data.

| XML attribute | Official field / description [D2] | Notes, signs, observed behaviour |
|---|---|---|
| `accountId` (d) | Account ID | |
| `acctAlias` (d), `model` (d) | Account Alias, Model | `model` often `""` or `Independent` |
| `currency` (d) | Currency denomination | Trade currency |
| `fxRateToBase` (d) | "The conversion rate from asset currency to base currency" | IBKR's own rate to the *account base currency* on the report date; not a central-bank rate |
| `assetCategory` (d) | Asset Class | See 2.2 |
| `subCategory` (d) | (Financial Instrument: "Stocks only. The specific type of stock or share") | See 2.3. Newer attribute; absent in older files |
| `symbol` (d) | Symbol | For OPT the OCC-style symbol with padding spaces, e.g. `XOM   220121C00042500` (also seen with one space: `XLE 251226C00046750`); FOP e.g. `4SFV5 C1265`; CFD e.g. `TSLAn`; FX `EUR.USD`; bonds `T 0 1/4 09/30/23`; T-bills use the CUSIP as symbol (`912797HA8`). Symbols change over time (section 10) |
| `description` (d) | Description | Instrument name, e.g. `PERASO INC`, `XOM 21JAN22 42.5 C`, `CHF 15DEC25`, `USD TSLA` |
| `conid` (d) | Conid | IBKR contract id |
| `securityID` (d), `securityIDType` (d) | Security ID / type | `securityIDType` observed: `ISIN`, `CUSIP`, `""` |
| `cusip` (d), `isin` (d), `figi` (d) | CUSIP, ISIN, FIGI | `cusip` often empty for non-US accounts (CUSIP needs a market-data subscription per [D9]); `isin` empty for OPT/FUT/FOP/CFD/CASH |
| `listingExchange` (d) | ListingExchange | Primary listing exchange (`NASDAQ`, `NYSE`, `ARCA`, `PINK`, `IBIS`, `FWB2`, `LSEETF`, `CORPACT` for temporary corporate-action lines) |
| `underlyingConid` (d), `underlyingSymbol` (d), `underlyingSecurityID` (d), `underlyingListingExchange` (d) | Underlying Conid / Symbol / ... | Filled for derivatives. Note `underlyingSymbol` is sometimes filled for plain stocks too (equal to `symbol`) [S1 file 32] |
| `issuer` (d), `issuerCountryCode` (d) | "The company that issued the contract. For structured products only." | `issuerCountryCode` observed `US`, `IE`, `CH`, `CA`, `JO`..., or empty |
| `multiplier` (d) | Multiplier | `1` for STK/BOND/CFD; `100` equity options; `125000` for CHF futures; `0` on non-instrument rows |
| `strike` (d), `expiry` (d), `putCall` (d) | Strike, Expiry, Put/Call | `putCall` = `P`/`C`/`""`. `expiry` in query date format. CFDs carry a dummy `expiry` (`20360501`) [S3] |
| `principalAdjustFactor` (d) | TIPS principal adjustment | Empty except some bonds (`1`) |
| `tradeID` (d) | "The ID of the trade" | Present on ExchTrade and BookTrade; **empty on FracShare, FracShareCancel and on some TradeCancel rows** [S2][S5#55][S5#181] |
| `reportDate` (d) | "The date of the statement" | Statement (booking) date the row was reported on; see 2.9 |
| `tradeDate` (d) | "The date of the execution" | |
| `tradeTime` (d) | "The time of the execution" | Legacy. "Newly created flex queries will no longer include the TradeTime field" (June 2019) - CONFIRMED [D23] |
| `dateTime` (d) | (new "Date/Time field" June 2019 [D23]) | Execution date+time in the query's date/time/separator format |
| `settleDateTarget` (d) | "The settle date of execution" | Expected settlement date; empty on Lot rows and on some FracShare rows |
| `transactionType` (d) | Transaction Type | See 2.4 |
| `exchange` (d) | "The exchange where the transaction took place" | `--` for BookTrade, TradeCancel, FracShare. On Lot rows it is the exchange of the *opening* trade |
| `quantity` (d) | "The number of units for the transaction" | Signed: buy positive, sell negative. See 2.7 |
| `tradePrice` (d) | "The transaction price" | Per unit, before multiplier; bonds/bills in % of par. `0` for option expiration/assignment/exercise book trades |
| `tradeMoney` (d) | "calculated by multiplying the trade price and quantity" | Observed = quantity x tradePrice x multiplier, same sign as quantity (bonds: /100) |
| `proceeds` (d) | "multiplying the quantity and the transaction price. The proceeds figure will be negative for buys and positive for sales." | = -tradeMoney. Commission not included |
| `taxes` (d) | "The total amount of tax for the transaction" | Negative when charged (e.g. `-3.02`) [S3] |
| `ibCommission` (d), `ibCommissionCurrency` (d) | Commission and its currency | Negative = charged. Commission currency can differ from trade currency (FX trades: base currency) |
| `netCash` (d) | "Net cash is calculated by adding the proceeds plus tax plus commissions" | Observed exceptions: CFD = commission only; FX (`CASH`) = `0`; bonds exclude accrued interest (2.11) |
| `netCashInBase` | - | SECONDARY (code) [C1] |
| `closePrice` (d) | "The closing price of the instrument traded" | Market close of the instrument on that day - **not** the price of the closing trade. Using it for P/L is a known bug class ([C4] commit "Use tradePrice instead of closePrice when computing profit on options") |
| `openCloseIndicator` (d) | "denotes if the trade is an opening or closing trade" | See 2.5 |
| `notes` (d) | Notes/Codes | `;`-separated codes; see 2.6 |
| `cost` (d) | "The basis of an opening trade is the inverse of proceeds plus commission and tax amount. For closing trades, the basis is the basis of the opening trade." | Sign follows trade direction: buys positive, sells negative (see 2.8) |
| `fifoPnlRealized` (d) | "Realized P/L can be calculated by the proceeds of the closing trade plus commissions and then adding the basis" | `0` on opening trades. Name says FIFO but it follows the account's lot-matching method (2.6 `LI`) |
| `capitalGainsPnl`, `fxPnl` (d) | - | Split of realized P/L when the query is run with base-currency P/L. SECONDARY (code) [C1] |
| `mtmPnl` (d) | "difference between the transaction price and closing price multiplied by the quantity" | |
| `origTradePrice` (d), `origTradeDate` (d), `origTradeID` (d), `origOrderID` (d) | "The original trade price / date / ID / order ID that was cancelled" | `0`/empty on normal rows. `origTradeDate` appears to be hard-coded `yyyyMMdd` regardless of date format in TradeTransfers [C1 comment] |
| `origTransactionID` (d) | - (not in [D2]) | Newer attribute; `0` on normal rows; on TradeCancel = transactionID of the cancelled row [S1 file 28/34] |
| `clearingFirmID` (d) | Clearing Firm ID | usually empty |
| `transactionID` (d) | - (not listed in [D2]; "Effective 2013, every Trade has a `transactionID` attribute that can't be deselected" [C1 comment]) | Unique id of the row within the IB entity; see 2.10 |
| `buySell` (d) | Buy/Sell | See 2.7 |
| `ibOrderID` (d) | "The IB order ID" | See 2.10 |
| `ibExecID` (d) | "The IB execution ID" | e.g. `0000e126.629f1e6d.01.01`; empty on BookTrade/FracShare/TradeCancel |
| `brokerageOrderID` (d), `orderReference` (d), `volatilityOrderLink` (d) | Audit-trail fields ("Available on daily (single-day) activity flex queries only") | Controlled by "Include Audit Trail fields" [D11] |
| `exchOrderId` (d), `extExecID` (d) | Exchange Order ID, External Execution ID | `N/A` when not applicable |
| `orderTime` (d) | "The order time of the transaction" | Date+time despite the name [C1]; empty on book trades |
| `openDateTime` (d) | "The date and time of the initial trade" | **Empty on `Trade` rows; filled on `Lot` rows** [S2][S3][S5#181] |
| `holdingPeriodDateTime` (d) | "If wash sale, then the holding period date and time will display" | On Lot rows observed equal to `openDateTime` (non-wash-sale accounts) |
| `whenRealized` (d), `whenReopened` (d) | Wash-sale dates | Empty outside wash sales |
| `levelOfDetail` (d) | "Executions, orders or closed lots" | `EXECUTION` on Trade rows |
| `changeInPrice` (d), `changeInQuantity` (d) | "change ... from the current and cancelled trade" | `0` normally; meant for corrections |
| `orderType` (d) | Order Type | `LMT`, `MKT`, `STP`, `STPLMT`, `MOC`, `LOC`, `MIDPX`, `TRAIL`, `TRAILLMT`, `REL`, `MIT`, `LIT`, `SNAPMID`; can be `LMT;MKT` on Order rows [C1] |
| `traderID` (d), `isAPIOrder` (d) | Trader ID, Is API Order | `isAPIOrder` = `Y`/`N`/`""` |
| `accruedInt` (d) | (Open Positions: "Accrued interest") | Bonds; see 2.11. `0` otherwise |
| `relatedTradeID` (d), `relatedTransactionID` (d), `rtn` (d), `initialInvestment` (d), `positionActionID` (d) | - (undocumented) | New attributes seen in 2023+ files, normally empty. `positionActionID` was filled on an option-expiry book trade after a split [S3 ibkr_option_split.xml]. Meaning UNCLEAR |
| `serialNumber`, `deliveryType`, `commodityType`, `fineness`, `weight` (d) | Commodity, Delivery, Weight, Fineness, Serial Number | Physical metals; junk values on other rows: `fineness="0.0"`, `weight="0.0 ()"` / `"0.0 (null)"` / `"0.0"` |

### 2.2 `assetCategory` values

| Value | Meaning | Confidence |
|---|---|---|
| `STK` | Stocks (includes ADR, ETF) | CONFIRMED [D28 Asset Types]; (d) |
| `OPT` | Equity and index options | CONFIRMED [D28]; (d) |
| `FUT` | Futures | CONFIRMED [D28]; (d) [S4] |
| `FOP` | Future options | CONFIRMED [D28]; (d) [S4] |
| `FSFOP` | Options on futures (futures style) | CONFIRMED [D28] |
| `FSOPT` | Options (futures style) | CONFIRMED [D28] |
| `CFD` | Contracts for difference | CONFIRMED [D28]; (d) [S3] |
| `FXCFD` | CFD on forex | CONFIRMED [D28] |
| `CASH` | Forex | CONFIRMED [D28]; (d) |
| `FXFWD` | FX forwards | CONFIRMED [D28] |
| `BOND` | Bonds (corporate, municipal; also US Treasury notes in samples) | CONFIRMED [D28]; (d) [S5#98] |
| `BILL` | Treasury bills | CONFIRMED [D28]; (d) [S5#120] |
| `FUND` | Mutual funds | CONFIRMED [D28]; (d) [S1] |
| `WAR` | Warrants | CONFIRMED [D28]; (d) |
| `IOPT` | Structured products | CONFIRMED [D28]; (d) [S1] |
| `CMDTY` | Gold or silver (metals) | CONFIRMED [D28] |
| `CRYPTO` | Cryptocurrency | CONFIRMED [D28] |
| `IBGNOTE` | IB Notes | CONFIRMED [D28] |
| `EVENT_FORECASTX` | Forecast contracts | CONFIRMED [D28] |
| `DIVACC`, `INTACC` | Dividend / interest accrual balance (positions files only) | CONFIRMED [D28] |

Caveat: [D28] is the table for IBKR's Reporting Integration files, not for Flex. All values that I could check in Flex XML matched it, so I treat it as the authoritative list, but values not marked (d) have not been seen in a Flex file. On non-instrument rows (interest, deposits, fees) `assetCategory` is `""`.

### 2.3 `subCategory` values

IBKR: "SubCategory (stocks only) - This is the specific type of stock/share. For example: common, ADR, REIT" - CONFIRMED [D23 April 2017], [D9]. No official enumeration exists.

Observed (SECONDARY (data)): `COMMON`, `ETF`, `ADR`, `REIT`, `MLP`, `UNIT`, `RIGHT`, `TENDER` (temporary corporate-action lines), `PUBLIC`, `MISC.`, `""`; for options `C` / `P` (i.e. the option right is repeated in `subCategory`); for bonds `Govt`, `Corp`. `PREFERRED` was in the request list but not found in any source - UNCLEAR. Treat as free text.

### 2.4 `transactionType` values

| Value | Meaning / when seen | Confidence |
|---|---|---|
| `ExchTrade` | Normal execution on a venue | SECONDARY (code [C1], data) |
| `BookTrade` | Booked by IB without a market execution: option/FOP expiration, assignment, exercise and the resulting stock/future delivery leg. `exchange="--"`, time `16:20:00` | SECONDARY (data) [S1 file 02][S3][S4] |
| `FracShare` | Sale (cash in lieu) of a fractional share produced by a corporate action. `exchange="--"`, no `tradeID`, `dateTime` = corporate action time (`...;202500`) | SECONDARY (data) [S2][S3][S5#181] |
| `FracShareCancel` | Cancellation of a `FracShare` row (rebooked at a corrected price) | SECONDARY (data) [S2] |
| `TradeCancel` | Cancellation (bust) of a previously reported trade | SECONDARY (data) [S1][S5#55] |
| `TradeCorrect` | Correction | SECONDARY (code) [C1] - no sample seen |
| `DvpTrade` | Delivery-versus-payment trade | SECONDARY (code) [C1] - no sample seen |
| `""` | On `Order`, `Lot`, `SymbolSummary`, `AssetSummary` rows | SECONDARY (data) [S2] |

Note: fractional-share *trading* of whole orders (IBKR fractional shares feature) is **not** `FracShare`; those are ordinary `ExchTrade` rows with fractional `quantity`, `exchange="IBKR"` and code `FP` or `RP` in `notes` (e.g. `quantity="-0.7" exchange="IBKR" notes="FP;L"`) - SECONDARY (data) [S5#181].

### 2.5 `openCloseIndicator` values

| Value | Meaning | Confidence |
|---|---|---|
| `O` | Opening trade | SECONDARY (data); official code table has `O` = Opening Trade [D3] |
| `C` | Closing trade | SECONDARY (data); [D3] |
| `C;O` | One execution both closes the existing position and opens the opposite one (e.g. long 100, sell 200) | SECONDARY (data) reported by a user in [S5] issue #15; SECONDARY (code) [C1][C4] |
| `""` (empty) | FX (`CASH`) trades; `TradeCancel`/`FracShareCancel` rows; `SymbolSummary`/`AssetSummary` rows | SECONDARY (data) [S1][S2] |
| `-` | Seen on `Order` rows for cancelled orders | SECONDARY (data) [S1][S2]; [C1] maps it to UNKNOWN |

For `C;O` the closed part can be derived from the Lot rows that follow (sum of Lot quantities); the remainder is the opening part ([C4] does this). Whether `O;C` ordering can occur is UNCLEAR.

### 2.6 `notes` / `code` codes

Full official table - CONFIRMED [D3] (identical in the default-statement Codes page):

| Code | Description |
|---|---|
| `A` | Assignment |
| `AEx` | Automatic exercise for dividend-related recommendation |
| `Adj` | Adjustment |
| `Al` | Allocation |
| `Aw` | Away Trade |
| `B` | Automatic Buy-in |
| `Bo` | Direct Borrow |
| `C` | Closing Trade |
| `CD` | Cash Delivery |
| `CP` | Complex Position |
| `Ca` | Cancelled |
| `Co` | Corrected Trade |
| `Cx` | Part or all of this transaction was a Crossing executed as dual agent by IB for two IB customers |
| `ETF` | ETF Creation/Redemption |
| `Ep` | Resulted from an Expired Position |
| `Ex` | Exercise |
| `G` | Trade in Guaranteed Account Segment |
| `GEA` | Expiration or Assignment resulting from offsetting positions |
| `HC` | Highest Cost tax lot-matching method |
| `HFI` | Investment Transferred to Hedge Fund |
| `HFR` | Redemption from Hedge Fund |
| `I` | Internal Transfer |
| `IA` | This transaction was executed against an IB affiliate |
| `INV` | Investment Transfer from Investor |
| `L` | Ordered by IB (Margin Violation) |
| `LD` | Adjusted by Loss Disallowed from Wash Sale |
| `LI` | Last In, First Out (LIFO) tax lot-matching method |
| `LT` | Long-term P/L |
| `Lo` | Direct Loan |
| `M` | Entered manually by IB |
| `MEx` | Manual exercise for dividend-related recommendation |
| `ML` | Maximize Losses tax basis election |
| `MLG` | Maximize Long-Term Gain tax lot-matching method |
| `MLL` | Maximize Long-Term Loss tax lot-matching method |
| `MSG` | Maximize Short-Term Gain tax lot-matching method |
| `MSL` | Maximize Short-Term Loss tax lot-matching method |
| `O` | Opening Trade |
| `P` | Partial Execution |
| `PI` | Price Improvement |
| `Po` | Interest or Dividend Accrual Posting |
| `Pr` | Part or all of this transaction was executed by the Exchange as a Crossing by IB against an IB affiliate ... classified as a Principal and not an agency trade |
| `R` | Dividend Reinvestment |
| `Rb` | Rebill |
| `RED` | Redemption to Investor |
| `Re` | Interest or Dividend Accrual Reversal |
| `Ri` | Reimbursement |
| `RI` | Recurring Investment |
| `SI` | This order was solicited by Interactive Brokers |
| `SL` | Specific Lot tax lot-matching method |
| `SO` | This order was marked as solicited by your Introducing Broker |
| `SS` | Customer designated this trade for shortened settlement ... |
| `ST` | Short-term P/L |
| `SY` | Positions that may be eligible for Stock Yield |
| `T` | Transfer |

Codes that exist in the wild but are **not** in IBKR's Flex Codes table - SECONDARY (code) [C1 enums.py]:

| Code | Meaning per ibflex |
|---|---|
| `FP` | IB acted as principal for the fractional share portion of this trade (also SECONDARY (data): `FP;P`, `FP;L`) |
| `RP` | IB acted as riskless principal for the fractional share portion of this trade |
| `AFx` | AutoFX conversion resulting from trading |
| `D` | IB acted as Dual Agent (Trade Confirmation report only) |
| `XCH` | Mutual fund exchange |
| `ADR` | ADR fee |
| `LF` | Liquidation - Loss Flattening |

Format and behaviour (SECONDARY (data) unless noted):

- Separator is `;`. A trailing `;` occurs (`notes="P;"`) [S1 file 01]. Codes are **case-sensitive** (`Ri` vs `RI`, `Co` vs `CO`...). [C1] also splits on `,` for other sequence attributes.
- On `Trade` (EXECUTION) rows the open/close information is in `openCloseIndicator`; `notes` carried only other codes in every sample (`""`, `P`, `LI`, `A`, `Ep`, `Ca`, `L`, `FP;P`, `FP;L`). On `Order` rows `notes` did include it (`C;LI`, `O`, `O;P`, `Ca`) [S2]. Do not rely on `O`/`C` being absent or present in `notes`.
- `LI`, `HC`, `ML`, `SL`... on a closing trade state which lot-matching method IBKR used for `cost`/`fifoPnlRealized`/Lot rows. No code = FIFO (IBKR default). A tax tool that must apply its own FIFO cannot trust Lot rows when one of these codes is present.
- `ST` / `LT` appear on `Lot` rows and lot-level `OpenPosition` rows (US holding-period classification).
- `Ep` on option expiry book trades, `A` on both legs of an assignment, `Ex` expected on both legs of an exercise (the `Ex` case was not present with `notes` in any sample - INFERRED by symmetry).
- `Ca` on `TradeCancel` / `FracShareCancel` rows; `Co` expected on `TradeCorrect` rows (no sample).
- `Po` / `Re` on `ChangeInDividendAccrual`, `SLBFee`, `TierInterestDetail` rows.

### 2.7 `buySell` and quantity sign

| `buySell` | `quantity` sign | Notes | Confidence |
|---|---|---|---|
| `BUY` | positive | | SECONDARY (data) |
| `SELL` | negative | | SECONDARY (data) |
| `BUY (Ca.)` | **negative** (reverses the buy) | Cancel of a buy: `quantity="-450" proceeds="2444.4" cost="-2444.4"` | SECONDARY (data) [S1 file 09][S5#55] |
| `SELL (Ca.)` | **positive** (reverses the sell) | `quantity="0.744" buySell="SELL (Ca.)" transactionType="FracShareCancel"` | SECONDARY (data) [S2] |
| `EXCHANGE BUY`, `EXCHANGE SELL` | ? | Mutual fund exchange | SECONDARY (code) [C1] |
| `""` | | `AssetSummary` rows | SECONDARY (data) |

IBKR's sign convention for its integration files confirms the cancel signs: "If buy 100 = 100; If sell 100 = -100; If cancel buy = 100; If cancel sell = -100" - note this official text says cancel buy = **+100**, which is the opposite of what Flex XML samples show (-450 for a cancelled buy). CONFIRMED for the integration file [D28]; for Flex use the observed behaviour and verify.

On `Lot` rows `buySell` repeats the closing trade's side, but `quantity` has the sign of the *position that is being closed* (section 3).

### 2.8 Money arithmetic (verified on samples; INFERRED where not stated by IBKR)

For a `Trade` row, with `m` = multiplier:

- `tradeMoney = quantity * tradePrice * m` (bonds/bills: `/100`).
- `proceeds = -tradeMoney`. CONFIRMED sign rule [D2].
- `netCash = proceeds + ibCommission + taxes`. CONFIRMED [D2]. Checked: `729.18 + (-1.019038222) = 728.160961778` [S2].
- Opening trade: `cost = -netCash` (buy: positive; short sale: negative, e.g. `-369.340197`). CONFIRMED wording [D2], signs SECONDARY (data) [S2].
- Closing trade: `cost` = basis of the lots closed, with the sign of the closing direction (closing sell: negative, e.g. `-3902.53`; buy-to-close: positive, e.g. `268.747298`).
- `fifoPnlRealized = netCash + cost`. Checked: `728.160961778 - 3902.53 = -3174.369038`; `-55.64915 + 268.747298 = 213.098148` [S2]. INFERRED from the official wording "proceeds of the closing trade plus commissions and then adding the basis".
- `mtmPnl = (closePrice - tradePrice) * quantity * m`. CONFIRMED wording [D2].
- All amounts are in the trade `currency`; `fxRateToBase` converts to account base currency.

### 2.9 Dates and times

| Attribute | Semantics | Confidence |
|---|---|---|
| `dateTime` | Execution timestamp. For book trades the conventional time is `16:20:00`; for corporate-action generated FracShare rows it equals the corporate action's `dateTime` (`20:25:00`), which can be **weeks before** `tradeDate` (`dateTime="20220523;202500" tradeDate="20220628"`) | SECONDARY (data) [S2][S3] |
| `tradeDate` | "The date of the execution". Since June 2019 it "matches that of the Trade Confirmation Flex report" [D23]; per [D28] "Clearing trade date (per local exchange)". For cancels it is the original trade date | CONFIRMED wording [D2][D23]; nuance SECONDARY |
| `reportDate` | "The date of the statement" on which the row appears. Later than `tradeDate` for cancels/corrections (`tradeDate=20221202 reportDate=20221205`), for exercise/assignment (`dateTime=20210511;162000 reportDate=20210512`), for corporate-action rows (next business day) | CONFIRMED wording [D2]; behaviour SECONDARY (data) |
| `settleDateTarget` | Expected settlement date | CONFIRMED wording [D2] |
| `orderTime` | When the order was submitted (date+time); can be days before execution (`orderTime=20200903` for a fill on `20200909`) | SECONDARY (data) [S3] |
| `openDateTime` | Only on Lot / lot-level OpenPosition rows: when the lot was opened | SECONDARY (data) |
| `holdingPeriodDateTime` | Holding period start; differs from `openDateTime` only for wash sales | CONFIRMED wording [D2] |

Time zone: timestamps are US Eastern time. Evidence: the new suffix `EDT` in [S1 file 32]; jamsix/ib-edavki issue #38 ("FURS is ok with EST timezone"); the fixed conventional times 16:20 / 20:20 / 20:25. No IBKR doc statement found - SECONDARY. Consequence: a trade on an Asian/European exchange can carry a `dateTime` date that differs from the local calendar date; `tradeDate` is the exchange-local clearing date.

Which date a statement period filters on (trade date vs report date) is UNCLEAR; samples show rows whose `tradeDate`/`dateTime` precede `fromDate` but whose `reportDate` is inside the period (cancels, late tax corrections), which suggests **reportDate**. INFERRED.

### 2.10 Identifier semantics

| Attribute | Normal exchange trade | Book trade (expiry / assignment / exercise, incl. the delivered stock/future leg) | FracShare (corp-action cash in lieu) | TradeCancel | Confidence |
|---|---|---|---|---|---|
| `transactionID` | Unique per execution row | Unique | Unique | New id for the cancel row | SECONDARY (data) |
| `tradeID` | Unique per execution | Present (option leg and stock leg have different ids) | **Empty** | Empty in [S5#55]/[S2]; equal to nothing useful | SECONDARY (data) |
| `ibOrderID` | Order id; **shared by all partial executions of the same order** (3 executions with `ibOrderID="339580463"`, and the `Order` row carries the same value) | **Equal to the row's own `transactionID`** (`transactionID="16372510016" ibOrderID="16372510016"`; also `2381339439`/`2381339439` in a 2011 sample and `90000000002` in a 2025 sample) | **Equal to the row's own `transactionID`** (`646863322`/`646863322`; `1222538553`/`1222538553`; `14185523764`/`14185523764`) | The **original order's** id (= `origOrderID`) | SECONDARY (data) [S2][S3][S5#181][C1 tests] |
| `ibExecID` | e.g. `0001390d.6573170d.01.01` | Empty | Empty | Empty | SECONDARY (data) |
| `origTradeID` / `origOrderID` / `origTransactionID` | empty / `0` / `0` | empty / `0` / `0` | - | Point to the cancelled trade | SECONDARY (data) |

Consequences for a tax tool:

- Grouping executions by `ibOrderID` to rebuild "one order" is safe for exchange trades and harmless for book/FracShare rows (each is its own group). [C4] groups by `ibOrderID` + `openCloseIndicator`.
- Corporate actions do **not** create `Trade` rows for the share exchange itself (only `CorporateAction` rows); the only Trade rows they create are `FracShare` cash-in-lieu sales. SECONDARY (data) [S3][S5#181].
- Position transfers do **not** create `Trade` rows; they appear in `Transfers` only. SECONDARY (data) [S3 ibkr_cash_flows.xml]. (`TradeTransfers` is a different thing: DVP / away-broker trade transfers [D18].)
- **ID number spaces are per IB entity, not global** - INFERRED from samples: IBLLC-US and IB-UK rows in 2020 are in the same ~1.2e10-1.4e10 range (`13699137552`, `14273003705`), whereas IB-CE/IB-IE accounts created by the 2021 migration start from small numbers (`4332001` on 2021-01-28; `95495146` on 2021-03-03; `1180785117` in June 2022 on IB-IE; `631773003` in Dec 2023 on IB-CE). The same account after migration still references the old large ids in Lot rows (section 3). A tool merging several accounts should key on (`accountId` or entity, `transactionID`), not on `transactionID` alone, until uniqueness across entities is verified.

### 2.11 Bonds and bills (`accruedInt`)

SECONDARY (data) [S5#98][S5#120][S3 ibkr_bond.xml]:

- `quantity` = face amount (e.g. `5000`), `tradePrice` = percent of par (`98.42`), `tradeMoney = quantity * tradePrice / 100` (`4921`), `multiplier="1"`.
- `accruedInt` on a buy is **negative** (`-2.39`, `-25.69`) = accrued interest paid to the seller. It is **not** included in `proceeds`, `netCash` or `cost` (`netCash = proceeds + commission = -4926.5`).
- The accrued interest is also posted as a `CashTransaction` of `type="Bond Interest Paid"`, `description="PURCHASE ACCRUED INT X 6 1/4 03/15/26"`, with `tradeID` = the bond trade's `tradeID` and (in that sample) the same `transactionID` as the trade.
- Coupons: `CashTransaction type="Bond Interest Received"`, `description="BOND COUPON PAYMENT (T 0 1/8 09/15/23 - United States Treasury T 0 1/8 09/15/23)"` or `"BOND COUPON PAYMENT (X 6 1/4 03/15/26)"`; `dateTime` is date-only.
- Maturity / redemption is a `CorporateAction` (types `BM`, `TM`), not a Trade - see section 5.
- Sale of a bond (sign of `accruedInt`, "SALE ACCRUED INT" description) - no sample; UNCLEAR.

### 2.12 CFD and FX rows

- CFD (SECONDARY (data) [S3 ibkr_cfd.xml]): `proceeds`/`cost` are notional (`proceeds="901.4" cost="-901.4"`), `netCash` = commission only (`-1`), realized P/L appears on the closing trade (`fifoPnlRealized="79.753"`). Financing is in `CFDCharges`; dividends on CFDs come as `CashTransaction type="Payment In Lieu Of Dividends"` with `description="MUn(120549262) PAYMENT IN LIEU OF DIVIDEND (ICFDUK Dividend)"` (conid in the parentheses instead of ISIN).
- FX (`assetCategory="CASH"`, symbol `EUR.USD`): `quantity` in the first currency, `tradePrice` = rate, `proceeds` in the second currency (`currency` attribute), `netCash="0"`, `cost="0"`, `openCloseIndicator=""`, `ibCommissionCurrency` = base currency. FX lots are in `FxPositions`/`FxTransactions`, not in Trades. SECONDARY (data) [S1].

---

## 3. `Lot` rows (Closed Lots)

All of this section is SECONDARY (data) from [S2], [S3] and [S5#181] plus INFERRED arithmetic; IBKR documents none of it beyond "Level of Detail: Executions, orders or closed lots" [D2].

`Lot` has the **same attribute set as `Trade`** (79 attributes in [S2]) but most are empty. Filled vs empty:

| Attribute | Value on a Lot row |
|---|---|
| `levelOfDetail` | `CLOSED_LOT` |
| identification (`accountId`, `currency`, `fxRateToBase`, `assetCategory`, `symbol`, `description`, `conid`, `isin`, `multiplier`, option fields) | The security **as it is at the time of the closing trade** (new conid/ISIN/symbol after a split or rename) and the closing trade's `fxRateToBase` |
| `dateTime`, `tradeDate`, `reportDate` | Those of the **closing** trade |
| `openDateTime` | When this lot was opened (original acquisition timestamp) |
| `holdingPeriodDateTime` | Same as `openDateTime` unless wash-sale adjusted |
| `transactionID` | **The `transactionID` of the opening Trade row** (not of the closing trade). Verified: PRSO buys `transactionID="631773003"` (2023-12-08 11:31:30) and `"631777458"` (11:40:47) in the 2023 file; the 2024 file's Lot rows carry `transactionID="631773003" openDateTime="20231208;113130"` and `transactionID="631777458" openDateTime="20231208;114047"` [S5#181]. [C4] relies on exactly this link |
| `quantity` | Size of the part of the lot closed by this trade, **with the sign of the position**: positive for a long lot (closing trade is a SELL with negative quantity), negative for a short lot (`quantity="-1"` under a BUY-to-close). Sum of absolute Lot quantities = absolute quantity of the closing part of the trade |
| `tradePrice` | **Cost basis per unit of the lot** (`cost / quantity / multiplier`, commission included): `1821.88 / 9 = 202.431111111`. It is not the closing price and not the raw opening trade price |
| `cost` | Basis of the closed part, sign of the position: positive for long lots, negative for short lots (`-268.747298`). Opposite sign to the closing Trade's `cost` |
| `fifoPnlRealized` | Realized P/L of this lot part; the Lots sum to the closing Trade's `fifoPnlRealized` (`-1457.799519 - 837.783066 - 878.786453 = -3174.369038`) |
| `buySell` | Same as the closing trade (`SELL` when closing a long, `BUY` when closing a short) |
| `openCloseIndicator` | `C` |
| `notes` | `ST` or `LT` |
| `exchange` | Exchange of the **opening** trade (`NYSE`, `VIRTU`, `HRTMID`...), not of the closing trade |
| `tradeID`, `ibOrderID`, `ibExecID`, `transactionType`, `proceeds`, `ibCommission`, `netCash`, `settleDateTarget`, `orderTime`, `orderType`, `isAPIOrder` | Empty |

Behaviours:

- **Partially closed lots**: the Lot row carries only the closed part, with `cost` prorated (lot of 100 shares pre-split = 2.5 post-split, `0.075` closed, `cost="0.611151"` = 20.3717 * 0.075 / 2.5). The same opening `transactionID` then reappears in Lot rows under later closing trades (`transactionID="13370165471"` under two different sells) [S3].
- **Short positions**: Lot `quantity` and `cost` negative, `buySell="BUY"`, `openCloseIndicator="C"`; `openDateTime` = when the short was opened [S2].
- **After splits / ISIN changes**: Lot rows are expressed in **post-event units and identifiers** but keep the original `transactionID` and `openDateTime`. The opening Trade row (in an older statement) is in pre-event units with the old conid/ISIN. E.g. opening buy `quantity="27" conid="533782050"`; after a 1-for-40 reverse split the Lot shows `quantity="0.675" conid="675381376"` with the full original cost `5.573988` [S5#181]. A tool that links Lots to opening trades must not compare quantities or conids directly.
- **Lots inherited through a merger**: a `FracShare` sale of 0.744 TTWO (created by the Zynga->TTWO merger of 2022-05-23) has a Lot with `openDateTime="20201109;123255"`, `exchange="HRTMID"`, `transactionID="14227037435"` - i.e. the open date and opening transaction of the *predecessor* security's purchase are carried over [S2]. INFERRED interpretation; consistent with IBKR keeping holding periods across reorganisations.
- **Lots opened in a migrated account**: in [S2] (an `IB-IE` account) lots opened 2020-11..2021-01-04 carry ids in the old global range (`14227037435`, `14279683905`, `14565078910`, `14779442035`) while lots opened from 2021-03 carry small new-entity ids (`95495146`, `103155964`, `309499590`). The lot-level OpenPositions of the same account show `openDateTime` back to 2015 with `originatingTransactionID="5946409139"`. So **after an entity migration, Lot rows in the new account keep the original `openDateTime` and reference the `transactionID` of the trade in the old account** - a Trade row that exists only in the old account's statements. INFERRED from ID patterns in one sample; this is the single most important thing to confirm on real data (section "Unverified").
- **Lots created by corporate actions or transfers - is there an opening Trade row?** No Trade row exists for shares received through a corporate action or a transfer (2.10). What `transactionID` such a Lot carries when closed is not shown by any sample. The closest evidence is the lot-level `OpenPosition` of a rights-issue lot: `openDateTime="20211126;202500" originatingOrderID="" originatingTransactionID="718768595"` [S2], and IBKR's statement "If the lot originates from an ACATS transfer or a corporate action, there is no available [originating order] ID" - CONFIRMED [D10]. So expect a Lot `transactionID` that matches **no Trade row** (probably the `CorporateAction`/`Transfer` row's `transactionID`) - UNCLEAR, verify. [C4] handles the miss by printing "Open trade with transactionID=... is missing. Report not complete!".
- **Cancelled trades** have no Lot rows (jamsix/ib-edavki issue #55 observation) - SECONDARY (data).
- Lot rows follow the account's lot-matching method (FIFO by default; `LI` = LIFO etc. on the closing trade). They are IBKR's matching, not necessarily the tax authority's.

Related: lot-level `OpenPosition` rows (`levelOfDetail="LOT"`) expose `openDateTime`, `holdingPeriodDateTime`, `originatingOrderID`, `originatingTransactionID`, `code` (`ST`/`LT`) - CONFIRMED fields [D10], values SECONDARY (data) [S2].

---

## 4. Option life cycle, cash settlement, futures

Official statement - CONFIRMED [D22]: "When an option position is assigned or exercised, no realized P&L is computed on the option position itself. Instead, the premium received/paid when the option was originally sold/bought are included in P/L realized when the stock position resulting from the option assignment/exercise is closed."

Official `OptionEAE` description - CONFIRMED [D7]: the section "includes any exercise, assignment and expiration activity for stocks, options, futures, futures options and structured products; as well as cash settlement for index options and structured products." `Transaction Type`: "Assignment, Exercise or Expiration. Assignment underlying Transaction Types are either Sell (call option) or Buy (put option). Exercise underlying Transaction Types are Sell (put option) or Buy (call option)."

### 4.1 What appears in `Trades` (SECONDARY (data) [S1 file 02][S3 ibkr_year1.xml, ibkr_option_split.xml][S4][C1 tests])

| Event | Option row | Underlying row |
|---|---|---|
| **Expiration** (worthless) | `transactionType="BookTrade" exchange="--" tradePrice="0" proceeds="0" ibCommission="0" netCash="0" notes="Ep" openCloseIndicator="C"`; `buySell`/`quantity` close the position (short: `BUY`, `+2`; long: `SELL`, negative); `dateTime="<expiry>;162000"`; `cost` = basis of the position (short call: `cost="184.37131"`), `fifoPnlRealized` = full premium (`184.37131`; for a long option it is the negative premium); `closePrice="0"` | none |
| **Assignment** (short option) | Same as expiration but `notes="A"` and **`fifoPnlRealized="0"`** even though `cost` shows the premium basis (`cost="519.332708"`); `closePrice` = option's market close (e.g. `18.0856`) | `assetCategory="STK" transactionType="BookTrade" exchange="--" notes="A"`, `tradePrice` = **strike** (`42.5`), `quantity` = +/-(contracts x multiplier), `proceeds` = strike x shares (`4250`), small `ibCommission` possible (`-0.033575`), same `dateTime` (`...;162000`), `reportDate` = next day, different `tradeID`, `openCloseIndicator` `O` or `C` depending on the existing stock position |
| **Exercise** (long option) | `BookTrade`, `tradePrice="0"`, `SELL`, negative quantity; code expected `Ex` (attribute not present in the only sample); `OptionEAE` type `Exercise`; exercise fee possible on FOP (`ibCommission="-2.47"`) | `BookTrade` in the underlying at the strike (`FUT ... tradePrice="1.265"` for a 1.265 call), `OptionEAE` type `Buy`/`Sell` |
| **Cash-settled exercise** (index option, e.g. VIX) | `BookTrade ... SELL quantity="-1" tradePrice="0"` - the Trade row does **not** show the settlement value | No underlying trade. `OptionEAE` has two rows: `transactionType="Exercise" quantity="-1"` and `transactionType="Cash Settlement" quantity="0"`. Where the cash amount is carried (that row's `proceeds`? a cash line?) is UNCLEAR - IBKR's Statement of Funds code `ADJ` includes "Option Cash Settlements" [D12] |

Premium folding on assignment (INFERRED from one worked sample, [S3 ibkr_year1.xml]): stock leg `proceeds="4250" ibCommission="-0.033575" cost="-3706.792" fifoPnlRealized="1062.507133"`, option leg `cost="519.332708" fifoPnlRealized="0"`. Check: `4250 - 0.033575 - 3706.792 + 519.332708 = 1062.507133`. So **the option premium is added to the stock leg's `fifoPnlRealized`, but the stock leg's `proceeds`, `netCash` and `cost` attributes are NOT adjusted** (they stay at strike x shares). When the stock leg is an *opening* trade (put assigned / call exercised), `cost` of the stock row was plain strike x shares in [S1 file 02] (`cost="5000"`, option `cost="49.5"`, both `fifoPnlRealized="0"`); the premium is then folded into basis later - how it shows up in the eventual closing trade's Lot `cost` is UNCLEAR (verify).

For a tax tool this means: if the tax rules need "option closed at 0 and stock acquired/sold at strike" the Trade rows give exactly that; if they need IBKR-style premium folding, `fifoPnlRealized`/Lot `cost` must be used instead of `proceeds`.

### 4.2 `OptionEAE` rows

Attributes (official fields [D7] -> XML, names SECONDARY (code) [C1] / (data) [S3]): identification block, `date`, `transactionType`, `quantity`, `tradePrice`, `markPrice` (official "Close Price"), `proceeds`, `commisionsAndTax` (sic - misspelled in the XML), `costBasis`, `realizedPnl`, `fxPnl`, `mtmPnl`, `tradeID` (= `tradeID` of the corresponding Trade row), plus newer `relatedTradeID`, `subCategory`, etc.

`transactionType` values: `Assignment`, `Exercise`, `Expiration` (option rows); `Buy`, `Sell` (underlying rows); `Cash Settlement`. CONFIRMED for the first five [D7]; `Cash Settlement` SECONDARY (code [C1], data [S4]).

Quirks: numeric attributes in this section are **formatted strings with thousands separators and fixed decimals** (`costBasis="21,792.73"`, `mtmPnl="1,808.56"`, `tradePrice="0.0000"`), unlike Trades - SECONDARY (data) [S3][C1 tests]. `quantity` sign: for the option row it is the closing quantity (`1` for a short call assigned, `-1` for a long exercised, `6` for short FOP expired, `-3` for long calls expired).

Everything in OptionEAE duplicates Trade rows (linked by `tradeID`); a tool using Trades does not need it, except possibly for the cash-settlement amount.

### 4.3 Futures (mostly UNCLEAR)

- `Trade` rows for `FUT`: `tradePrice` = quoted price, `multiplier` = contract multiplier (`125000`), `tradeMoney = quantity * tradePrice * multiplier` (`-1 * 1.265 * 125000 = -158125`), commission in `ibCommission`. SECONDARY (data) [S4] (that query exports few fields).
- `proceeds`, `netCash`, `cost`, `fifoPnlRealized` for futures: no sample with these attributes. IBKR's integration guide says of its "Net" column: "For Futures and CFDs, this is the transaction MTM" [D28], and CFD rows in Flex show `netCash` = commission only [S3]; expect futures to behave like CFDs (notional in `proceeds`/`cost`, realized P/L on the closing row, daily variation margin in cash reports rather than Trades). UNCLEAR - verify.
- Futures delivered by FOP exercise are `BookTrade` rows at the strike [S4].
- Cash settlement / expiry of a future (final settlement trade? `Ep`?): no source. UNCLEAR.
- [C4] treats `FUT` like any derivative: price = `tradePrice * multiplier`, quantity from Trade, lots from `Lot` rows. SECONDARY (code).

---

## 5. Corporate actions (`CorporateAction` rows)

### 5.1 Attributes

Official fields - CONFIRMED [D4]; XML names SECONDARY (code [C1]) and (d) = seen in data.

| XML attribute | Official field | Notes |
|---|---|---|
| identification block (`accountId`, `acctAlias`, `model`, `currency`, `fxRateToBase`, `assetCategory`, `subCategory`, `symbol`, `conid`, `securityID`, `securityIDType`, `cusip`, `isin`, `figi`, `listingExchange`, `underlying*`, `issuer`, `multiplier`, `strike`, `expiry`, `putCall`, `principalAdjustFactor`) (d) | "of the position related to the corporate action" | Identifies **the security of this row (leg)**, which may be the old security, the new one, or a temporary line |
| `description` (d) | "The description of the corporate action" | Structured text, see 5.3 |
| `actionDescription` (d) | - | Same text as `description` in every sample |
| `reportDate` (d) | "The day that the corporate action is reflected on the statement" | Usually the business day after `dateTime`; can be much later (`dateTime="20211126;202500" reportDate="20211209"`) |
| `dateTime` (d) | "The date and time of the corporate action" | Conventional time `20:25:00` ET on the effective date (ex-date eve); `19:45:00` seen on tender rows. Date-only on SUMMARY rows |
| `amount` (d) | "The value related to the corporate action" | Cash leg; observed = `-proceeds` (see 5.4) |
| `proceeds` (d) | "The proceeds related to the corporate action" | Cash received: positive |
| `value` (d) | "The value related to the corporate action" | Market value of the shares added (+) / removed (-) |
| `quantity` (d) | "The quantity related to the corporate action" | Signed position change of this row's security |
| `fifoPnlRealized` (d) | Realized P/L | Non-zero only when cash is received (cash merger, maturity) |
| `mtmPnl` (d) | MTM PNL | |
| `code` (d) | Code | Empty in all samples |
| `type` (d) | two-letter type (table below). "We've added a new field, Type, to the Corporate Actions section ... two-letter code" [D23] | Empty/absent in old files and queries that do not select it |
| `transactionID` (d) | "Unique ID for this transaction" (added July 2019 [D23]) | One per row; legs of one action get consecutive ids |
| `actionID` (d) | - (not in [D4]) | **Same value on all legs of one corporate action**; also carried by related `CashTransaction` rows (dividends) and FracShare trades' `positionActionID`? (the latter UNCLEAR). Absent in older files |
| `levelOfDetail` (d) | - | `DETAIL` or `SUMMARY` |
| `costBasis` | - | SECONDARY (code) [C1]; not seen |

### 5.2 `type` codes

Official table - CONFIRMED [D4] (identical "Flag Codes" in [D28]):

| Code | Type | Seen in data? typical description / rows |
|---|---|---|
| `FS` | Forward Split | (d) one row when conid/ISIN unchanged; `quantity` = shares **added** |
| `RS` | Reverse Split | (d) two rows (old removed, new added) |
| `FI` | Issue Forward Split | - |
| `SO` | Spin Off | (d) one row for the received security |
| `CO` | Contract Spin Off | - |
| `TC` | Merger | (d) cash merger, stock merger, cash+stock merger, liquidation |
| `SD` | Stock Dividend | (d) one row, `quantity` = shares added, `value` = their market value |
| `CD` | Cash Dividend | - (cash dividends normally come as CashTransactions) |
| `HD` | Choice Dividend Delivery | - |
| `HI` | Choice Dividend Issue | - |
| `IC` | Issue Change | (d) CUSIP/ISIN change, two rows |
| `TO` | Voluntary Conversion (IBKR's label; ibflex calls it TENDER) | (d) "TENDERED TO", two rows |
| `TI` | Tender Issue | - |
| `DW` | Delist Worthless | (d) "DELISTED", one row removing the position, proceeds 0 |
| `RI` | Subscribable Rights Issue | (d) one row adding the rights |
| `SR` | Subscribe Rights | - (description "SUBSCRIBES TO ()" per [C2]) |
| `DI` | Dividend Rights Issue | - |
| `ED` | Expire Dividend Right | - |
| `PI` | Share Purchase Issue | - |
| `OR` | Asset Purchase | - |
| `GV` | Generic Voluntary | - |
| `CC` | Contact (sic) Consolidation | - |
| `CS` | Contract Split | - |
| `CA` | Contract Soulte (a type of cash settlement) | - |
| `BC` | Bond Conversion | - |
| `BM` | Bond Maturity | (d) also used for full call / early redemption |
| `TM` | Tbill Maturity | (d) |
| `CI` | Convertible Issue | - |
| `CP` | Coupon Payment | - |
| `PC` | Partial Call Issue | - |
| `FA` | Fee Allocation | - |
| `UE` | Unknown Event | - |
| `UB` | Unbooked Trades | only in [D28] |

Additional codes in ibflex but not in IBKR's table - SECONDARY (code) [C1]: `CH` (choice dividend), `CT` (CFD termination), `PV` (proxy vote).

`type` is not reliable alone: a 1-for-3 split is `RS`, a 4-for-1 is `FS`; `BM` covers both maturity and early call; and old files have no `type` at all. [C4] ignores `type` and parses `description`.

### 5.3 Description text patterns

General shape (SECONDARY (code) [C2 regexes.py], (data) [C2 corpact_descriptions.txt][S3][S5]):

```
<SRC_SYMBOL>(<SRC_ISIN_or_CUSIP>) <ACTION TEXT> (<ROW_SYMBOL>, <ROW_SECURITY_NAME>, <ROW_CUSIP_or_ISIN>)
```

- The **prefix** names the *source* security of the action (the same on all legs).
- The **trailing parenthesis** names the security of *this row* - it is how legs are told apart; it matches the row's own `symbol`/`isin`.
- The third element of the trailing parenthesis is empty for options and CFDs: `(GME   230120P00005000, GME 20JAN23 5 P, )`.
- For CFDs the prefix has the conid instead of an ISIN: `TSLAn(131067756) SPLIT 3 FOR 1 (TSLAn, USD TSLA, )`.
- The prefix symbol can be absent: `(US912797HA87) TBILL MATURITY (...)`, `(CA30252D1033) DELISTED (...)`.
- A 14-digit timestamp can be glued in front of a ticker: `20230213002014GNUS` [S5#181], which is why [C2] uses `(\d{14,14})?` in front of tickers.
- Security names can contain commas and parentheses (`VERTICAL SEARCH WORKS, INC. - PRIVATE COMPANY`), so parse the trailing parenthesis from the right, not with a naive split.
- XML-escaped characters occur (`S&amp;P`).

| Action | Example description (prefix + action text) | Rows generated | `type` |
|---|---|---|---|
| Forward split, same conid | `GME(US36467W1099) SPLIT 4 FOR 1 (GME, GAMESTOP CORP-CLASS A, US36467W1099)` | 1 row: `quantity="3"` per share held = shares added. Short positions and options get negative deltas (`quantity="-1"` for a short call in a 2-for-1; `quantity="-2"` for a short CFD in a 3-for-1) | `FS` |
| Split with new conid/ISIN (typical for reverse splits) | `PRSO(US71360T1016) SPLIT 1 FOR 40 (PRSO, PERASO INC, US71360T2006)` and `... (PRSO.OLD, PERASO INC, US71360T1016)` | 2 rows, same `actionID`: old security `quantity="-350"` (symbol now `X.OLD`, old conid), new security `quantity="8.75"` (new conid). `amount`=`proceeds`=`value`=0. Often followed by a `FracShare` Trade selling the fraction | `RS` |
| ISIN/CUSIP change, rename | `AXGT(BMG0750W2037) CUSIP/ISIN CHANGE TO (US8293991043) (SIOX, SIO GENE THERAPIES INC, US8293991043)` and `... (AXGT.OLD, AXOVANT GENE THERAPIES LTD, BMG0750W2037)` | 2 rows: `-900` old, `+900` new | `IC` |
| Spin-off | `GE(US3696041033) SPINOFF  5371 FOR 1000000 (WAB, WABTEC CORP, 929740108)` (two spaces after SPINOFF) | 1 row for the received security, `value` often 0; parent position untouched. Sometimes the received line is a temporary `X.SPO` security (`subCategory="TENDER"`, `listingExchange="CORPACT"`) later converted by a `TC` | `SO` |
| Stock dividend | `002129(CNE1000000B8) STOCK DIVIDEND 1 FOR 4 (002129, TCL ZHONGHUAN RENEWABLE EN-A, CNE1000000B8)` | 1 row: `quantity="50" value="1595" proceeds="0"` | `SD` |
| Cash merger / acquisition / liquidation | `ATVI(US00507V1098) MERGED(Acquisition) FOR USD 95.00 PER SHARE (...)`; `JMLP(US67075E1082) MERGED(Liquidation) FOR USD 1.1047 PER SHARE (...)`; `NILSY.TEN(466992534) MERGED(Voluntary Offer Allocation)  FOR USD 30.60000000 PER SHARE (...)`; `MOSH(US5906501078) ACQUIRED FOR USD 0.012984 PER SHARE (...)` | 1 row: `quantity` negative, `proceeds` positive, `amount` = -proceeds, `value` negative, `fifoPnlRealized` set | `TC` |
| Stock merger | `NTRP(US64129T2078) MERGED(Acquisition) WITH US71678J1007 1 FOR 5 (NTRP, ...)` and `... (PTPI, ...)` | 2 rows: old `-110` (`value` negative), new `+22` (`value` positive); `fifoPnlRealized="0"` | `TC` |
| Cash and stock merger | `SRNGU(G8354H100) CASH and STOCK MERGER (Acquisition) DNA WS 1 FOR 5, US37611X1000 1 FOR 1 AND USD 1.23 (...)` | 3 rows: old `-111` with `proceeds="136.53"`; new stock `+111`; new warrant `+22` | `TC` |
| Tender / voluntary election | `UUU(CA91701P1053) TENDERED TO CA91701P1TN3 1 FOR 1 (UUU, ...)` and `... (UUU.TEN2, ... - TENDER FOR CASH CAD, CA91701P1TN3)` | 2 rows moving the position into a temporary line (`.TEN`, `.EXC`, `.TMP`, `.CNT`, `.ESC`), later resolved by a `TC` row on the temporary line | `TO` |
| Rights issue | `698(KYG8917X1218) SUBSCRIBABLE RIGHTS ISSUE  1 FOR 2 (2965, TONGDA GROUP HOLDINGS LTD - RIGHTS, KYG8917X1RTS)` | 1 row adding the rights | `RI` |
| Delisting / worthless | `(KYG8917X1390) DELISTED (2965, TONGDA GROUP HOLDINGS LTD - RIGHTS, KYG8917X1390)` | 1 row removing the position, `proceeds="0"` | `DW` |
| Bond maturity / call | `(US912CALAN84) BOND MATURITY FOR USD 1.03125 PER BOND (...)`; `(US91282CDA62) FULL CALL / EARLY REDEMPTION FOR USD 1.00 PER BOND (...)` | 1 row: `quantity="-2000" proceeds="2062.5" amount="-2062.5" fifoPnlRealized="781"` | `BM` |
| T-bill maturity | `(US912797HA87) TBILL MATURITY (912797HA8, B 10/10/23, US912797HA87)` | 1 row: `quantity="-5000" proceeds="5000" amount="-5000" fifoPnlRealized="77.1"` | `TM` |
| Oversubscription | `OVER SUBSCRIBE <ticker> (<isin>) AT <price> <ccy>` | per [C2] regex only | ? |

### 5.4 Signs, levels, pitfalls

- `quantity`: negative = security leaves the account, positive = arrives. SECONDARY (data).
- `proceeds` positive = cash received; `amount` has the **opposite** sign (`amount="-30600" proceeds="30600"`). SECONDARY (data) [C1 tests][S1][S5#120]. Why `amount` is negative for money received is UNCLEAR; prefer `proceeds`.
- `value`: market value change of this leg (negative on removal). Not a tax basis.
- `levelOfDetail`: both `SUMMARY` and `DETAIL` rows are emitted if both are selected. `SUMMARY` rows have a **date-only** `dateTime` and aggregated quantity; `DETAIL` rows have the time and can be **split per tax lot** (one leg appears as `-757223` and `-300000`) [S3 ibkr_chain_upzs_gmpr.xml]. Use one level and net per (`actionID`, `conid`).
- Corrections are booked as offsetting rows of the same description (`-50000` then `+40000` on the same leg) [S3 ibkr_ic_four_legs.xml]; [C2] nets and cancels corporate actions by fingerprint before interpreting them.
- Symbol suffix conventions for the superseded/new line are inconsistent: `.OLD` (most common), new line with OTC `D` suffix (`UPZSD`, `EWLLD`, `VSTRD`), `.NEW` (`SQQQ.NEW` while the old keeps `SQQQ`), timestamp prefix (`20230213002014GNUS`). Use `conid`/`isin`, never the symbol, to tell old from new. SECONDARY (data).
- The ratio is only in the text (`SPLIT 1 FOR 40`), never in an attribute; odd ratios occur (`5371 FOR 1000000`, `378372 FOR 10000000000`). [C4] and [C2] parse it with regexes.
- New shares from a corporate action have no Trade row; cost basis and open date of the new lots are not in the CorporateAction row. They can only be obtained from later Lot rows / lot-level OpenPositions.

---

## 6. Cash transactions (`CashTransaction` rows)

### 6.1 Attributes

Official fields - CONFIRMED [D5]: Account ID, Alias, Model, Currency, Asset Class, FX Rate to Base, Symbol, Description, Conid, Security ID (+type), CUSIP, ISIN, FIGI, Underlying Conid/Symbol, Issuer, Date/Time, Amount, Type, Trade ID, 871(m) Withholding, Code. XML names SECONDARY (code [C1]) / (d).

| XML attribute | Notes |
|---|---|
| identification block (`accountId`, `currency`, `fxRateToBase`, `assetCategory`, `subCategory`, `symbol`, `conid`, `securityID`, `securityIDType`, `cusip`, `isin`, `figi`, `listingExchange`, `issuerCountryCode`, ...) (d) | Filled for security-related rows (dividends, their tax, ADR fees, bond interest); **empty `symbol`/`conid`/`isin` and `assetCategory=""` for account-level rows** (broker interest and its withholding, deposits, market-data fees). [C4] uses `conid != ""` to tell dividend tax from interest tax |
| `description` (d) | See 6.3 |
| `dateTime` (d) | "The date and time of the cash transaction". Dividends and their tax: `<date>;202000` (conventional 20:20:00). Interest, coupons, many deposits: **date only** (`20221205`). Fees: real timestamps (`20230302;170343`) |
| `settleDate` (d) | Settlement/value date (newer attribute) |
| `reportDate` (d) | Statement date on which the row was booked |
| `exDate` (d), `availableForTradingDate` (d) | Newer attributes; `exDate` filled for dividends in 2025 samples, empty otherwise |
| `amount` (d) | Signed, in `currency`. Income positive; tax, fees, interest paid negative; reversals flip the sign |
| `type` (d) | See 6.2 |
| `tradeID` (d) | Empty except rows tied to a trade (purchase accrued interest, commission adjustments) |
| `code` (d) | Empty in all samples |
| `transactionID` (d) | Unique per DETAIL row; **empty on SUMMARY rows** [C4] |
| `actionID` (d) | Links a dividend, its withholding-tax lines and later corrections of the same payment (`actionID="136178726"` on all of them). `0`, empty or absent on interest rows and in older files |
| `clientReference` (d) | Empty |
| `levelOfDetail` (d) | `DETAIL` / `SUMMARY` |

### 6.2 `type` values

IBKR does not enumerate them in the reference. All values below are SECONDARY.

| `type` | Used for | Source |
|---|---|---|
| `Dividends` | Cash dividends, return of capital, reversals | (code) [C1][C3][C4]; (data) |
| `Payment In Lieu Of Dividends` | PIL on lent/short shares, CFD dividend adjustments | (code); (data) [S3][S5#2] |
| `Withholding Tax` | Tax on dividends, on PIL, and on broker interest | (code); (data) |
| `Broker Interest Received` | Credit interest; SYEP securities-lending interest (IB-UK/IB-IE style) | (code); (data) |
| `Broker Interest Paid` | Debit (margin) interest | (code); (data) [S1] |
| `Bond Interest Received` | Coupons | (code); (data) |
| `Bond Interest Paid` | Accrued interest paid on purchase | (code); (data) [S3] |
| `Other Fees` | Market data, monthly minimum, ADR fees, dividend fees | (code); (data) |
| `Broker Fees` | Selected in [C4]'s README; per jamsix/ib-edavki issue #102 the IB-CE "CYEP"/"SYEP" income arrives under this type. No sample row seen | (code) [C4 doh_obr.py] |
| `Commission Adjustments` | e.g. `COMMISS COMPUTED AFTER TRADE REPORTED (EWLL)`, `Refund (BOND, 200, 2026-06-23)` | (code); (data) |
| `Deposits/Withdrawals` | Cash movements. Also spelled `Deposits & Withdrawals` (ibflex's canonical form) and `Deposits` ([C3] accepts all three) | (code); (data) |
| `Advisor Fees` | | (code) [C1][C3]; (data) [S1] |
| `Management Fees` | | (code) [C3] only |
| `871(m) Withholding` | IBKR says 871(m) withholding "details are included in the Activity Flex Query Cash Transactions section" [D23] and lists a field of that name [D5]; exact `type` string UNCLEAR | CONFIRMED existence only |
| `Price Adjustments` | In the request list; no source found. IBKR's Statement of Funds lists "Price Adjustments" under code `ADJ` [D12] | UNCLEAR |
| `Carbon Credits`, `Bill Pay`, `Other Income`, `Debit Card Activity` | Not found in any source | UNCLEAR |

Because the list is open-ended, a tool should treat unknown types as "ignore with warning".

### 6.3 Description patterns (SECONDARY (data) [S1][S3][S5])

Dividends (`type="Dividends"`):

- Current: `EXPO(US30214U1025) CASH DIVIDEND USD 0.24 PER SHARE (Ordinary Dividend)`
- Older order of amount/currency: `ORCL(US68389X1054) CASH DIVIDEND 0.19000000 USD PER SHARE (Ordinary Dividend)`
- Space before the ISIN parenthesis and no "PER SHARE": `TAL (CA71677J1012) CASH DIVIDEND CAD 0.033828 (Ordinary Dividend)`, `XOM (US30231G1022) CASH DIVIDEND USD 0.8381 (Ordinary Dividend)`
- Very old, no ISIN: `GCM.TO CASH DIVIDEND USD 0.6900000000 - US TAX`
- Thousands separators in the rate: `KRDIV(KR0000000001) CASH DIVIDEND KRW 1,550 PER SHARE (Return of Capital)`
- Dividend kind in the trailing parenthesis: `(Ordinary Dividend)`, `(Return of Capital)`, `(Mixed Income)` (typical for Irish ETFs), `(Bonus Dividend)`/others not verified. [C2] treats "return of capital" and "interimliquidation" (case-insensitive) as return of capital.
- The symbol in the description is the symbol **at payment time**; the row's `symbol` attribute can later differ (`symbol="RITM"` with description `NRZ(US64828T2015) ...`; `symbol="GOVS"` with `SYB3(IE00B6YX5F63) ...`).
- [C3]'s per-share regex: `^.*DIVIDEND( [\w]{3})? (?<dividendPerShares>[\.,\d]+)( [\w]{3})? PER SHARE .*$`.

Reversals:

- `TAL (CA71677J1012) CASH DIVIDEND CAD 0.0338275 - REVERSAL (Ordinary Dividend)` (negative amount)
- `TRSY(US1111111111) CASH DIVIDEND USD 0.500000 PER SHARE (Ordinary Dividend) - REVERSAL`
- `... PER SHARE (Reversal)`
- [C2] detects reversals by `"REVERSAL" in memo or "CANCEL" in memo`. A reversal is usually followed by a re-booking with a slightly different rate or amount (`456.61` -> `-456.61` -> `456.6`), and the transactionID order is not chronological/logical (jamsix/ib-edavki issue #136).

Payment in lieu: `TWO(US90187B4086) PAYMENT IN LIEU OF DIVIDEND (Ordinary Dividend)`; old form with empty symbol and a leading space: ` PAYMENT IN LIEU OF DIVIDEND (Ordinary Dividend)` with empty `dateTime`/`transactionID` (a SUMMARY-like row) [S5#2].

Withholding tax on dividends (`type="Withholding Tax"`, security attributes filled):

- `EXPO(US30214U1025) CASH DIVIDEND USD 0.24 PER SHARE - US TAX` - same prefix as the dividend, suffix ` - <2-letter country> TAX` (`US`, `CA`, `RU`...).
- On PIL: `TWO(US90187B4086) PAYMENT IN LIEU OF DIVIDEND - US TAX`; also `TAL (CA71677J1012) CASH DIVIDEND CAD 0.033828 PAYMENT IN LIEU OF DIVIDEND - US TAX`.
- There is no attribute linking a tax row to its dividend except `actionID` (newer files). Without it, tools match on date + symbol + description prefix ([C4] uses longest common substring of the descriptions).
- Several tax rows per dividend are normal (MLP: `-1.94` on pay date and `-0.53` two months later with the same description).

Fees tied to a dividend (`type="Other Fees"`, security attributes filled): `SGN(US8688612048) CASH DIVIDEND USD 0.088051 PER SHARE - FEE`; `ERIC(294821608) ADR Fee USD 0.02 PER SHARE - FEE`.

Broker interest (`symbol=""`, `conid=""`, `assetCategory=""`, date-only `dateTime`):

- Credit interest: `EUR CREDIT INT FOR MAY-2024`, `RUB CREDIT INT FOR MAY-2020` (`type="Broker Interest Received"`)
- Debit interest: `USD DEBIT INT FOR DEC-2019` (`type="Broker Interest Paid"`; a `CAD DEBIT INT FOR JAN-2013` row also appeared as `Broker Interest Received` with a positive amount)
- Securities lending: `USD IBKR MANAGED SECURITIES (SYEP) INTEREST FOR NOV-2022` (`type="Broker Interest Received"`)
- IB-CE cash yield programme: `USD CYEP Income for Aug-2023` seen by a user in Statement of Funds; in CashTransactions it is under `Broker Fees` (jamsix/ib-edavki issue #102) - exact description string not captured.
- Withholding on interest: `WITHHOLDING @ 20% ON CREDIT INT FOR NOV-2022` (`type="Withholding Tax"`, `conid=""`, `amount="-5.45"`, date-only). Seen on IB-IE accounts (Irish 20% tax). Several months can be booked on the same day.

Other: `CASH RECEIPTS / ELECTRONIC FUND TRANSFERS`, `DISBURSEMENT INITIATED BY <name>`, `BALANCE OF MONTHLY MINIMUM FEE FOR MAR 2013`, `R******09:NASDAQ (UTP TAPE C) LEVEL 1 FOR MAR 2023`, `PURCHASE ACCRUED INT X 6 1/4 03/15/26`, `BOND COUPON PAYMENT (...)`, `Dividend cash adjustment` (as `Deposits/Withdrawals`).

### 6.4 Date semantics and late corrections (SECONDARY (data))

- For a normal dividend `dateTime` (date part) = `settleDate` = pay date and `reportDate` = same or next business day. Cases where they differ: `dateTime="20180312;202000" settleDate="20180315" reportDate="20180315"`; `dateTime="20241227;202000" reportDate="20241230"`.
- **Late withholding-tax corrections keep the original dividend's `dateTime` and `settleDate`; only `reportDate` (and `transactionID`) are new.** Examples: `dateTime="20200621;202000" reportDate="20210226"` amounts `+1.68` and `-0.21`; `dateTime="20190515;202000" reportDate="20200217" amount="8.97"`; `dateTime="20250401;202000"` with report dates `20251121` and `20260206` [S3][S1 file 23]. Description is identical to the original tax row. The `symbol` attribute on the correction can be the renamed symbol (`RITM`) or `X.OLD`.
- Consequences: (a) filtering by year on `dateTime` (as [C4] does) attributes the correction to the dividend's year even though it was booked a year later, so a report run for year N must also read year N+1 statements ([C4]'s README says exactly that); (b) which statement period a row falls into follows `reportDate` - INFERRED.
- Dividend reversals behave the same way (`dateTime` original, `reportDate="20240901"`).
- Ex-dates are in `ChangeInDividendAccruals` (`exDate`, `payDate`, `grossRate`, `tax`, `fee`), or the newer `exDate` attribute.

### 6.5 `levelOfDetail` SUMMARY vs DETAIL

If both are selected the same money appears twice. Observed: a `SUMMARY` row and a `DETAIL` row with identical description/date/amount for SYEP interest [S1 file 14?] and for a deposit [S3]; the SUMMARY row has `transactionID=""`. [C4] skips every CashTransaction whose `transactionID` is empty (commit "Ignore levelOfDetail=SUMMARY CashTransactions"). Whether SUMMARY aggregates several DETAIL rows (per day/description) is UNCLEAR.

---

## 7. Transfers and account migrations

### 7.1 `Transfer` rows

Official fields - CONFIRMED [D6]: "This section shows position transfers to or from another broker ... ACATS ... ATON ... The section also displays internal transfers." Fields: identification block, Report Date ("date of the transfer being initiated"), Date, Type ("ACATS, Internal, etc."), Direction ("In or out"), Transfer Company ("name of the contra broker"), Transfer Account, Transfer Account Name, Quantity, Transfer Price, Position Amount ("market value of the position"), Position Amount in Base, P/L Amount ("realized P/L associated with the transfer"), P/L Amount in Base, Code, Transaction ID (added mid-2017 [D23]).

XML (SECONDARY (code [C1]), (d) [S3 ibkr_cash_flows.xml][C1 tests]): `reportDate`, `date`, `dateTime`, `settleDate`, `type`, `direction`, `company`, `account`, `accountName`, `deliveringBroker`, `quantity`, `transferPrice`, `positionAmount`, `positionAmountInBase`, `pnlAmount`, `pnlAmountInBase`, `fxPnl`, `capitalGainsPnl`, `cashTransfer`, `code`, `clientReference`, `transactionID`, `levelOfDetail` (`TRANSFER` seen), `positionInstructionID`, `positionInstructionSetID`.

| Attribute | Values |
|---|---|
| `type` | `INTERNAL`, `ACATS` (old spelling `ACAT`), `ATON`, `FOP`, `OTC`, `INTERCOMPANY` - SECONDARY (code) [C1]; `INTERNAL` and `ACATS` (d) |
| `direction` | `IN`, `OUT` (`-` = unknown) |
| `company` | Contra broker name or `--` |
| `account` | Counterparty account id |

Observed rows:

- Security: `assetCategory="STK" symbol="AMZN" type="INTERNAL" direction="IN" company="--" account="<other account>" quantity="7" transferPrice="0" positionAmount="1234.56" pnlAmount="0" cashTransfer="0" transactionID="24055511103" dateTime="20230602;104520"`.
- Cash: `assetCategory="CASH" symbol="--" description="TRANSFER FROM <acct> TO <acct>" quantity="0" cashTransfer="-12345" levelOfDetail="TRANSFER"`.

**The Transfer row has no cost basis and no open date.** `transferPrice` was `0` and `positionAmount` is market value. Lot-level detail exists as a separate element `TransferLot` inside `<Transfers>` (ibflex defines it with `quantity`, `transferPrice`, `pnlAmount`, `code="ST"`, `deliveringBroker`) - SECONDARY (code) [C1]; IBKR's 2015 note says "The Transfers section now includes transferred lots. Transferred lots include transferred costs but not transferred profit and loss" for default statements [D23]. Whether a Flex `TransferLot` carries cost and open date, and which query option produces it, is UNCLEAR.

### 7.2 IBKR entity migrations (IB UK -> IB CE / IB IE / IB LUX in early 2021; IB CE -> IB IE in mid 2024)

What is established:

- Each migration gave the client a **new account id** under the same login; the old account becomes "Migrated"/closed. To get all data the Flex query must be run with all accounts selected (Open, Closed and Migrated). SECONDARY - [C4 README], jamsix/ib-edavki issues #6, #39, #138, #211.
- Account-id prefix heuristics collected by the ib-edavki maintainers (issue #138) - community knowledge, not official: IB-UK `U3xxxxxx`, `U4xxxxxx`; IB-CE `U50-U54xxxxx`, `U6-U9xxxxxx`, `U10xxxxxx`; IB-IE `U55-U59xxxxx`, `U11xxxxxx`, `U16xxxxxx`. Use `AccountInformation.ibEntity` instead.
- Positions keep their **original open date and originating ids** in the new account: lot-level OpenPositions on an IB-IE account show `openDateTime` values from 2015/2016 with `originatingOrderID`/`originatingTransactionID` in the old numbering [S2]. SECONDARY (data), one account.
- Closing trades in the new account produce Lot rows whose `transactionID`/`openDateTime` point at the **opening trade in the old account** (section 3). INFERRED from [S2]. If true, joining Lot -> opening Trade works across the migration only when the old account's statements are also loaded, and only if the id is unique across both accounts.

What is not established (UNCLEAR - no sample of the migration day itself):

- Whether the position move appears in `Transfers` (and with which `type`: `INTERNAL` or `INTERCOMPANY`), with `direction="OUT"` rows in the old account and `IN` rows in the new, or does not appear at all.
- Whether any `Trade` rows are generated by the migration.
- Whether dividend accruals / WHT corrections for payments made in the old account are booked in the old or the new account after migration (`fromAcct`/`toAcct` attributes exist on `ChangeInDividendAccrual` [D13] and probably serve this).
- A user reports wrong FIFO across two concurrently open accounts in jamsix/ib-edavki (issue #171) - unrelated to IBKR's format but a reminder that IBKR's Lot matching is **per account**, while a tax authority may want FIFO across accounts.

---

## 8. `AccountInformation`

Official fields - CONFIRMED [D8]; XML names SECONDARY (code [C1]) / (d) [S1][S2][S3].

| XML attribute | Official field / values |
|---|---|
| `accountId` (d) | Account number |
| `acctAlias` (d), `model` (d) | Alias, model |
| `currency` (d) | "The base currency of your account" |
| `name` (d) | Account name (personal data) |
| `accountType` (d) | One of: Individual (Single), Institution Master, Institution Client, Advisor Master, Advisor Master Consolidated, Advisor Client, Broker Master, Broker Master Consolidated, Broker Client, Fund Advisor. Observed strings: `Individual`, `Broker Client`, `Advisor Client` |
| `customerType` (d) | Individual, Joint, Trust, IRA, Corporate, Partnership, Limited Liability Corporation, Unincorporated Business, IRA variants. Observed: `Individual`, `Partnership` |
| `accountCapabilities` (d) | "Cash, Margin, Portfolio Margin"; comma-separated list in XML (`Portfolio Margin,IBPrime`) |
| `tradingPermissions` (d) | Comma-separated (`Stocks,Options,Warrants,Bonds,Forex,Mutual Funds`) - not in [D8] |
| `dateOpened` (d), `dateFunded` (d), `dateClosed` (d) | Dates in query format; `dateClosed=""` when open. `dateFunded` can precede `dateOpened` on migrated accounts (`dateOpened="20210727" dateFunded="20200414"`; `dateOpened="20210111" dateFunded="20180611"`) - i.e. `dateFunded` survives a migration, `dateOpened` is the new account's |
| `lastTradedDate` (d) | Newer attribute |
| `street`, `street2`, `city`, `state`, `country`, `postalCode` (d) | Mailing address. `country` is a full name (`Austria`, `United Kingdom`), `state` like `AT-4` |
| `streetResidentialAddress`, ..., `countryResidentialAddress`, `postalCodeResidentialAddress` (d) | Residential address |
| `masterName` (d) | Master account name |
| `ibEntity` (d) | "The IB company where the account is held" |
| `primaryEmail` (d) | Email |
| `registeredRepName`/`registeredRepPhone`, `accountRepName`/`accountRepPhone` (d) | Introducing-broker fields |
| (newer, no XML name known) | Beneficiary Designations, SYEP Enrollment Status, Dividend Reinvestment Status, Date of Birth, Unsigned/Pending Documents Status, LIFO/FIFO Cost Basis Preference Setting, Recurring Deposits/Withdrawals - listed in [D8] (page updated May 2026); XML attribute names UNCLEAR |

`ibEntity` values:

| Value | Entity | Confidence |
|---|---|---|
| `IBLLC-US` | Interactive Brokers LLC | CONFIRMED [D8]; (d) [S3] |
| `IB-UK` | Interactive Brokers (U.K.) Ltd | CONFIRMED [D8]; (d) [S1] |
| `IB-UKL` | (IB UK Ltd, "IBUKL" segment) | CONFIRMED [D8] |
| `IB-CAN` | IB Canada | CONFIRMED [D8] |
| `IB-JP` | IB Securities Japan | CONFIRMED [D8] |
| `IB-IN` | IB India | CONFIRMED [D8] |
| `IB-CE` | Interactive Brokers Central Europe Zrt. (Hungary) | SECONDARY (data) [S1]; (code) [C4 ib-affiliates.xml] |
| `IB-IE` | Interactive Brokers Ireland Ltd | SECONDARY (data) [S2]; (code) [C4] |
| `IB-LUX` | Interactive Brokers Luxembourg SARL | SECONDARY (code) [C4 ib-affiliates.xml] only - no data sample |
| `IB-AU`, `IB-HK`, `IB-SG` | Australia / Hong Kong / Singapore | UNCLEAR - not found in any source |

IBKR's official list in [D8] is out of date (it omits IB-CE/IB-IE/IB-LUX which demonstrably occur).

A statement can lack `AccountInformation` or the `ibEntity` field if not selected; [C4] then prints "IB Entity for account ... not found in flex statement. Check your report settings."

---

## 9. Configurable formats and options

### 9.1 Date/time formats - CONFIRMED [D23, December 2015 note]

"When creating a new Activity Flex Query ... you can now specify the date format, time format and date/separator":

| Setting | Options (default first) |
|---|---|
| Date Format | `yyyyMMdd` (default), `yyyy-MM-dd`, `MM/dd/yyyy`, `MM/dd/yy`, `dd/MM/yyyy`, `dd/MM/yy`, `dd-MMM-yy` |
| Time Format | `HHmmss` (default), `HH:mm:ss` |
| Date/Time Separator | `;` semicolon (default), `,` comma, `' '` single space, no separator |

"Existing Flex Queries will use the default values." Default combined form: `20240102;202500`.

Practical notes:

- `MM/dd/yyyy` and `dd/MM/yyyy` cannot be told apart from the data; ibflex assumes US order and does not implement the `dd/MM` forms [C1 parser.py]. With "no separator" a parser has to split by length. A tool should either require the defaults or auto-detect and reject ambiguous formats. [C4] hard-requires the defaults (`split(";")`, `strptime("%Y%m%d %H%M%S")`).
- Some attributes are **date-only even though named `dateTime`** (interest and coupon CashTransactions, SUMMARY corporate actions, some Transfers) - SECONDARY (data).
- Legacy data has other shapes: `2013-03-05, 19:45:00` (comma + space) and a `T` separator with a UTC offset - SECONDARY (code) [C1 parser.py]; (data) [S1 file 01].
- A time zone suffix has appeared in a recent sample: `dateTime="20261005;06:11:35 EDT"`, `orderTime="20261005;04:05:04 EDT"`, `whenGenerated="20261008;03:29:39 EDT"` [S1 file 32]. Whether this is a new time-format option or a general change is UNCLEAR - verify on a current report, and make the parser tolerant of a trailing ` <TZ>`.
- Placeholders for "no date": `""` and `--` (`openDateTime="--"`) [S1 file 34]. Other null markers: `-`, `N/A`; ibflex also treats `MULTI` as null in summary rows [C1].

### 9.2 General Configuration options

- "In this section, choose other formatting options such as the Date Format, Time Format, Date/Time Separator, etc." and "'Include Audit Trail fields' includes: Brokerage Order ID, Order Reference, Volatility Order Link, Order Placement Time" - CONFIRMED [D11].
- **Include Canceled Trades**, **Include Currency Rates**, **Breakout by Day**, "Display Account Alias in Place of Account ID", "Profit and Loss" mode: I found no IBKR page describing these (web search quota ran out before I could locate one). What can be said:
  - Include Currency Rates: when enabled the statement gets the `ConversionRates` section (`<ConversionRate reportDate fromCurrency toCurrency rate/>`), one row per currency pair per day against base currency - SECONDARY (data) [S1: ~29,000 rows in three files]; `rate="-1"` means "not available" ([C3] skips it). [D20] describes the section: "an overview of the exchange rates versus base currency for the report period."
  - Include Canceled Trades: presumably controls whether `TradeCancel`/`BUY (Ca.)` rows (and the trades they cancel) are emitted - UNCLEAR. Whether a cancelled trade's original row is still present when the option is off is unknown.
  - Breakout by Day: presumably one `FlexStatement` per day instead of one per period ([S1 file 29] shows three `FlexStatement`s for the same account, which may be this) - UNCLEAR.
  - "Run Flex Query Reports using Base P&L" (Oct 2018 [D23]) adds base-currency P/L splits (`capitalGainsPnl`, `fxPnl`).
- Delivery configuration: Format XML / CSV / Text (Pipe) / Text (Tab); Period choices: Last Business Day, Last Business Week, Last Month, Last Quarter, Last 30 Calendar Days, Last 365 Calendar Days, Last N Calendar Days, Month to Date, Quarter to Date, Year to Date (+ custom range when running) - CONFIRMED [D24][D23].

### 9.3 Limits - CONFIRMED

- Flex Web Service date overrides: "From Date / to Date Override (yyyymmdd - up to 365 days)", "Period Override (up to 365 days)" [D27]. "Last N Calendar Days ... a number from 1 to 365" [D23]. So one run covers at most 365 days; a full calendar year fits, a leap year needs care (366 days).
- "Saved Flex Queries are available for the four previous calendar years and from the start of the current calendar year." [D25] - older years cannot be re-downloaded later; users must archive yearly files.
- Web service tokens: valid 6 hours by default; requests need a `User-Agent` header; version 3 URL `.../FlexWebService/SendRequest?t=TOKEN&q=QUERY_ID&v=3` then `.../GetStatement` [D27].
- Large requests go to batch processing (> 20,000 activities or > 250 accounts); statements > 100 MB are not produced online [D23].

---

## 10. Quirks relevant to tax tools

| Topic | Finding | Confidence |
|---|---|---|
| Fractional shares from corporate actions | Cash in lieu is a `Trade` with `transactionType="FracShare"`, `exchange="--"`, no `tradeID`/`ibExecID`, `ibOrderID == transactionID`, `dateTime` = corporate action time, `tradeDate`/`reportDate` possibly weeks later, with normal `Lot` rows. Without the preceding corporate action applied, it looks like a sale with no matching buy (jamsix/ib-edavki issue #121) | SECONDARY (data) |
| Fractional share trading | Ordinary `ExchTrade` rows with fractional `quantity`, `exchange="IBKR"`, `notes` containing `FP` or `RP`; a single order can produce a whole-share execution plus a fractional one | SECONDARY (data) [S5#181] |
| Quantities | Arbitrary decimals (`0.675`, `4228.892`, `1143.28313142`); parse as decimal, not float/int | SECONDARY (data) |
| Trade cancels | Separate row: `transactionType="TradeCancel"`, `buySell="BUY (Ca.)"`/`"SELL (Ca.)"`, reversed `quantity`/`proceeds`/`cost`, `notes="Ca"`, `openCloseIndicator=""`, `exchange="--"`, `ibCommission="0"`, `origTradeID`/`origOrderID`/`origTradePrice`/`origTradeDate` (+ `origTransactionID` in newer files) identify the cancelled trade; `ibOrderID` = original order; `dateTime`/`tradeDate` = original trade; `reportDate` later. No Lot rows. The original trade row stays in its own (earlier) statement, so both must be netted. [C2] pairs by `origTradeID` if present, else by opposite quantity; [C3] pairs by `origTransactionID` | SECONDARY (data, code) |
| Trade corrections | `TradeCorrect` / code `Co` exist per ibflex and the Codes table; a correction in practice shows up as cancel + new trade (`FracShareCancel` then `FracShare` at the corrected price in [S2]). `changeInPrice`/`changeInQuantity` never non-zero in samples | SECONDARY / UNCLEAR |
| Symbols change | Renames (`NRZ`->`RITM`, `GNUS`->`TOON`), `.OLD`/`.NEW`/`D`-suffix lines after corporate actions, timestamp-prefixed symbols, exchange-specific symbols for the same ISIN (`GOVS` vs `SYB3`). Old statements keep the old symbol; `SecuritiesInfo` in a new statement shows the current one | SECONDARY (data) |
| `conid` stability | Stable across pure renames (`conid="169688387"` for NRZ and RITM) and across forward splits; **changes** with ISIN/CUSIP changes and most reverse splits (two CorporateAction rows give old and new). One conid per listing/currency, so the same ISIN traded on two exchanges has two conids | SECONDARY (data) |
| ISIN / CUSIP presence | `isin` filled for stocks/ETFs/bonds in all recent samples; empty for OPT/FUT/FOP/CFD/FX. `cusip` often empty outside US accounts ("CUSIP information is available only if you are subscribed to the CUSIP Service market data subscription" [D9]). `securityID` mirrors one of them per `securityIDType`. Very old files have neither. ISINs change on corporate actions; temporary lines have pseudo-ISINs (`SPNNND240328`, `US254TMP9913`, `KYG8917X1RTS`). [C4] keys instruments by ISIN > CUSIP > securityID > conid > symbol and maintains an ISIN-change map from `CUSIP/ISIN CHANGE TO` rows | CONFIRMED (CUSIP note) + SECONDARY |
| Empty attributes | Unselected fields are absent; selected-but-not-applicable fields are `""`. Other null spellings: `--`, `-`, `N/A`, `0` (ids), `0.0`, `0.0 ()`, `0.0 (null)`, `MULTI`, `BASE_SUMMARY` (as `currency` on base-currency summary rows in InterestAccruals/CashReport/DebitCard) | SECONDARY (data, code) |
| Number formats | Plain decimals in most sections; negative zero (`proceeds="-0"`); thousands separators in `OptionEAE` (`"21,792.73"`) and inside descriptions (`KRW 1,550`); padded strings (`multiplier="    1"`) in old rows | SECONDARY (data) |
| Summary/detail duplication | Trades (5 levels), CashTransactions, CorporateActions, ChangeInDividendAccruals, OpenPositions, TransactionTaxes can each emit summary and detail rows for the same event | SECONDARY (data) |
| Multi-account statements | One `FlexStatement` per account in one file; identifiers (`transactionID`, `tradeID`) are only known to be unique per entity; the same security can be held in two accounts, and IBKR's lots are per account | SECONDARY / INFERRED |
| Year boundaries | Rows are placed in statements by booking (`reportDate`), not by economic date; late tax corrections and cancels appear in the next year's file with the original `dateTime`. Opening trades of positions closed this year are in earlier years' files; a Lot's `transactionID` may be unresolvable if those files (or the pre-migration account) are not supplied | SECONDARY (data) / INFERRED |
| 365-day limit and retention | Max 365 days per run; only the current + four previous calendar years are retrievable | CONFIRMED [D27][D25] |
| Lot matching method | `fifoPnlRealized` and Lot rows follow the account's configured method (default FIFO; `LI`, `HC`, `ML`, `SL`... codes on closing trades reveal others). IB-UK/IB-CE/IB-IE accounts can be LIFO (`notes="LI"` on an IB-IE account in [S2]) | SECONDARY (data) + CONFIRMED code meanings [D3] |
| Transaction taxes | Per-trade taxes are in `Trade.taxes` (negative); `TransactionTaxes` rows (`taxDescription` e.g. `UK Stamp Tax`, `French Transaction Tax`; `taxAmount`, `tradeId`, `date`) repeat or add daily charges. Statement of Funds code `TTAX` lists UK Stamp Duty, PTM Levy, French/Italian/Spanish/Belgian transaction tax, HK Stamp Duty [D12] | CONFIRMED list [D12]; rows SECONDARY (data) [S3] |
| Query UI glitch | A user reports that Cash Transactions sub-options sometimes need to be unticked and re-ticked before dividends are exported (jamsix/ib-edavki issue #211) | SECONDARY (anecdote) |

### Supporting sections (short notes)

| Section | Row element | Key attributes / notes | Confidence |
|---|---|---|---|
| Financial Instrument Information | `SecurityInfo` | `assetCategory`, `symbol`, `description`, `conid`, `securityID`, `securityIDType`, `cusip`, `isin`, `figi`, `listingExchange`, `underlyingConid`, `underlyingSymbol`, `underlyingCategory`, `subCategory`, `multiplier`, `strike`, `expiry`, `putCall`, `maturity`, `issueDate`, `type`, `issuer`, `issuerCountryCode`, `currency` (added July 2019 [D23]), `settlementPolicyMethod` (`Delivery`/`Cash` for options), `principalAdjustFactor`, `code`. One row per instrument touched in the period, **with the current symbol** - superseded lines appear as `X.OLD`; the pre-rename symbol may have no row at all (jamsix/ib-edavki issue #35) | CONFIRMED fields [D9]; SECONDARY (data) |
| Open Positions | `OpenPosition` | `position` (official "Quantity"), `markPrice`, `positionValue`, `openPrice`, `costBasisPrice`, `costBasisMoney`, `percentOfNAV`, `fifoPnlUnrealized`, `side` (`Long`/`Short`), `levelOfDetail` (`SUMMARY`/`LOT`), `openDateTime`, `holdingPeriodDateTime`, `code`, `originatingOrderID`, `originatingTransactionID`, `accruedInt`, `reportDate`. Useful as an independent check of remaining lots and cost | CONFIRMED fields [D10]; SECONDARY (data) [S2] |
| Currency Conversion Rate | `ConversionRate` | `reportDate`, `fromCurrency`, `toCurrency`, `rate` (`-1` = n/a). IBKR's rates vs base currency, daily | CONFIRMED [D20]; SECONDARY (data) |
| Change in Dividend Accruals | `ChangeInDividendAccrual` | `date`, `exDate`, `payDate`, `quantity`, `tax`, `fee`, `grossRate`, `grossAmount`, `netAmount`, `code` (`Po` posting, `Re` reversal), `fromAcct`, `toAcct`, `reportDate`, `levelOfDetail`, `actionID`. "Reversals ... for three reasons: correction, cancellation, reversal due to payout in cash" | CONFIRMED [D13]; SECONDARY (data) [S2] |
| Interest Accruals | `InterestAccrualsCurrency` | `currency` (per currency + `BASE_SUMMARY`), `fromDate`, `toDate`, `startingAccrualBalance`, `interestAccrued`, `accrualReversal`, `fxTranslation`, `endingAccrualBalance`. One aggregate row per currency for the whole period - an accrual balance, not payments; not suitable for tax reporting of interest received | CONFIRMED [D14]; SECONDARY (data) [S5#7, #102] |
| Interest Details (Tiers) | `TierInterestDetail` | Daily accruals: `interestType` (`Credit Interest`...), `valueDate`, `tierBreak`, `totalPrincipal`, `rate`, `totalInterest`, `code` | SECONDARY (data) [S5#102] |
| Securities Borrowed/Lent Activity | `SLBActivity` | `date`, `slbTransactionId`, `activityDescription`, `type` (`DirectBorrow`, `DirectLoan`, `ManagedLoan`), `exchange`, `quantity`, `feeRate`, `collateralAmount`, `markQuantity`, `markPriorPrice`, `markCurrentPrice` | CONFIRMED fields [D15]; names SECONDARY (code) |
| SYEP fee details | `SLBFee` | `valueDate`, `startDate`, `type` (`ManagedLoan`), `quantity` (negative = lent), `collateralAmount`, `feeRate`, `fee`, `carryCharge`, `ticketCharge`, `totalCharges`, `marketFeeRate`, `grossLendFee`, `netLendFeeRate`, `netLendFee` ("the amount you receive"), `code` (`Po`), `fromAcct`, `toAcct`, `uniqueID`. **Daily accrual rows**; the monthly cash payment is the CashTransaction | CONFIRMED fields [D16]; SECONDARY (data) [S5#102] |
| Statement of Funds | `StatementOfFundsLine` | Ledger of every cash movement: `date`, `settleDate`, `activityCode`, `activityDescription`, `debit`, `credit`, `amount`, `balance`, `tradeID`, `transactionID`, `levelOfDetail` (`BaseCurrency`/`Currency`). Activity codes: `ADJ`, `ASSIGN`, `BUY`, `CA`, `CINT`, `CO`, `CORP`, `DEL`, `DEP`, `DINT`, `DIV`, `DIVR`, `EXE`, `EXP`, `FOREX`, `FRTAX`, `GEA`, `INTP`, `INTR`, `MFEE`, `OFEE`, `PIL`, `REC`, `SELL`, `STAX`, `TTAX`, `WITH` | CONFIRMED [D12] |
| Transaction Fees | `TransactionTax` | `date`, `taxDescription`, `quantity`, `taxAmount`, `tradeId`, `tradePrice`, `source`, `code`, `levelOfDetail` (`SUMMARY`/`DETAIL`) | CONFIRMED fields [D17]; SECONDARY (data) |
| Sales Taxes | `SalesTax` | `date`, `country`, `taxType`, `payer`, `taxableDescription`, `taxableAmount`, `taxRate`, `salesTax`, `taxableTransactionID`, `transactionID` (VAT/GST on fees) | SECONDARY (code [C1][C3]) |
| Commission Details | `UnbundledCommissionDetail` | Break-down of commission per execution; "available in daily statements" | CONFIRMED [D21] |
| Prior Period Positions | `PriorPeriodPosition` | `date`, `price`, `priorMtmPnl` - MTM on previous day's positions; not tax relevant | CONFIRMED [D19] |
| Incoming/Outgoing Trade Transfers | `TradeTransfer` | Trade-shaped rows for DVP/away-broker trade transfers: `brokerName`, `brokerAccount`, `awayBrokerCommission`, `regulatoryFee`, `direction` (`To`/`From`), `deliveredReceived` (`Delivered`/`Received`), `netTradeMoney`, plus Trade-like fields and `levelOfDetail` | CONFIRMED fields [D18]; enum values SECONDARY (code) |

---

## Unverified / needs checking against a real report

Ordered by impact on a tax calculation.

1. **Lot -> opening trade link across an entity migration.** Take a position bought in the old (IB-UK or IB-CE) account and sold in the new one. Check that the sale's `Lot` rows carry `openDateTime` and `transactionID` equal to the buy `Trade` in the old account's statement. (INFERRED from one sample.)
2. **Uniqueness of `transactionID` across accounts/entities.** Load all statements of all accounts and count `transactionID` collisions between different `accountId`s (same question for `tradeID`, `ibOrderID`).
3. **What the migration itself looks like**: rows in `Transfers` on the migration date in both accounts (`type`, `direction`, `quantity`, `transferPrice`, `positionAmount`, `pnlAmount`, `account`), presence of `TransferLot` rows and whether they carry cost/open date, and whether any `Trade` rows or `fifoPnlRealized` are generated.
4. **Lots for shares that have no opening Trade** (received via corporate action - stock dividend, spin-off, rights, merger - or via ACATS/FOP/internal transfer): when sold, what are the Lot's `transactionID`, `openDateTime` and `cost`? Does the `transactionID` match the `CorporateAction`/`Transfer` row's `transactionID`?
5. **Option assignment/exercise premium handling in Lot rows**: for stock acquired by put assignment or call exercise and later sold, is the option premium included in the Lot `cost`/`tradePrice`? (Stock Trade rows show strike only; one sample shows the premium only in `fifoPnlRealized` of a closing stock leg.)
6. **`notes` on exercise rows** (`Ex`), on the stock leg of an exercise, and `ibOrderID == transactionID` for them (verified only for assignment, expiration and FracShare).
7. **Cash-settled options and futures**: where the settlement cash appears (OptionEAE `Cash Settlement` row `proceeds`? Statement of Funds `ADJ`?), and for `FUT` trades the values of `proceeds`, `netCash`, `cost`, `fifoPnlRealized`, plus how expiry/cash settlement of a future is recorded.
8. **`C;O` trades**: confirm the string, the Lot rows that follow (only the closing part), and how `cost`/`fifoPnlRealized` are split.
9. **Cancelled trades**: with "Include Canceled Trades" on vs off - are the original trade and the `TradeCancel` row both present, in which statements, and do `origTradeID`/`origTransactionID` match? Is `quantity` on `BUY (Ca.)` negative (samples) or positive (IBKR's integration-file doc)?
10. **Statement period filter**: are rows selected by `reportDate` (so a 1 Jan-31 Dec run contains items dated in the previous year and lacks late-booked items of the current year)?
11. **Late withholding corrections**: confirm on real data that `dateTime`/`settleDate` equal the original dividend's and only `reportDate` differs; check whether `actionID` is present to link them, and which account receives them after a migration.
12. **CashTransaction `type` strings actually produced by a real query**, especially `Broker Fees` (CYEP/SYEP on IB-CE), `871(m) Withholding`, `Price Adjustments`, `Deposits/Withdrawals` vs `Deposits & Withdrawals`; exact description strings for SYEP/CYEP interest on IB-CE and IB-IE and for `WITHHOLDING @ ..% ON CREDIT INT`.
13. **SUMMARY vs DETAIL in CashTransactions and CorporateActions**: does SUMMARY aggregate several DETAIL rows, and is `transactionID=""` a reliable SUMMARY marker when `levelOfDetail` is not selected?
14. **`ibEntity` strings** for accounts of each IB entity (expect `IB-UK`, `IB-CE`, `IB-IE`, `IB-LUX`).
15. **Time format with zone suffix** (`HH:mm:ss EDT`): is it now emitted by default or only with a specific option? Also confirm that plain timestamps are US Eastern.
16. **Wash Sales level of detail**: element name and `levelOfDetail` value (only relevant if the option is ever ticked; a tool should probably refuse or ignore it).
17. **Bond sale rows**: sign of `accruedInt`, the matching `Bond Interest Received` cash row and its description; whether `cost`/`fifoPnlRealized` exclude accrued interest.
18. **Fractional-share trading rows**: whether one order yields two executions (whole + fractional) with the same `ibOrderID`, and their `tradeID`/`ibExecID`.
19. **`amount` vs `proceeds` on CorporateAction rows** for cash received (samples show `amount = -proceeds`) and what `value` means for stock dividends/spin-offs (market value at the event - potentially needed for "dividend in kind" taxation).
20. **`subCategory` vocabulary** in real data (e.g. whether preferred shares are `PREFERRED`), and whether ETFs are reliably `ETF` (useful to distinguish funds from shares).
