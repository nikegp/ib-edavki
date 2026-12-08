# ib-edavki specification

What the tool must do: turn Interactive Brokers (IBKR) Activity Flex reports into the four XML
returns a Slovenian tax-resident individual files in eDavki.

| Return | Covers | Spec |
|---|---|---|
| Doh-KDVP | disposals of shares, ETFs, fund units (long and short) | [03-doh-kdvp.md](03-doh-kdvp.md) |
| D-IFI | disposals of derivatives (options, futures, CFDs, certificates, ETN/ETC) | [04-d-ifi.md](04-d-ifi.md) |
| Doh-Div | dividends and fund distributions | [05-doh-div.md](05-doh-div.md) |
| Doh-Obr | interest (broker cash interest, securities lending, bonds, fund interest) | [06-doh-obr.md](06-doh-obr.md) |

Supporting chapters:

- [01-inputs.md](01-inputs.md): IBKR report model, configuration, reference data, exchange rates
- [02-ledger.md](02-ledger.md): instrument identity and classification, FIFO ledger, corporate actions, transfers, option life cycle
- [07-cli-and-outputs.md](07-cli-and-outputs.md): command line, output files, audit report, messages
- [08-open-questions.md](08-open-questions.md): tax questions the official sources do not settle, with the default the tool uses until decided
- [09-scenarios.md](09-scenarios.md): scenario catalogue; every scenario has an ID that the test suite references
- [10-legacy-bugs.md](10-legacy-bugs.md): defects of the pre-rewrite tool (`ib_edavki.py`), confirmed by reproduction

Evidence: [../research/](../research/) holds the research notes with source quotes and URLs
(FURS publications, ZDoh-2, ZDDOIFI, official forms, XSDs and display transforms, IBKR documentation,
and structural observations from real reports).

## Conventions

- Target tax year: 2026 (returns due 1 March 2027, because 28 February 2027 is a Sunday; to be
  confirmed by the FURS public call). Rules that differ for earlier years are noted where they matter.
- Every rule has an ID (`IN-`, `LED-`, `KDVP-`, `IFI-`, `DIV-`, `OBR-`, `CLI-`). Tests cite rule and
  scenario IDs.
- Confidence of each rule: **[C]** confirmed by a primary source, **[I]** inferred from a primary
  source, **[P]** pending an open question (the stated behaviour is the interim default; see chapter 08).
- "Must" is a requirement. "Manual" means the tool cannot produce a correct row and must say so
  (rule CLI-30) instead of producing a wrong one.
- Money and quantities are exact decimals (no binary floating point). Rounding is half-up and happens
  only when a value is written to XML.
- Dates are calendar dates as IBKR reports them (`tradeDate` for trades, the date part of `dateTime`
  for cash rows and corporate actions). No time-zone conversion is applied.

## Principles

1. **The tax ledger is the tool's own.** FIFO is computed by the tool for the taxpayer as a whole,
   across all accounts. IBKR's closed-lot rows are used to cross-check and to recover data that has no
   trade row; they are never the primary source of matching.
2. **Never guess silently.** A missing acquisition, an unknown instrument type, a zero price on a
   cash-settled expiry or an unmatched withholding tax produces a clear message. The tool prefers no
   row to a wrong row.
3. **Order and overlap do not matter.** The result is the same for any order of input files and when
   reports overlap or are passed twice.
4. **Everything is explainable.** Each output row traces back to IBKR rows, the exchange rate used and
   the rule applied (audit report, rule CLI-20).
5. **Offline by default.** Reference data ships with the package. Only Banka Slovenije rates need the
   network, and they are cached.
