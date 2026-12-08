# 07 Command line, outputs, messages

The interface is new; it is not compatible with the pre-rewrite `ib_edavki [-y] [-t] files…`.
User-facing text (help, messages, report) is in Slovenian.

## 1. Commands

| ID | Command | Behaviour |
|---|---|---|
| CLI-01 | `ib-edavki --help`, `--version` | Never reads or writes any file. |
| CLI-02 | `ib-edavki init [--dir DIR]` | Writes a commented `ib-edavki.toml` template. Refuses to overwrite an existing file. Exit code 0. |
| CLI-03 | `ib-edavki generate --year YYYY [--config FILE] [--out DIR] [--rates FILE] [--preview] REPORT…` | Main command. `--year` defaults to the previous calendar year. `REPORT` accepts files and directories (all `*.xml` inside). Writes outputs to `DIR` (default `./edavki-YYYY/`). |
| CLI-04 | `ib-edavki check REPORT…` | Parses inputs and prints what they contain (accounts, entities, periods, sections present, row counts, gaps between periods, missing recommended sections) without producing returns. |
| CLI-05 | `ib-edavki data update` | IN-31. |
| CLI-06 | Missing or invalid configuration | `generate` stops with a message naming the file and field; exit code 2. It does not create files as a side effect. |
| CLI-07 | Exit codes | 0 success (also with warnings); 1 completed with **incomplete** results (at least one instrument or row is manual/incomplete); 2 usage, configuration or input error; 3 network/rates error. |

## 2. Preview mode

| ID | Rule | Conf. |
|---|---|---|
| CLI-10 | `--preview` produces an informative calculation for a year that eDavki does not yet accept (the current year). All dates in the XML are shifted back by whole years so that the tax year becomes the previous calendar year; conversion still uses the rates of the real dates. Output files are written to `DIR/informativno/`, their names start with `INFORMATIVNO-`, and the summary states in capitals that they must not be submitted. | I |
| CLI-11 | Preview never changes `DocumentWorkflowID`: it stays `O`. (`I` is not used by the tool; see OQ-11.) | P (OQ-11) |
| CLI-12 | The shift is `(current year − 1) − tax year` years, so `--preview --year Y` works for any `Y`. 29 February maps to 28 February when the target year is not a leap year. | I |

## 3. Outputs

| ID | File | Rule |
|---|---|---|
| CLI-15 | `Doh-KDVP.xml`, `D-IFI.xml`, `Doh-Div.xml`, `Doh-Obr.xml` | Written only when they have content. UTF-8, XML declaration, indented. Existing files in the output directory are replaced. A form with content is always schema-valid; if the tool cannot make it valid it writes nothing for that form and reports an internal error. |
| CLI-20 | `porocilo.html` and `porocilo.csv` (audit report) | One line per XML row: form, list/instrument, row kind, date, quantity, original unit value and currency, BS rate and its date (marked when a fallback date was used), EUR value, source rows (account, transactionID), rule applied (for example "split 4:1 restated", "IBKR cost basis"). Plus the informative tax estimate per disposal and per form. |
| CLI-20a | `porocilo.csv` columns | `form, list, kind, date, quantity, unit_price, currency, rate, rate_date, unit_value_eur, account, transaction_ids, notes`. One line per XML row (purchase, sale, dividend, interest). `kind` is `purchase`, `sale`, `dividend` or `interest`; `rate`/`rate_date` are empty for EUR; `notes` lists applied rules separated by `; ` (e.g. `LED-50 split 2:1`, `LED-26 IBKR cost basis`, `IN-42 rate of 2026-05-29`). UTF-8, comma-separated, header row first. |
| CLI-21 | `opozorila.txt` (messages) | Everything from section 4, grouped by severity and form; also printed to the terminal. Every message is one line: `<SEVERITY> [<RULE-ID>] <text>`, severity `NEPOPOLNO`, `NAPAKA` or `OPOZORILO`; the text names the instrument (symbol and ISIN when known) or the row. |
| CLI-22 | Summary on the terminal | Per form: file written or reason it was not, number of lists/rows, totals in EUR; then the count of warnings and of incomplete items. |
| CLI-23 | Determinism | Same inputs, configuration, rates and tool version give byte-identical outputs. |

## 4. Messages

Three severities. Every message names the form, the instrument or row, and what the user should do.

| ID | Severity | Cases |
|---|---|---|
| CLI-30 | **Nepopolno** (incomplete; exit code 1) | Missing acquisition (LED-26); manual instrument or corporate action (LED-10k, LED-62, LED-63, LED-66, LED-67); cash-settled option without amount (LED-84); discount security without `[[bond]]` data; accrued bond interest (OBR-06). |
| CLI-31 | **Napaka** (error; exit code 2) | Unreadable or non-Flex XML; unsupported date format (IN-07); required attribute missing (IN-08); `Lot` without `Trade` (IN-05); invalid configuration. One bad file stops the run before anything is written. |
| CLI-32 | **Opozorilo** (warning; exit code 0) | FIFO differs from IBKR lots (LED-40); wash-sale candidates (KDVP-40); rate fallback (IN-42); payer without reference data (DIV-42); foreign tax above treaty rate (DIV-14); unplaced withholding tax (DIV-13, OBR-11); missing tax-year+1 report (DIV-15, KDVP-41); transfer out (LED-72); exempt lots skipped (LED-27); skipped pre-2008 derivative lots (IFI-03); gaps between report periods (CLI-04). |
| CLI-33 | No message is ever produced by an unhandled exception. Unexpected failures report the file and row being processed and exit with code 2. |

## 5. Package

| ID | Rule |
|---|---|
| CLI-40 | Python 3.12 or newer, installable into a virtualenv with `pip install`; entry point `ib-edavki`. |
| CLI-41 | Runtime dependencies are limited to an HTTP client and a hardened XML parser; schema validation of outputs uses the bundled XSDs. |
