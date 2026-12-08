# D-IFI research: tax on gains from derivative financial instruments (ZDDOIFI)

Research date: 2026-12-08. Target: tax year 2026 (return due early 2027), Slovenian tax-resident individual trading through a foreign broker (IBKR).

Confidence labels used throughout:

- **CONFIRMED** - stated by a primary source (statute, FURS publication, official form/instructions, official eDavki schema or stylesheet).
- **DERIVED** - not stated in so many words, but follows directly from a quoted primary source. The reasoning is mine; treat as an interpretation.
- **SECONDARY** - found only in non-official sources (tax advisers, community tools, a FURS letter reproduced by a third party).
- **UNCLEAR** - sources are silent or contradict each other.

---

## 0. Headline findings (read this first)

1. **The rate schedule changed for 2026.** ZDDOIFI-B (Uradni list RS 85/2025, 6 Nov 2025) replaced the holding-period schedule with a **flat 25 % rate for tax years starting 1 Jan 2026 and later**, and deleted the 20-year exemption. The 40 % short-term rate no longer exists for 2026. CONFIRMED.
2. **The deadline for the 2026 return is effectively Monday 1 March 2027**, because 28 Feb 2027 is a Sunday (for 2025, FURS set 2 March 2026 because 28 Feb 2026 was a Saturday). The 2027 public call was not yet published on the research date. DERIVED (FURS precedent) + SECONDARY (Davkomat states 1 Mar 2027).
3. **Acquisition-method codes in D-IFI are A/B/C/D = nakup/dedovanje/darilo/drugo.** The annotations in `D_IFI_4.xsd` (A = vložek kapitala, B = nakup, ...) are copied from Doh-KDVP and are wrong for this form. A purchase is `A`. CONFIRMED (paper form + official XSLT).
4. **The XML carries no computed tax.** The taxpayer supplies rows (date, quantity, EUR value per unit, running stock, leverage flag); FURS computes the base, normalised costs and tax. So the leverage flag `F9` directly changes the tax (1 % vs 0.25 % normalised costs).
5. **Options expiry / exercise / assignment is the biggest unsettled area.** FURS's public brochure treats an option that became worthless as a disposal at value 0 (a loss). A FURS reply to an individual taxpayer (reproduced on GitHub, unverified) says the opposite: expiry or exercise is *not* a disposal under ZDDOIFI and no D-IFI is filed for it. No public FURS guidance covers exercise/assignment of exchange-traded options or how the premium enters the share cost basis.
6. **`F9` (leverage) is not defined in the law or the form instructions.** The only definition is in the 2019 bill's explanatory memorandum (margin deposit controlling a much larger position), which names CFDs and futures. FURS's own futures examples nevertheless still use 1 %.

---

## Sources

| ID | Source | URL | Type |
|---|---|---|---|
| S1 | ZDDOIFI, unofficial consolidated text no. 2 (in use 1.1.2020 - 20.11.2025), PISRS | https://pisrs.si/api/datoteke/integracije/392487605 (register entry: https://pisrs.si/pregledPredpisa?id=ZAKO5400) | Primary |
| S2 | ZDDOIFI-B, Uradni list RS 85/2025 of 6.11.2025 | https://www.uradni-list.si/glasilo-uradni-list-rs/vsebina/2025-01-3041/zakon-o-spremembah-in-dopolnitvah-zakona-o-davku-od-dobicka-od-odsvojitve-izvedenih-financnih-instrumentov-zddoifi-b (the site refused automated download; text read from the verbatim mirror https://www.racunovodstvo.net/zakonodaja/predpis/14381/zakon-o-spremembah-in-dopolnitvah-zakona-o-davku-od-dobicka-od-odsvojitve-izvedenih-financnih-instrumentov-zddoifi-b and cross-checked against S3) | Primary (via mirror) |
| S3 | FURS "Podrobnejši opis" brochure, edition JULIJ 2026: *Davek od dobička od odsvojitve izvedenih finančnih instrumentov* | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Davek_od_dobicka_od_odsvojitve_izvedenih_financnih_instrumentov/Opis/Obdavcitev_dobicka_od_odsvojitve_izvedenih_financnih_instrumentov.docx | Primary |
| S4 | FURS life-event page "Odsvojil sem izvedene finančne instrumente" (refreshed 18.8.2026) | https://www.fu.gov.si/zivljenjski_dogodki_prebivalci/odsvojil_sem_izvedene_financne_instrumente/ | Primary |
| S5 | FURS topic page (news of 21.7.2026 about ZDDOIFI-B) | https://www.fu.gov.si/davki_in_druge_dajatve/podrocja/davek_od_dobicka_od_odsvojitve_izvedenih_financnih_instrumentov/ | Primary |
| S6 | Official form DOBIFI št. 1 (assessment years from 2020) | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_ifi_20.i.sl.pdf | Primary |
| S7 | Official instructions for the form | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_ifi_20.n.sl.pdf | Primary |
| S8 | eDavki public page for D-IFI | https://edavki.durs.si/edavkiportal/openportal/CommonPages/Opdynp/PageD.aspx?category=izvedeni_financni_instrumenti_ifi_fo | Primary |
| S9 | eDavki schema, display stylesheet, list of form XML structures | https://edavki.durs.si/Documents/Schemas/D_IFI_4.xsd , https://edavki.durs.si/Documents/Transforms/D_IFI_4.3-display-sl.xslt , https://edavki.durs.si/EdavkiPortal/OpenPortal/pages/technicals/FormsXml.aspx | Primary |
| S10 | FURS filled-in example return (Marija Primer, year 2021) | https://www.fu.gov.si/fileadmin/Internet/Zivljenjski_dogodki/Primer_Napoved_za_odmero_davka_od_dobicka_od_odsvojitve_IFI.pdf | Primary |
| S11 | FURS brochure *Obdavčitev bilateralnih terminskih poslov* (Jan 2015) | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Davek_od_dobicka_od_odsvojitve_izvedenih_financnih_instrumentov/Opis/Obdavcitev_bilateralnih_terminskih_poslov.docx | Primary |
| S12 | Government bill for ZDDOIFI-A (2019) with explanatory memorandum | https://www.iusinfo.si/Priloge/PRIPDZ/PRIPDZ101E0809VIIIN4_7_1.PDF | Primary (legislative material) |
| S13 | Annex to *Pravilnik o dostavi podatkov za odmero davka od dobička od odsvojitve IFI* (broker reporting KP_IFI; annex replaced in May 2026, first used for tax year 2026) | https://www.racunovodstvo.net/zakonodaja/priloga/5329/priloga ; amending rulebook: https://www.racunovodstvo.net/zakonodaja/predpis/14616/pravilnik-o-spremembi-pravilnika-o-dostavi-podatkov-za-odmero-davka-od-dobicka-od-odsvojitve-izvedenih-financnih-instrumentov | Primary (via mirror) |
| S14 | FURS public call for 2025 returns (deadline 2.3.2026) | https://www.gov.si/assets/organi-v-sestavi/FURS/Novice-2026/Javni-poziv-rok-je-2.3.2026.pdf | Primary |
| S15 | ZTFI-1 Article 7 (definition of financial instruments) | https://www.racunovodstvo.net/zakonodaja/ztfi/7-clen (mirror); register: http://www.pisrs.si/Pis.web/pregledPredpisa?id=ZAKO7888 | Primary (via mirror) |
| S16 | ZDoh-2 Articles 93 and 96 | https://www.racunovodstvo.net/zakonodaja/zdoh/93-clen , https://www.racunovodstvo.net/zakonodaja/zdoh/96-clen (mirror); register: http://www.pisrs.si/Pis.web/pregledPredpisa?id=ZAKO4697 | Primary (via mirror) |
| S17 | FURS page on late filing, self-disclosure and corrections | https://www.fu.gov.si/zivljenjski_dogodki_prebivalci/pozabil_sem_vloziti_napoved_rad_bi_popravil_ze_oddano_napoved/ | Primary |
| S18 | eDavki developer pages (XML import, document description) | https://edavki.durs.si/edavkiportal/openportal/CommonPages/Opdynp/PageB.aspx?category=razvijalci , https://edavki.durs.si/edavkiportal/openportal/CommonPages/Opdynp/PageD.aspx?category=technicals_manualimport , https://edavki.durs.si/edavkiportal/openportal/pages/webservice/documents/documents.html | Primary |
| S19 | Form rulebook: *Pravilnik o obrazcu za napoved za odmero davka od dobička od odsvojitve IFI*, Uradni list RS 80/2019, annex replaced by 97/2020 | http://pisrs.si/Pis.web/pregledPredpisa?id=PRAV13924 ; mirror https://www.racunovodstvo.net/zakonodaja/pravilnik-o-obrazcu-za-napoved-za-odmero-davka-od-dobicka-od-odsvojitve-izvedenih-financnih-instrumentov | Primary |
| X1 | GitHub jamsix/ib-edavki issue #94 (maintainer quotes a FURS reply on expired/exercised options) | https://github.com/jamsix/ib-edavki/issues/94 | SECONDARY |
| X2 | GitHub jamsix/ib-edavki issues #12, #3, #175, PR #13, PR #213 | https://github.com/jamsix/ib-edavki/issues/12 , https://github.com/jamsix/ib-edavki/issues/3 , https://github.com/jamsix/ib-edavki/issues/175 , https://github.com/jamsix/ib-edavki/pull/13 , https://github.com/jamsix/ib-edavki/pull/213 | SECONDARY |
| X3 | "eDavki Rešitve" articles (G. Dolenc): CFD/D-IFI, and IBKR options | https://edavki.xn--reitve-ckb.si/cfd-davki-v-sloveniji.php , https://edavki.xn--reitve-ckb.si/opcije-davek-ibkr.php | SECONDARY |
| X4 | Davkomat D-IFI guide (updated 22.11.2026) | https://davkomat.si/obrazci/d-ifi | SECONDARY |
| X5 | DURS explanation no. 42153-147/2008 of 25.11.2008 (reproduced) | https://www.racunovodja.com/clanki.asp?clanek=3015 | Primary content, third-party copy |

---

## 1. Scope: which instruments fall under ZDDOIFI / D-IFI

### 1.1 Statutory definition

**Rule.** ZDDOIFI covers (a) derivative financial instruments as defined by the financial-instruments market act (ZTFI-1 Art. 7(2) points 4-11), and (b) debt securities whose return is *not* paid as coupons or as a discount. Excluded: commodity derivatives that must be settled physically. CONFIRMED.

> ZDDOIFI 8. člen: "(1) Izvedeni finančni instrumenti po tem zakonu so izvedeni finančni instrumenti po zakonu, ki ureja trg finančnih instrumentov. Izvedeni finančni instrumenti po tem zakonu so tudi dolžniški vrednostni papirji, katerih donos se ne izplačuje v obliki unovčitve kuponov ali v obliki diskonta. (2) Ne glede na prvi odstavek tega člena se za izvedene finančne instrumente po tem zakonu ne štejejo izvedeni finančni instrumenti kot posli v zvezi z blagom kot osnovnim instrumentom, ki morajo biti poravnani z blagom (fizično)."
>
> EN: Derivatives under this act are derivatives under the financial-instruments market act; also debt securities whose yield is not paid as coupon redemption or discount. Commodity derivatives that must be physically settled are not derivatives for this act.

Source: S1.

> ZTFI-1 7. člen (5): "Izvedeni finančni instrumenti so opredeljeni v 29. točki prvega odstavka 2. člena Uredbe 600/2014/EU in pomenijo finančne instrumente iz 4. do 11. točke drugega odstavka tega člena."
>
> EN: Derivatives are the financial instruments in points 4-11 of paragraph 2 (options, futures, swaps, forwards and other derivative contracts on securities, currencies, rates, indices; cash-settled or exchange-traded commodity derivatives; credit derivatives; contracts for difference; weather/freight/emission/inflation derivatives; other derivative contracts).

Source: S15. Points 1-3 of the same paragraph (transferable securities, money-market instruments, **units of collective investment undertakings**) are *not* derivatives.

Other statutory limits (S1), all CONFIRMED:

- Taxpayer: individual resident of Slovenia (Art. 3). Worldwide gains (Art. 4).
- Not covered: disposals made within a registered business activity (Art. 9(2)); employee share options / rights acquired through employment (Art. 9(3)).
- Instruments acquired before the act entered into force (15 July 2008) are not taxed (Art. 26); FURS adds that losses on them are not recognised either (S3 section 8).

### 1.2 Instrument-by-instrument table

| Instrument | Under ZDDOIFI / D-IFI? | Confidence | Source and quote |
|---|---|---|---|
| Options on shares, indices, ETFs (bought and sold before expiry) | Yes | CONFIRMED | S3 section 11.4 gives worked examples for call and put options on shares. ZTFI-1 7(2) pt 4: "opcije ... v zvezi z vrednostnimi papirji ... finančni indeksi". |
| Options on futures (IBKR `FOP`) | Yes (as options) | DERIVED | Same ZTFI-1 point 4/5/6 wording ("opcije ... ali drugi izvedeni finančni instrumenti"). No FURS example. Commodity caveat below applies. |
| Futures, financial (index, FX, rates), cash-settled commodity futures | Yes | CONFIRMED | S3 section 11.2: examples CME Euro FX, E-mini S&P 500, DJIA, and gold future "ki se poravna v denarju (USD)". |
| Commodity futures that *must* be physically settled | No | CONFIRMED for the category; UNCLEAR how to classify deliverable exchange-traded contracts (CL, GC) that the trader closes before delivery | S3 section 4a: "dobiček, dosežen z odsvojitvijo terminskih pogodb, ki so vezane na blago in se poravnavajo z blagom, ni obdavčen po ZDDOIFI." (EN: gain on commodity futures settled with the commodity is not taxed under ZDDOIFI.) But S3 also says instruments that "morajo biti poravnani z denarnim plačilom ali so lahko poravnani z denarnim plačilom po izbiri ene od strank" are covered. |
| Forwards (OTC), cash-settled or cash-or-delivery | Yes | CONFIRMED | S11 section 1.2: "Navedena transakcija je predmet obdavčevanja po ZDDOIFI." |
| Forwards settled only by delivery of securities | No (delivery is not a ZDDOIFI event; shares acquired at the forward price) | CONFIRMED | S11 section 1.1: "Navedena transakcija ni predmet obdavčevanja po ZDDOIFI." |
| Swaps | Yes | CONFIRMED (statute), no FURS example | ZTFI-1 7(2) pt 4: "menjalni posli". |
| CFDs (share, index, commodity) | Yes | CONFIRMED | S3 section 11.1; ZTFI-1 7(2) pt 9 "finančne pogodbe na razlike". |
| FX CFDs / "rolling spot forex" | Yes, treated as a CFD | CONFIRMED | S3 section 4c: "»Rolling spot forex trgovanje« se šteje za izvedeni finančni instrument, in sicer za pogodbo na razliko". Criterion: "pozicija ostane odprta dokler je uporabnik ne zapre, pri tem pa vlagatelj nikoli ne pridobi nasprotne valute" (EN: the position stays open until closed and the investor never acquires the counter-currency). |
| Spot FX (currency actually exchanged, settlement within a few days) | No. Not taxed at all for a non-business individual | CONFIRMED | S3 section 4b: "se za izvedene finančne instrumente po ZDDOIFI ne štejejo posli promptnega (spot) valutnega trgovanja (tj. posli, ki se takoj izvršijo, poravnava pa se lahko izvrši do nekaj dni kasneje)". S3 Q&A 3: such gain "ni predmet obdavčitve po ZDDOIFI, niti ni predmet obdavčitve po poglavju III. 6. 3 (Dobiček iz kapitala)" ZDoh-2. |
| Certificates of any structure (discount, index, bonus, guaranteed, outperformance, turbo / knock-out) | Yes | CONFIRMED | S3 section 4: "Za izvedene finančne instrumente po ZDDOIFI se tako štejejo tudi certifikati, in sicer ne glede na to, kako so strukturirani (tj. ne glede na obliko oziroma vrsto)." Worked examples incl. turbo certificates with knock-out in S3 section 11.3. |
| Other structured products built as debt securities without coupon/discount yield | Yes | CONFIRMED | S3 section 4: "se med izvedene finančne instrumente po ZDDOIFI vštevajo tudi tisti relativno novi in inovativni finančni instrumenti, ki so strukturirani kot dolžniški vrednostni papirji." Any coupon they pay is taxed separately as interest under ZDoh-2. |
| Classic debt securities (bonds, T-bills: return as coupon or discount) | No. Interest is taxed under ZDoh-2; capital gain is exempt | CONFIRMED | S3 section 4: "so torej izvzeti klasični dolžniški vrednostni papirji, pri katerih »glavni« donos imetniki dosegajo v obliki obresti (obveznice, zakladne menice). Obresti ... so obdavčene po ZDoh-2, od morebitnega dobička ... pa se po ZDoh-2 dohodnina ne plača." ZDoh-2 Art. 96(2): no tax on gain from "odsvojitvi dolžniških vrednostnih papirjev" (S16). |
| ETC (exchange-traded commodities) | Yes | CONFIRMED | S3 section 4e: "se ETC uvrščajo med izvedene finančne instrumente iz prvega odstavka 8. člena ZDDOIFI ... dobiček, dosežen z odsvojitvijo ETC, obdavči skladno z določbami ZDDOIFI." |
| ETN (exchange-traded notes) | Yes | CONFIRMED | S3 section 4f: "se produkti ETN uvrščajo med izvedene finančne instrumente iz prvega odstavka 8. člena ZDDOIFI". |
| Spread betting | Yes | CONFIRMED | S3 section 4g. |
| Crypto futures bought and settled in crypto, with no cash-settlement possibility | No | CONFIRMED | S3 section 4d. |
| ETFs, including leveraged and inverse ETFs (fund units) | No -> Doh-KDVP as "investicijski kuponi" | DERIVED; no FURS statement on leveraged/inverse ETFs found | ZTFI-1 7(2) pt 3 "enote kolektivnih naložbenih podjemov" is outside points 4-11; ZDoh-2 Art. 93 lists "investicijski kuponi" as capital. Caution: many "leveraged ETPs" are legally ETNs/ETCs (debt securities) and then fall under D-IFI per the two rows above. The legal form decides, not the leverage. |
| Short sales of shares | No -> Doh-KDVP, short inventory list | DERIVED | Shares are transferable securities (ZTFI-1 7(2) pt 1), not derivatives. The official Doh-KDVP schema has a dedicated list type `PLVPSHORT` ("Popisni list vrednostnega papirja oziroma investicijskega kupona SHORT"). No explicit FURS text found. (The project README line that sends short share trading to D-IFI does not match the current code, which emits `PLVPSHORT`.) |
| Warrants: bank-issued / structured (covered warrants, turbos) | Yes, as certificates / debt securities without coupon | DERIVED from the certificate rule | S3 section 4 (certificates "ne glede na obliko oziroma vrsto"). |
| Warrants: company-issued equity warrants (IBKR `WAR`, e.g. SPAC warrants) | UNCLEAR | UNCLEAR | Under ZTFI-1 7(3) a security giving "enostransko oblikovalno upravičenje imetnika pridobiti ali prodati prenosljivi vrednostni papir" is a *transferable security*, not a derivative of points 4-11, and it is not a debt security. No FURS statement found. jamsix/ib-edavki sends `WAR` to D-IFI as type 04. |
| Spot precious metals (IBKR `CMDTY`) | UNCLEAR | UNCLEAR | Not addressed by FURS. X3 claims buying/selling the physical commodity is not taxed for individuals. |

### 1.3 Other income from derivatives is not D-IFI

**Rule.** Financing income (interest) and cash adjustments (dividend adjustments) *received* on a derivative, and any other income from it, are taxed as interest under ZDoh-2 Art. 81 at 25 % (Doh-Obr return), not on D-IFI. CONFIRMED.

> S3 section 6.1: "Dohodki iz financiranja (obresti) in denarne prilagoditve (dividende) ter morebitni drugi dohodek, ki ga prejme davčni zavezanec iz izvedenega finančnega instrumenta, se obdavčijo kot obresti po 81. členu ZDoh-2, po stopnji 25 %."
>
> EN: Financing income (interest), cash adjustments (dividends) and any other income received from a derivative are taxed as interest under ZDoh-2 Art. 81 at 25 %.

### 1.4 Type codes on the D-IFI form

**Rule.** CONFIRMED (S6, S10). The form footnote defines "Vrsta IFI":

| Code | Label on "Popisni list IFI" (`PLIFI`) | Label on "Popisni list IFI za posle na kratko" (`PLIFIShort`) |
|---|---|---|
| 01 | terminska pogodba | terminska pogodba |
| 02 | finančne pogodbe na razliko | finančne pogodbe na razliko |
| 03 | opcija in certifikat | opcija |
| 04 | drugo | drugo |

Warnings:

- The **broker-reporting annex (KP_IFI)** uses a *different* numbering: "01 – opcije in certifikati, 02 – terminske pogodbe, 03 – finančne pogodbe na razliko, 04 – drugo" (S13). Do not mix the two.
- `TypeName` is free `xs:string` in the schema, but eDavki validates it. A file with "financne pogodbe na razliko" (no diacritics) produced the critical error "Podatek 'Vrsta IFI' je napačen." until corrected to "finančne pogodbe na razliko" (X2 issue #12, PR #13). SECONDARY. Emit the labels exactly as in the table, UTF-8.
- For `PLIFIShort` type 03 the paper form says "opcija"; jamsix/ib-edavki emits "opcija in certifikat" for both lists and users report successful imports. Which string eDavki requires on the short list is UNCLEAR.

### 1.5 Proposed IBKR asset-class mapping

This table is my derivation from the rules above, not something FURS publishes. DERIVED unless noted.

| IBKR `assetCategory` | D-IFI? | Type | Notes |
|---|---|---|---|
| `FUT` | Yes | 01 | Exclude only if the contract "must be physically settled" in a commodity (UNCLEAR for deliverable contracts closed early). |
| `CFD` (incl. index, share, metal and forex CFDs; legacy `FXCFD`) | Yes | 02 | CONFIRMED category. |
| `OPT` | Yes | 03 | See section 4 for expiry/exercise. |
| `FOP` | Yes | 03 | DERIVED. |
| `IOPT` / structured products / bank warrants / turbos | Yes | 03 (certificates) | DERIVED. |
| `WAR` (equity warrants) | UNCLEAR | 04 if included | See 1.2. |
| `STK` that is an ETN or ETC | Yes | 03 or 04 - UNCLEAR which | FURS says ETN/ETC are IFI but does not say which type code. IBKR reports them under `STK`; detecting them needs a sub-category or a lookup list. |
| `STK` shares, ETFs (also leveraged/inverse funds), `FUND` | No | - | Doh-KDVP (long: PLVP, short: PLVPSHORT). |
| `BOND`, `BILL` | No | - | Classic coupon/discount debt: gain exempt, interest on Doh-Obr. Structured notes without coupon/discount would be IFI. |
| `CASH` (spot FX conversions, also leveraged) | No | - | Spot FX is not IFI when currency is actually exchanged (S3 4b). In an IBKR account the currency is actually delivered into the cash balance, which points to spot rather than "rolling spot" - DERIVED; FURS does not mention IBKR. |
| `CMDTY` (spot metals) | UNCLEAR | - | |
| `CRYPTO` | Out of scope for ZDDOIFI | - | Not researched here. |

---

## 2. Popisni list types and field meanings

### 2.1 List types

**Rule.** CONFIRMED (S6, S7, S9, S10). The schema enumeration `typeInventory` has exactly two values:

- `PLIFI` - "Popisni list IFI": long positions. Rows are acquisitions first, then disposals.
- `PLIFIShort` - "Popisni list IFI za posle na kratko": short positions. Rows are disposals (position opening) first, then acquisitions (position closing).

One list per instrument ("Popisni list za posamezen IFI"). There are no other list types in `D_IFI_4.xsd`.

> S7 section 7: "V popisni list se vpišeta ločeno za vsako vrsto IFI najprej vsaka odsvojitev in nato vsaka pridobitev. ... V stolpec 1 se vpiše datum odsvojitve IFI (tj. datum odprtja pozicije) ... V stolpec 4 se vpiše datum pridobitve IFI ... (tj. datum zaprtja pozicije)".
>
> EN: On the short list enter each disposal first and then each acquisition. Column 1 is the disposal date (i.e. the date the position was opened); column 4 is the acquisition date (i.e. the date the position was closed).

When to use the short list for options: a written option (sell-to-open, later buy-to-close) is a short position and belongs on `PLIFIShort`; the form explicitly has type "03 opcija" on the short list. DERIVED (the form provides for it; FURS gives no worked short-option example).

A position that flips from long to short in one trade must be split into a closing part (on the long list) and an opening part (on the short list). SECONDARY (X2: jamsix/ib-edavki issue #15; PR #213 reports eDavki rejects lists whose running stock crosses zero - reported for Doh-KDVP).

### 2.2 Columns of "Popisni list IFI" (`TSubItem`)

CONFIRMED (S6, S7, S9 stylesheet, S10).

| Form col. | XML | Meaning | Rule |
|---|---|---|---|
| 1 | `Purchase/F1` | Datum pridobitve | Chronological; starts with the first acquisition made on or after 15.7.2008. |
| 2 | `Purchase/F2` | Način pridobitve | A nakup, B dedovanje, C darilo, D drugo. |
| 3 | `Purchase/F3` | Količina | Quantity acquired in the transaction. |
| 4 | `Purchase/F4` | Nabavna vrednost ob pridobitvi (na enoto) | EUR per unit, converted at the Banka Slovenije rate of the acquisition date. |
| 5 | `Sale/F5` | Datum odsvojitve | |
| 6 | `Sale/F6` | Količina odsvojenega IFI | |
| 7 | `Sale/F7` | Vrednost ob odsvojitvi (na enoto) | EUR per unit at the rate of the disposal date. |
| 8 | `F8` | Zaloga IFI | Running stock after the row, FIFO. On this list it runs 50, 25, 0 ... (never negative in the FURS example). |
| 9 | `Purchase/F9` | Trgovanje z vzvodom DA/NE | Filled on acquisition rows only. |

> S7 section 6: "Posamezna pridobitev IFI se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 1, 2, 3, 4, 8 in 9. Posamezna odsvojitev IFI se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 5, 6, 7 in 8."
>
> EN: Each acquisition goes in its own row with columns 1, 2, 3, 4, 8 and 9; each disposal in its own row with columns 5, 6, 7 and 8.

### 2.3 Columns of "Popisni list IFI za posle na kratko" (`TShortSubItem`)

CONFIRMED (S6, S7, S9, S10). Note that the field numbers are re-used with different meanings.

| Form col. | XML | Meaning | Rule |
|---|---|---|---|
| 1 | `Sale/F1` | Datum odsvojitve | Date the short position was opened. |
| 2 | `Sale/F2` | Količina odsvojenega IFI | |
| 3 | `Sale/F3` | Vrednost ob odsvojitvi (na enoto) | EUR per unit at the rate of that date. |
| 4 | `Purchase/F4` | Datum pridobitve | Date the position was closed. |
| 5 | `Purchase/F5` | Način pridobitve | A/B/C/D as above. |
| 6 | `Purchase/F6` | Količina | |
| 7 | `Purchase/F7` | Nabavna vrednost ob pridobitvi (na enoto) | |
| 8 | `F8` | Zaloga IFI | **Negative** while the short is open: FURS example runs -10, -15, -10, 0 (S10). |
| 9 | `Sale/F9` | Trgovanje z vzvodom DA/NE | Filled on disposal (opening) rows only. |

> S7 section 7: "Posamezna odsvojitev IFI se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 1, 2, 3, 8 in 9. Posamezna pridobitev IFI se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 4, 5, 6, 7 in 8."

There is **no F10** in this schema.

### 2.4 Acquisition-method codes

**Rule.** A = nakup (purchase), B = dedovanje (inheritance), C = darilo (gift), D = drugo (other). CONFIRMED by three primary sources: the paper form footnote (S6), the FURS filled example where a purchase is "A" (S10), and the official stylesheet legend "A - nakup, B - dedovanje, C - darila, D - drugo" (S9).

The XSD type `typeGainType` allows A-H and annotates them "A vložek kapitala, B nakup, C povečanje kapitala družbe z lastnimi sredstvi zavezanca, D povečanje kapitala družbe iz sredstev družbe, E zamenjava kapitala ob statusnih spremembah družbe, F dedovanje, G darilo, H drugo". Those annotations belong to Doh-KDVP and must be ignored for D-IFI. E-H pass schema validation but have no meaning on this form.

### 2.5 Leverage flag F9

**Rule (what is certain).** CONFIRMED:

- The flag is set on the *opening* row: on acquisitions in `PLIFI`, on disposals in `PLIFIShort`.

> S4: "V popisnem listu IFI v napovedi se pri pridobitvi označi ali gre za trgovanje z vzvodom ali ne (DA/NE). Kadar se izpolnjuje popisni list IFI za posle na kratko, se trgovanje z vzvodom (DA/NE) označi pri odsvojitvi."
>
> S13: "trgovanje z vzvodom se nanaša na trenutek odprtja pozicije" (EN: leveraged trading refers to the moment the position is opened).

- Its only effect is the normalised-cost percentage: 0.25 % + 0.25 % instead of 1 % + 1 % (section 3). It does not change the values entered: with leverage you still enter the full contract value, not the margin.

> S4: "Če trgujete z vzvodom, se kot vrednost ob pridobitvi upošteva celotni znesek plačane vrednosti na enoto, pomnožen s količino pridobljenega izvedenega finančnega instrumenta, pri čemer ni pomembno, koliko lastnega denarja je zavezanec vložil".

**When is it true?** Neither ZDDOIFI nor the form instructions define "trgovanje z vzvodom". The only definition is in the explanatory memorandum of the 2019 bill:

> S12, explanation to Art. 2: "Trgovanje z vzvodom (angl. leverage) je trgovanje, pri katerem vlagatelj pri investicijskem podjetju položi določeno višino denarnih sredstev, s katerimi lahko opravi nakup finančnih instrumentov, ki je po vrednosti mnogo večji od samega pologa."
>
> EN: Leveraged trading is trading where the investor deposits a certain amount of cash with the investment firm, with which he can buy financial instruments worth much more than the deposit.
>
> S12, section 1: the 1 % rule "ni ustrezno, zlasti pri poslih z izvedenimi finančnimi instrumenti, pri katerih se uporablja finančni vzvod/kritje ... (tj. glede na pogodbeno vrednost) ... Navedeno je razvidno iz primerov ... na primeru finančnih pogodb na razlike in terminskih pogodb."
>
> EN: the 1 % rule is inappropriate for derivatives using leverage/margin (costs are computed on contract value) ... as shown by the examples of CFDs and futures.

Evidence per instrument:

| Instrument | Evidence | Assessment |
|---|---|---|
| CFDs | S4 worked example "z vzvodom" uses 0.25 %; S10 example marks CFD rows DA. | F9 = true. CONFIRMED |
| Turbo / knock-out (leveraged) certificates | S3 section 11.3 Primer 6 "Certifikati s finančnim vzvodom" uses 0.25 % from 1.1.2020, although the certificate price is fully paid. | F9 = true. CONFIRMED (by FURS example) |
| Futures | S12 names "terminske pogodbe" as leveraged/margin instruments. But S3 section 11.2 post-2020 examples (E-mini, DJIA, gold) still compute with 1 %. | UNCLEAR - legislative intent says true, FURS examples compute as false |
| Long options (premium fully paid) | S3 section 11.4 and S4 example "brez vzvoda" use 1 %. | F9 = false. CONFIRMED (by FURS example) |
| Written (short) options on margin | Nothing found. | UNCLEAR |
| ETN / ETC / plain certificates bought for cash | S3 certificate examples use 1 %. | F9 = false. CONFIRMED for certificates, DERIVED for ETN/ETC |

Note for the spec: setting F9 = true gives *smaller* deductible normalised costs, so a higher tax base. For futures, where contract values are large relative to gains, the choice is material.

### 2.6 Decimals and sign rules

- Amounts: "Zneski se vpisujejo v EUR na štiri decimalna mesta" (S6, S7) - EUR, four decimals. CONFIRMED.
- The schema allows up to 8 decimals for quantity (`typeDecimalPos12_8`) and for unit values (`typeDecimalPos14_8`), and the official stylesheet has an explicit "Amount4or8" template that prints 8 decimals when more than 4 are present. CONFIRMED (S9). The broker-reporting annex specifies quantity "na osem decimalnih mest" and unit value "na štiri decimalna mesta" (S13).
- Quantities and unit values are unsigned (the patterns admit no sign). Only `F8` may be negative (`typeDecimalNeg12_8`), and in practice only on the short list. CONFIRMED (S9, S10).
- Decimal separator is a dot; no thousands separators, no exponent, at least one digit before the dot (schema patterns). CONFIRMED.
- A unit value of 0 is schema-valid ("0" or "0.0000"). X3 reports that files with price 0 for expired options are imported and computed by eDavki. SECONDARY.

### 2.7 HasForeignTax / ForeignTax / CountryId / CountryName

**Rule.** Per list: mark "Davek, plačan v tujini DA/NE". If DA, the instrument appears in table 4 of the return with the foreign tax in EUR (with cents) and the country. Evidence of the foreign tax must be attached. CONFIRMED.

> S7 section 5-6: "Davčni zavezanec rezident v tabelo 3 pod točko 4. vpiše oznako IFI (ISIN ali trgovalno kodo ali naziv IFI), od katerega je bil ustvarjen dobiček v tujini, višino tujega davka, plačanega v tujini, in državo, v kateri je bil davek obračunan in plačan." / "Zavezanec v popisnih listih, ki jih izpolnjuje za IFI, odsvojene v tujini, označi polje »DA«, če je bil v tujini plačan davek na dobiček od odsvojitve IFI."

The stylesheet builds table 4 from every `TItem` with `HasForeignTax='true'`, showing `Code` (else `Name`, else `ISIN`), `ForeignTax` and `CountryName` (S9). Credit rules: ZDDOIFI Art. 17-22 (credit limited to the lower of foreign tax actually paid and Slovenian tax on that gain; no credit where a treaty gives the residence state the exclusive taxing right; no carry-over).

For an IBKR account, foreign tax on derivative *gains* is normally absent, so `HasForeignTax` = false is the usual value. DERIVED.

### 2.8 Identification of the instrument

"Zavezanec na popisnem listu navede vrsto IFI, ISIN kodo, trgovalno kodo IFI ali naziv IFI." (S7) - ISIN, trading code or name; any one suffices. CONFIRMED. `ISIN` must be exactly 12 characters if present (schema).

SECONDARY (X2 issue #3 and code comments in jamsix/ib-edavki): eDavki rejects long `Code` values (jamsix/ib-edavki truncates to 10 characters) and appears to expect `Code` to be unique across lists, so jamsix/ib-edavki omits `Code` for options and relies on `Name` (e.g. "XLF 30AUG19 25.0 P").

---

## 3. Tax computation

### 3.1 Tax base and normalised costs

**Rule (from 1.1.2020, unchanged for 2026).** CONFIRMED (S1 Art. 11; S3 6.1; S4).

- Base = value at disposal - value at acquisition.
- If the difference is positive, it is reduced by normalised costs = 1 % of the value paid at acquisition + 1 % of the value paid out at disposal; for leveraged trading 0.25 % + 0.25 %. The deduction is capped at the positive difference, so normalised costs can reduce a gain to zero but can never create or enlarge a loss.
- If the difference is negative, the loss is the plain difference with no normalised costs.
- Actual costs (commissions, financing) are never deductible.

> ZDDOIFI 11. člen (1): "Davčna osnova od dobička od odsvojitve izvedenega finančnega instrumenta je razlika med vrednostjo izvedenega finančnega instrumenta ob odsvojitvi in vrednostjo izvedenega finančnega instrumenta ob pridobitvi. Kadar je razlika ... pozitivna, je davčna osnova razlika, zmanjšana za normirane stroške ... Normirani stroški ... se priznajo največ v višini, ki ne sme preseči nižjega od: 1. seštevka 1% od plačane vrednosti izvedenega finančnega instrumenta ob pridobitvi in 1% od izplačane vrednosti izvedenega finančnega instrumenta ob odsvojitvi oziroma v primeru trgovanja z vzvodom kot seštevek 0,25% od plačane vrednosti ... ob pridobitvi in 0,25% od izplačane vrednosti ... ob odsvojitvi, ali 2. pozitivne razlike med vrednostjo ... ob odsvojitvi in vrednostjo ... ob pridobitvi."
>
> EN: The base is disposal value minus acquisition value. When positive, it is reduced by normalised costs, recognised up to the lower of (1) 1 % of acquisition value plus 1 % of disposal value, or 0.25 % + 0.25 % for leveraged trading, and (2) the positive difference itself.

> S3 section 6.1: "splošno izhodišče pri ugotavljanju davčne osnove po ZDDOIFI, da se dejanski stroški, povezani s pridobitvijo oziroma odsvojitvijo izvedenih finančnih instrumentov, ne priznavajo. ... stroški financiranja in provizije, ki jih je plačal zavezanec (provizije, ki niso vračunane v ceno instrumenta), ne zmanjšujejo davčne osnove".
>
> EN: Actual costs are not recognised; financing costs and commissions paid by the taxpayer (commissions not built into the instrument price) do not reduce the base.

Consequence for the XML: enter the trade price without commissions. Do not add commissions to F4 or subtract them from F7.

Worked FURS examples (S4): option without leverage (5,100 - 2,200) - (51 + 22) = 2,827 EUR; CFDs with leverage 60,000 - 40,000 - (150 + 100) = 19,750 EUR. Zero-capping examples in S3 (e.g. E-mini: 306.72 - 1,080.90 -> "Davčna osnova = 0 EUR").

History: for disposals up to 31.12.2019 the 1 % was added to acquisition value and subtracted from disposal value unconditionally, which could turn a gain into a loss (S3 6.1). Changed by ZDDOIFI-A (Uradni list RS 66/19), applied from tax year 2020.

How FURS applies the cap in the eDavki computation (per FIFO lot pair, per disposal row, or per list) is not documented. UNCLEAR.

### 3.2 Tax rate: current rule and history

CONFIRMED (S2, S3 6.3, S4, S5).

| Tax year | Held < 12 months | 12 months - 5 years | 5 - 10 years | 10 - 15 years | 15 - 20 years | 20+ years |
|---|---|---|---|---|---|---|
| up to 2019 | 40 % | 25 % | 15 % | 10 % | 5 % | exempt |
| 2020 - 2025 | 40 % | 27.5 % | 20 % | 15 % | 10 % | exempt |
| **2026 onward** | **25 %** | **25 %** | **25 %** | **25 %** | **25 %** | **25 % (no exemption)** |

> ZDDOIFI-B: "2. člen: 10. člen se črta. 3. člen: V 14. členu se v prvem odstavku stopnja »27,5 %« nadomesti s stopnjo »25 %«. Drugi in tretji odstavek se črtata. ... 5. člen (1) Ta zakon začne veljati petnajsti dan po objavi v Uradnem listu Republike Slovenije, 2. člen tega zakona, spremenjeni 14. člen in novi 25.a, 25.b in 25.c člen zakona pa se uporabljajo za davčna leta, ki se začnejo 1. januarja 2026."
>
> EN: Article 10 (20-year exemption) is deleted. In Article 14(1) the rate 27.5 % is replaced by 25 %; paragraphs 2 and 3 (reduced long-term rates and the 40 % short-term rate) are deleted. These apply to tax years starting 1 January 2026.

> S3 section 6.3: "Skladno z novelo ZDDOIFI-B se davek izračuna in plača od davčne osnove, in sicer: - za davčno leto, ki se je začelo 1. 1. 2026 in kasnejša davčna leta: po stopnji 25%".
>
> S3 examples: "Davčna stopnja, ki se uporabi za davčno leto, ki se je začelo 1. 1. 2026 in kasnejša davčna leta: 25% ne glede na dobo imetništva IFI."

The rate depends on the *tax year of the disposal*, not on when the instrument was acquired. Holding period is therefore irrelevant for 2026 onward, but acquisition dates are still required on the form and FIFO still determines the cost.

### 3.3 Losses

**Rule.** CONFIRMED (S1 Art. 11(4); S3 section 8; S4).

- Losses reduce positive bases from other derivative disposals in the same calendar year, down to zero at most.
- No carry-forward or carry-back (the statute allows the offset only "v letu, za katero se odmerja davek").
- No offset in either direction against ZDoh-2 capital gains (shares, funds, real estate).
- Losses on instruments acquired before 15.7.2008 do not count.

> S3 section 8: "Izgube, ki jih zavezanec doseže v koledarskem letu z odsvojitvijo obdavčljivih izvedenih finančnih instrumentov, se torej ne morejo poračunati z dobički, ki jih zavezanec doseže z odsvojitvijo kapitala po ZDoh-2. In nasprotno".

For years before 2026 the netted base was split proportionally across holding-period brackets (S3 section 8, last paragraph); irrelevant from 2026.

SECONDARY (X4): the ZDoh-2 wash-sale rule ("navidezna odsvojitev") does not apply to derivatives. ZDDOIFI indeed contains no such rule (S1), so this is consistent with the statute.

### 3.4 FIFO

**Rule.** CONFIRMED (S1 Art. 12; S7).

> ZDDOIFI 12. člen: "Zavezanec je dolžan voditi evidenco zalog istovrstnih izvedenih finančnih instrumentov. Zaloge se vodijo po metodi zaporednih cen (FIFO)."
>
> EN: The taxpayer must keep stock records of derivatives of the same kind. Stock is kept by FIFO.

"Istovrstni" (same kind) is not defined further. Treating each option series (underlying, expiry, strike, right) and each futures delivery month as a separate instrument is the practice of the community tools (X4). DERIVED/SECONDARY. FIFO is per taxpayer, not per broker account (X4, SECONDARY; follows from the statute speaking of the taxpayer's stock).

---

## 4. Options life-cycle

### 4.1 Buy to open, sell to close

**Rule.** Long list `PLIFI`, type 03. Acquisition value = premium paid; disposal value = premium received; each converted at the rate of its own date. CONFIRMED.

> S3 section 11.4 Primer 1A: "Zavezanec za 7.800 USD kupi na dan A opcijo s pravico do nakupa 100 AAA delnic ... vrednost opcije naraste na 15.000 USD ... Zavezanec se je odločil, da proda opcijo. ... Preračun vrednosti opcije ob pridobitvi iz USD v EUR: 7.800 USD/1,3000 = 6.000 EUR. Preračun vrednosti opcije ob odsvojitvi iz USD v EUR: 15.000 USD/1,3184 = 11.377,43 EUR".

### 4.2 Sell to open (written option), buy to close

**Rule.** Short list `PLIFIShort`, type 03: the opening sale is the "odsvojitev", the closing purchase the "pridobitev"; stock is negative in between. DERIVED from the form design (S6, S7); FURS gives short examples only for CFDs (S10) and futures (S3 11.2 Primer 2 and 4), none for options.

### 4.3 Contract multiplier

FURS examples state the option value as the total premium for the contract (7,800 USD for an option on 100 shares), and futures values as contract size x price (section 5). The form needs quantity x value per unit. FURS does not prescribe whether to report (contracts, price x multiplier) or (contracts x multiplier, price); both give the same total. UNCLEAR as a prescription, arithmetically neutral. jamsix/ib-edavki reports quantity = number of contracts and unit value = trade price x multiplier (in EUR). X3 confirms that some adjustment for the multiplier is unavoidable because eDavki computes (disposal value - acquisition value) x quantity. SECONDARY.

### 4.4 Expiry worthless

Two conflicting positions. UNCLEAR.

**Position A - FURS public brochure: worthless option = disposal at value 0, loss recognised.** Primary.

> S3 section 11.4 Primer 1C: "Tečaj AAA delnic pade pod 300 USD, vrednost opcije pade na 0 USD. Opcija ni vredna nič. ... Preračun vrednosti opcije ob odsvojitvi iz USD v EUR: 0 USD/1,3184 = 0 EUR. ... Davčna osnova (od 1.1.2020) = ... (0 – 6.000 EUR) = - 6.000 EUR. Davčna osnova = izguba v znesku 6.000 EUR".
>
> EN: The share price falls below 300 USD, the option's value falls to 0 USD. The option is worth nothing. Disposal value 0 EUR; tax base = loss of 6,000 EUR.

Same in Primer 2B (put, "Opcija ni vredna nič" -> loss 438.46 EUR) and for a knocked-out turbo certificate (S3 11.3 Primer 6C: "certifikat propade ... Davčna osnova = izguba v znesku 1.150 EUR"). This matches the statutory definition of disposal as "vsaka transakcija ali dogodek, zaradi katerega davčni zavezanec doseže izgubo ali dobiček" (Art. 9(1)). The examples do not say on which date the zero-value disposal is entered; the expiry date is the natural reading. DERIVED for the date.

**Position B - FURS reply to an individual taxpayer: expiry is not a disposal; no D-IFI.** SECONDARY (text quoted by the ib-edavki maintainer in X1; not published by FURS, undated, not binding, cannot be verified).

> X1: "V opisanem primeru pride do avtomatično izvršljive opcije (opcija je potekla, brez vrednosti, brez nakupa delnic) in ne do njene odsvojitve po ZDDOIFI. ... v primeru izvršitve opcije ne gre za odsvojitev v smislu določb ZDDOIFI ... V navedenem primeru ne oddate napovedi za izvedene finančne instrumente."
>
> EN: In the case described the option is automatically exercised (expired, worthless, no shares bought), which is not its disposal under ZDDOIFI. ... exercise of an option is not a disposal within the meaning of ZDDOIFI ... In this case you do not file a derivatives return.

Practice of the tools: jamsix/ib-edavki and the X3 author both report expired options as closed at price 0 on the expiry date (Position A). SECONDARY.

### 4.5 Exercise of a long call/put and assignment of a short call/put (physical delivery)

**No public FURS guidance found.** UNCLEAR. What exists:

1. The reply in X1 (SECONDARY): exercise is not a ZDDOIFI disposal; the shares are acquired at the exercise price and later reported on Doh-KDVP.

> X1: "Izvršitev opcije v konkretnem primeru ne zapade obdavčitvi po ... ZDDOIFI. Na podlagi izvršitve opcije po opcijski ceni ste pridobili delnice, ki se štejejo za kapital po III.6.3. poglavju Zakona o dohodnini – ZDoh-2. Prodajo delnic ste dolžni napovedati v napovedi za odmero dohodnine od dobička od odsvojitve vrednostnih papirjev".
>
> EN: Exercise is not taxable under ZDDOIFI. By exercising the option at the option price you acquired shares, which are capital under ZDoh-2; their sale must be reported in the capital-gains return.

   Under that reading the premium of an exercised long option is recognised nowhere (not a loss on D-IFI, and the reply does not add it to the share cost). The reply says nothing about written options or about the premium.

2. The FURS brochure on bilateral forwards (S11, primary, by analogy only - it is about forwards, which have no premium):
   - Contract that can be settled *only by delivery*: delivery is not a ZDDOIFI event; shares are deemed acquired on the execution date at the forward price ("po nabavni ceni, ki je enaka terminski ceni"); for a seller, the shares are disposed of under ZDoh-2 at the forward price.
   - Contract that can be settled by delivery *or* cash: ZDDOIFI applies even when shares are delivered (base = market value at execution - forward price, with normalised costs), and the shares are then deemed acquired at the *market price* on the execution date ("po nabavni ceni, ki je enaka vrednosti tečaja delnice v času izvršitve pogodbe").

   US-listed equity options settle only by delivery, which corresponds to the first bullet and is consistent with the X1 reply.

3. Tool practice (SECONDARY, X1/PR #95): ib-edavki closes an exercised or assigned option on D-IFI at price 0 (premium becomes a D-IFI loss for a long option, a D-IFI gain for a written one) and books the shares on Doh-KDVP at the strike. This contradicts the X1 reply, which the maintainer himself quoted and called nonsensical.

Nothing in Slovenian sources supports folding the premium into the share cost basis on Doh-KDVP (the common approach in other countries). UNCLEAR.

### 4.6 Cash-settled index options

**Rule.** Cash settlement at expiry is an event producing gain or loss, so it is a disposal with disposal value = the amount paid out (Art. 9(1), Art. 11(3) "Vrednost izvedenega finančnega instrumenta ob odsvojitvi je enaka izplačani vrednosti ob odsvojitvi"). DERIVED from the statute; no FURS worked example for index options.

The X1 reply's second example (a cash-settled VIX call, 274 USD received) answered that exercise is not taxable and that "you acquired shares" - which cannot be right for a cash-settled index option. This weakens the reliability of that reply.

Practical trap (SECONDARY, X3): IBKR reports expiry/cash-settlement rows with trade price 0 even when the option expired in the money and cash was paid. Copying 0 into F7 (long) or F7 of the short list (closing purchase) gives a wrong result; the actual settlement amount per unit must be used. X3 cites a case where a 15,000 EUR real loss became a 500,000 EUR computed gain.

### 4.7 Options on futures

Covered as options (section 1.2). No FURS example. Exercise into a futures position raises the same unanswered questions as 4.5. UNCLEAR.

---

## 5. Futures and CFDs

### 5.1 Futures: how a position is reported

**Rule.** The value entered is the *contract value* (contract size or point value x price), at opening and at closing, each converted to EUR at the rate of its own date. Margin is irrelevant. CONFIRMED.

> S3 section 11.2: "se v primeru terminskih pogodb ... davčna osnova ugotovi kot razlika med vrednostjo TP ob zaprtju pogodbe in vrednostjo TP ob nakupu. ... Pri ugotavljanju davčne osnove se upošteva vrednost TP (tj. pogodbena vrednost)."
>
> Primer 3: "Velikost pogodbe ob nakupu (50 USD x 1400) 70.000 USD = 53.891,75 EUR* ... Velikost pogodbe ob zaprtju (50 USD x 1420) 71.000 USD = 54.198,47 EUR** ... * tečaj na dan nakupa ... ** tečaj na dan zaprtja pozicije".
>
> EN: For futures the base is the difference between the contract value at closing and at purchase; contract value is used (e.g. 50 USD x index level), converted at the rate on the purchase date and on the closing date respectively.

Consequences:

- Because each leg is converted at its own day's rate on the full contract value, the EUR result includes a currency effect on the whole notional and can differ markedly from the broker's realised P/L. This is what FURS's examples do (Primer 2: a 1,250 USD loss becomes an 865.38 EUR loss). CONFIRMED by example.
- Short futures: opening sale and closing purchase on `PLIFIShort` (S3 11.2 Primer 2 and 4 compute "vrednost TP ob prodaji minus vrednost TP ob zaprtju").
- Daily variation margin / mark-to-market cash flows are not mentioned anywhere and are not reported; only opening and closing matter. DERIVED.
- Normalised costs on contract value often exceed the gain, reducing the base to 0 (S3 examples). Whether 1 % or 0.25 % applies depends on F9 (section 2.5).

### 5.2 Futures: cash settlement at expiry, physical delivery, rolling

- Cash settlement at expiry: disposal at the final settlement value. DERIVED from Art. 9(1)/11(3) and from S11 section 1.2 (cash-settled forward: base = market value at execution - forward price). No FURS example for exchange-traded futures.
- Physical delivery: by analogy with S11 it depends on whether the contract could also be cash-settled. For commodities, a contract that must be physically settled is outside ZDDOIFI altogether (section 1.2). UNCLEAR for exchange-traded futures.
- Rolling: no special rule. Closing the expiring contract is a disposal; the new contract month is a new acquisition of a different instrument. DERIVED.

### 5.3 CFDs

**Rule.** Base = contract value at closing - contract value at opening (reverse for shorts); leverage irrelevant except for the normalised-cost percentage. CONFIRMED.

> S3 section 11.1: "se v primeru finančnih pogodb na razlike ... davčna osnova ugotovi kot razlika med pogodbeno vrednostjo ob odprtju in ob zaprtju pozicije. Za ugotavljanje davčne osnove ni pomembno, ali se FPNR trguje s finančnim vzvodom. Stroški financiranja in provizije, ki jih je plačal zavezanec, ne zmanjšujejo davčne osnove".

- **Financing (overnight interest) paid** by the trader: not deductible, not reported. CONFIRMED (quote above).
- **Financing received** (e.g. on short CFDs) and **dividend adjustments received**: taxed as interest under ZDoh-2 Art. 81 at 25 %, reported on the interest return (Doh-Obr) when the payer is not a Slovenian withholding agent; deemed received when credited. CONFIRMED.

> S3 section 11.1: "Dohodki iz financiranja (obresti) in denarne prilagoditve (dividende), ki jih prejme davčni zavezanec, se obdavčijo kot dohodek po poglavju III.6.1 ZDoh-2 (Obresti). Šteje se, da je tak dohodek prejet, ko je obračunan. Če se ... obresti obračunavajo dnevno, sprememba na računu pa se vidi npr. enkrat mesečno, se šteje, da so obresti prejete na dan spremembe na računu. ... V vseh drugih primerih mora davčni zavezanec Napoved za odmero dohodnine od prejetih obresti ... vložili pri davčnem organu do 28. februarja tekočega leta za preteko leto".
>
> S3 Primer 1: a long CFD with a 1,000 EUR dividend adjustment: "1.000 EUR se obdavči kot obresti po 81. členu ZDoh-2."

- **Dividend adjustments paid** on a short CFD: not addressed. By the general rule that actual costs are not recognised they would not be deductible. DERIVED/UNCLEAR.

---

## 6. Currency conversion and dates

**Rule.** Convert each leg at the ECB reference rate published by Banka Slovenije for the day of that leg: acquisition value at the rate of the acquisition date / date the deal was concluded, disposal value at the rate of the disposal date. CONFIRMED.

> S3 section 6.2: "Na splošno se vrednost izvedenega finančnega instrumenta ob pridobitvi v tuji valuti preračuna v eure po referenčnem tečaju Evropske centralne banke, ki ga objavlja Banka Slovenije. Preračun se opravi po tečaju, ki velja na dan pridobitve izvedenega finančnega instrumenta oziroma na dan sklenitve posla (referenčni tečaj ECB). Podobno se vrednost izvedenega finančnega instrumenta ob odsvojitvi v tuji valuti preračuna v eure po tečaju, ki ga objavlja Banka Slovenije. Preračun se opravi po tečaju, ki velja na dan odsvojitve izvedenega finančnega instrumenta".
>
> S7: "Nabavna vrednost v tuji valuti se preračuna v EUR po tečaju, ki ga objavlja Banka Slovenije. Preračun se opravi po tečaju, ki velja na dan pridobitve IFI."

**Trade date vs settlement date.** The brochure's wording "na dan sklenitve posla" (day the deal is concluded) points to the trade date. CONFIRMED for acquisitions by that wording; DERIVED for disposals (same logic; ZDDOIFI Art. 14 as in force to 2025 also counted periods "od sklenitve posla"). Settlement date is mentioned nowhere.

**Days without a published rate** (weekends, holidays): not addressed by any source found. UNCLEAR.

**Which date decides the tax year.** The year in which the disposal occurs. CONFIRMED.

> ZDDOIFI 13. člen: "Šteje se, da je dobiček dosežen ali izguba realizirana v času odsvojitve izvedenega finančnega instrumenta." 6. člen: taxed are gains "ki so doseženi v davčnem letu, ki je enako koledarskemu letu."
>
> EN: The gain is deemed achieved or the loss realised at the time of disposal; taxed are gains achieved in the tax year, which equals the calendar year.

For short positions the form calls the *opening* sale the "odsvojitev", but the gain or loss arises only when the position is closed (Art. 9(1): disposal is the transaction or event by which the taxpayer achieves gain or loss). So a short opened in 2025 and closed in 2026 belongs to tax year 2026. DERIVED; no explicit FURS sentence found.

---

## 7. Corporate actions affecting derivatives

No source addresses option or futures contract adjustments (splits, mergers, special dividends changing the symbol, multiplier or deliverable). UNCLEAR.

What can be said from the statute: a disposal is a transaction or event by which the taxpayer achieves a gain or loss (Art. 9(1)). A pure re-denomination of the contract with no cash paid realises nothing, so it should not be a disposal; the original acquisition date and total cost would carry over to the adjusted contract. An early termination or cash-out that pays an amount is a disposal at the amount paid out (Art. 11(3)). DERIVED - my reading, not a FURS position.

For certificates, FURS examples treat issuer redemption at maturity and knock-out as disposals at the amount paid (possibly 0) (S3 section 11.3). CONFIRMED for certificates.

---

## 8. Filing

### 8.1 Who and when

- **Who:** every Slovenian-resident individual who disposed of a derivative in the year (acquired on or after 15.7.2008). CONFIRMED (S4, S14).
- **Losses only:** the return must still be filed. CONFIRMED.

> S4: "To pomeni, da je treba napoved oddati ne glede na to, ali je posameznik izvedene finančne instrumente odsvojil z dobičkom ali z izgubo."
>
> EN: The return must be filed regardless of whether the derivatives were disposed of at a gain or at a loss.

- **Deadline:** 28 February of the current year for the previous year (S3 section 9; S7). When that day is not a working day FURS sets the next working day: for 2025 the public call set 2 March 2026 (S14). 28 Feb 2027 is a Sunday, so the expected deadline for 2026 is **Monday 1 March 2027**. DERIVED; X4 states the same date; the FURS public call for 2026 should be checked in January/February 2027.
- **Electronic filing is mandatory above ten transactions.** CONFIRMED.

> S14: "Napoved se mora vložiti v elektronski obliki preko sistema eDavki, če se je v zvezi s tem kapitalom opravilo več kot deset transakcij – pridobitev v preteklih letih in obdavčljivih odsvojitev v preteklem letu."
>
> EN: The return must be filed electronically via eDavki if more than ten transactions were made - acquisitions in previous years and taxable disposals in the previous year.

  That sentence also shows what the lists contain: the taxable disposals of the year plus the earlier acquisitions they consume.
- **Assessment:** FURS issues a decision by 30 April (ZDDOIFI Art. 16); payment within 30 days of service (S4). CONFIRMED.
- **Penalties (new Art. 25.a-25.d, from tax year 2026):** 250-400 EUR for not filing on time or in the prescribed manner; 400-5,000 EUR for untrue, incorrect or incomplete data; 2,500-15,000 EUR for individuals in especially serious cases (unpaid tax above 5,000 EUR). CONFIRMED (S2).

### 8.2 Document status / workflow

Paper form field "Oznaka statusa napovedi": empty for a first on-time return; 1 = filed after the deadline with justified reasons (ZDavP-2 Art. 62); 2 = self-disclosure, samoprijava (Art. 63); 3 = correction before the decision is served (Art. 64). CONFIRMED (S6, S7).

In the XML the corresponding field is `edp:Header/edp:Workflow/edp:DocumentWorkflowID`, restricted by the schema only to one character (S9). The official list of codes was not found in any public eDavki document. What is known:

- `O` is what jamsix/ib-edavki emits for a normal return and it imports. SECONDARY.
- `I` = "Samoprijava" according to X4 ("pri polju Vrsta dokumenta izberi I - Samoprijava"). SECONDARY. (jamsix/ib-edavki emits `I` in its test mode, which therefore produces a self-disclosure document.)
- FURS describes the eDavki handling without codes: self-disclosure is a checkbox on the first page of the form; late filing for justified reasons is explained in the notes field (S17).

Codes for late filing and correction are UNCLEAR.

### 8.3 Period fields

`D_IFI/PeriodStart` and `PeriodEnd` are optional `xs:date` elements; the stylesheet prints them as "Obdobje" (S9). The tax year equals the calendar year (ZDDOIFI Art. 6), so 2026-01-01 and 2026-12-31 are the natural values for tax year 2026. DERIVED; no document specifies the values. (jamsix/ib-edavki writes the broker statement's start and end dates instead.)

### 8.4 How XML import works

CONFIRMED (S9, S18):

- eDavki accepts XML import into web forms; the structure is defined by the form's XSD, which performs only a basic structural check. After import the data can be edited and the form is then submitted normally (signed in eDavki).

> S18: "V spletne obrazce lahko uvozite podatke iz datoteke zapisane v XML obliki. Ko so podatki v spletnem obrazcu, jih lahko spreminjate. Oddajo obrazca opravite po običajnem postopku vlaganja dokumenta. ... XML struktura podatkov za uvoz v obrazec je predpisana z XML shemo ki služi osnovnemu preverjenju strukture podatkov."

- The form type and version are identified by the namespace of the root element; documents are UTF-8 XML (S18).
- Current version: `D_IFI` version 4, schema `D_IFI_4.xsd`, stylesheet version 4.3, valid for filing from 1.1.2021 and for periods from 1.1.2020, with no end date listed as of 8.12.2026; taxpayer type FO only; import enabled (S9 forms list). `D_IFI_5.xsd` does not exist (HTTP 404 on 8.12.2026). Version 3 covered periods 2011-2019.
- The form is unchanged for 2026 so far: the flat rate needed no new fields. FURS's 2026 work programme mentions implementing the ZDDOIFI amendment, so a schema or validation change before the filing season cannot be excluded. Re-check the forms list in January 2027.
- Two import routes exist in the portal (SECONDARY, project README and X4): "Dokumenti > Uvoz" of the whole document, or "Uvoz popisnih listov" inside an open D-IFI form.
- Supporting documents (broker statements) can be attached; X4 advises attaching the yearly broker PDF for every year whose trades appear. SECONDARY.

### 8.5 Known validation behaviour (all SECONDARY unless noted)

- "Podatek 'Vrsta IFI' je napačen." when `TypeName` text is not exactly the official label (missing diacritics) - X2 #12.
- Long or duplicate `Code` values rejected - X2 #3, tool comments.
- Running stock must stay >= 0 on the long list and <= 0 on the short list; trades crossing zero must be split - X2 PR #213 (reported for Doh-KDVP; the same sign pattern is shown by the FURS D-IFI example S10).
- Informative calculation in eDavki is driven purely by the rows; wrong zero prices on in-the-money expiries silently produce wrong tax - X3.
- Schema-level: element order inside every sequence is fixed; `TItem` may contain `TSubItem` rows or `TShortSubItem` rows, never both; `TypeId` is the only mandatory child of `TItem`; `Sale/F5`, `F6`, `F7` are mandatory on the long list (CONFIRMED, section 10).

---

## 9. Foreign brokers and Interactive Brokers

- **FURS says nothing about Interactive Brokers.** No FURS document found mentions IBKR. The only platforms named are "Forex.com, Admiralmarkets.com, eTorro.com in podobnih" in the rolling-spot-forex passage (S3 section 4c). CONFIRMED absence, as far as public FURS material goes.
- Worldwide taxation; gains on instruments whose issuer/offeror is not a Slovenian entity are foreign-source and qualify for the foreign tax credit (ZDDOIFI Art. 4, 5, 17). CONFIRMED.
- Reporting duty of intermediaries (Art. 23, KP_IFI) binds issuers, offerors and intermediaries subject to Slovenian rules; a foreign broker does not file it, so FURS has no pre-filled data and the taxpayer reports everything. DERIVED.
- Interest-type income from derivatives paid by a non-Slovenian payer goes on the taxpayer's own interest return (S3 11.1, quoted in 5.3). CONFIRMED.
- The classification test FURS suggests for CFD-like products is the provider's key information document: if the KID shows the purpose is leveraged exposure to an underlying without owning it, the product is an IFI (S3 section 4c). CONFIRMED.
- IBKR-specific data traps (expiry rows priced 0, multiplier handling) are documented only by X3 and X1. SECONDARY.

---

## 10. Complete reference: `D_IFI_4.xsd` and the parts of `EDP-Common-1.xsd` it uses

Files read in full: `(research workspace)/xsd/D_IFI_4.xsd` and `(research workspace)/xsd/EDP-Common-1.xsd`.

### 10.1 Namespaces

- Target namespace (default, `elementFormDefault="qualified"`): `http://edavki.durs.si/Documents/Schemas/D_IFI_4.xsd`
- Imported: `http://edavki.durs.si/Documents/Schemas/EDP-Common-1.xsd` (conventional prefix `edp`), also `elementFormDefault="qualified"`.

All elements below are namespace-qualified. Every content model is an `xs:sequence`, so order is fixed as listed.

### 10.2 Document structure

```
Envelope                                  (D_IFI namespace)
  edp:Header                              1
  edp:AttachmentList                      0..1
  edp:Signatures                          1
  body                                    1
    edp:bodyContent                       1   (untyped element; may be empty)
    D_IFI                                 1
```

### 10.3 `D_IFI`

| Element | Type | Occurs | Notes |
|---|---|---|---|
| `PeriodStart` | `xs:date` | 0..1 | Comment in schema: "Common". |
| `PeriodEnd` | `xs:date` | 0..1 | |
| `TelephoneNumber` | `xs:string` | 0..1 | |
| `Email` | `xs:string` | 0..1 | |
| `TItem` | element ref | 0..unbounded | Doc: "Popisni list". |
| `Attachment` | complex | 0..unbounded | Doc: "Priloge". Contains `Document` (`typeDocumentName`, 0..1, max length 70): the list of attached evidence shown under "Priloge". |

### 10.4 `TItem` (one inventory list)

| Element | Type | Occurs | Notes |
|---|---|---|---|
| `TypeId` | `typeInventory` | 1 | `PLIFI` or `PLIFIShort`. |
| `Type` | `typeStr01to04` | 0..1 | Pattern `0[1-4]`. Vrsta IFI. |
| `TypeName` | `xs:string` | 0..1 | Label of the type; printed in the list heading. |
| `Name` | `xs:string` | 0..1 | Naziv IFI. |
| `Code` | `xs:string` | 0..1 | Trgovalna koda. |
| `ISIN` | `typeISIN` | 0..1 | Exactly 12 characters. |
| `HasForeignTax` | `xs:boolean` | 0..1 | Davek, plačan v tujini DA/NE. |
| `ForeignTax` | `typeDecimalPos14_4` | 0..1 | EUR. |
| `CountryId` | `xs:string` | 0..1 | |
| `CountryName` | `xs:string` | 0..1 | Printed in table 4. |
| choice: `TSubItem` | element ref | 0..unbounded | Long-list rows, **or** |
| choice: `TShortSubItem` | element ref | 0..unbounded | short-list rows. The two cannot be mixed in one `TItem`. |

The schema does not tie `TypeId` to the row kind; the stylesheet renders `TSubItem` only for `PLIFI` and `TShortSubItem` only for `PLIFIShort`, so they must match.

### 10.5 `TSubItem` (doc: "Popisni list IFI")

A choice of exactly one of `Purchase` or `Sale`, followed by `F8`.

`Purchase` (doc: "Pridobitev"):

| Element | Type | Occurs | Schema documentation |
|---|---|---|---|
| `F1` | `xs:date` | 0..1 | Datum pridobitve |
| `F2` | `typeGainType` | 0..1 | Način pridobitve |
| `F3` | `typeDecimalPos12_8` | 0..1 | Količina |
| `F4` | `typeDecimalPos14_8` | 0..1 | Nabavna vrednost ob pridobitvi (na enoto) |
| `F9` | `xs:boolean` | 0..1 | Trgovanje z vzvodom |

`Sale` (doc: "Odsvojitev"):

| Element | Type | Occurs | Schema documentation |
|---|---|---|---|
| `F5` | `xs:date` | **1** | Datum odsvojitve |
| `F6` | `typeDecimalPos12_8` | **1** | Količina odsvojenega v.p. |
| `F7` | `typeDecimalPos14_8` | **1** | Vrednost ob odsvojitvi |

Then `F8` (`typeDecimalNeg12_8`, 0..1): "Zaloga IFI".

### 10.6 `TShortSubItem` (doc: "Popisni list IFI za posle na kratko")

A choice of `Sale` or `Purchase` (the `Purchase` branch is marked `minOccurs="0"`, so the choice may be empty), followed by `F8`.

`Sale` (doc: "Odsvojitev"):

| Element | Type | Occurs | Schema documentation |
|---|---|---|---|
| `F1` | `xs:date` | 0..1 | Datum odsvojitve |
| `F2` | `typeDecimalPos12_8` | 0..1 | Količina odsvojenega v.p. |
| `F3` | `typeDecimalPos14_8` | 0..1 | Vrednost ob odsvojitvi |
| `F9` | `xs:boolean` | 0..1 | Trgovanje z vzvodom |

`Purchase` (doc: "Pridobitev"):

| Element | Type | Occurs | Schema documentation |
|---|---|---|---|
| `F4` | `xs:date` | 0..1 | Datum pridobitve |
| `F5` | `typeGainType` | 0..1 | Način pridobitve |
| `F6` | `typeDecimalPos12_8` | 0..1 | Količina |
| `F7` | `typeDecimalPos14_8` | 0..1 | Nabavna vrednost ob pridobitvi (na enoto) |

Then `F8` (`typeDecimalNeg12_8`, 0..1): "Zaloga IFI".

### 10.7 Simple types

| Type | Base | Constraint | Comment |
|---|---|---|---|
| `typeInventory` | `xs:string` | enumeration `PLIFI`, `PLIFIShort` | Case-sensitive. |
| `typeISIN` | `xs:string` | minLength 12, maxLength 12 | No character-class check. |
| `typeRunningNumber` | `xs:int` | minInclusive 0 | Declared, not used. |
| `typeGainType` | `xs:string` | enumeration A, B, C, D, E, F, G, H | Schema annotations (A vložek kapitala, B nakup, C povečanje kapitala družbe z lastnimi sredstvi zavezanca, D povečanje kapitala družbe iz sredstev družbe, E zamenjava kapitala ob statusnih spremembah družbe, F dedovanje, G darilo, H drugo) are the Doh-KDVP meanings. For D-IFI the form and stylesheet define A nakup, B dedovanje, C darilo, D drugo. |
| `typeDecimalPos14_4` | `xs:decimal` | pattern `\d{1,12}(\.\d{1,4})?` | Despite the name, at most 12 integer digits; up to 4 decimals; unsigned. |
| `typeDecimalPos14_8` | `xs:decimal` | pattern `\d{1,14}(\.\d{1,8})?` | Up to 14 integer digits, up to 8 decimals; unsigned. |
| `typeDecimalPos12_8` | `xs:decimal` | pattern `\d{1,12}(\.\d{1,8})?` | Up to 12 integer digits, up to 8 decimals; unsigned. |
| `typeDecimalNeg12_8` | `xs:decimal` | pattern `[-]?\d{1,12}(\.\d{1,8})?` | Optional leading minus (no plus sign). |
| `typeStr01to04` | `xs:string` | pattern `0[1-4]` | "01".."04". |
| `typeName` | `xs:string` | none | |
| `typeDocumentName` | `typeName` | maxLength 70 | |

`xs:boolean` accepts `true`, `false`, `1`, `0`; the stylesheet recognises `true`/`false` case-insensitively and prints "Da"/"Ne", so use `true`/`false`.

### 10.8 `edp:Header`

| Element | Type | Occurs | Notes |
|---|---|---|---|
| `taxpayer` | `taxPayerType` | 1 | |
| `responseTo` | `xs:string` | 0..1 | Id of the document this one answers. |
| `Workflow` | `workflowType` | 0..1 | `DocumentWorkflowID` (`DocumentIDType`: string, maxLength 1; "Vrsta dokumenta - šifra") 0..1, then `DocumentWorkflowName` (string; "Vrsta dokumenta - naziv") 0..1. |
| `CustodianInfo` | `custodianType` | 0..1 | Used when a custodian files: `name`, `address1`, `address2`, `city`, `CustodianNotes`, `CustodianSubmitDate` (date), all 0..1. |
| `domain` | `xs:string` | 0..1 | System where the document is deposited. |

`taxPayerType` (in order): a choice of `taxNumber` (`TaxNumberType`: `xs:positiveInteger`, pattern `[0-9]{8}`) or `vatNumber` (pattern `[A-Z][A-Z].+`), each 0..1; `taxpayerType` (enumeration `FO` fizična oseba, `PO` pravna oseba, `SP` fizična oseba z dejavnostjo); `name`; `address1`; `address2`; `city`; `postNumber` (string, maxLength 12); `postName`; `municipalityName`; `birthDate` (date); `maticnaStevilka`; `invalidskoPodjetje` (boolean); `resident` (boolean); `activityCode`; `activityName`; `countryID`; `countryName` - all 0..1.

The stylesheet prints from the header: `name`, `address1`, `city`, `postNumber`, `postName`, `taxNumber`, and `Workflow/DocumentWorkflowID` as "Vrsta dokumenta".

### 10.9 `edp:AttachmentList`, `edp:Signatures`, `edp:bodyContent`

- `AttachmentList`: `ExternalAttachment` 0..unbounded, each with `attachmentId` (int, 0..1), `type` (0..1), `filename` (1), `mimetype` (1), `hash` (1, string with required attribute `type`), `description` (0..1).
- `Signatures`: a choice, 0..1, of `PreparerSignature`, `DepositorSignature`, `PreparerServerSignature`, `DepositorServerSignature`, `ServerSignature`, `NonEDP`. An empty `<edp:Signatures/>` is valid and is what an import file carries; signing happens in eDavki.
- `bodyContent`: declared without a type; an empty element is valid.
- The remaining declarations in EDP-Common (`Transformation`, `TSASignature`, `receiptType`, `signerType`, `serverSignerType`, `presentationType`, `NER`, `Decimal14_0Type`, `Decimal14_2Type`, `NegativeDecimal14_0Type`, `NegativeDecimal14_2Type`) are not referenced by D-IFI content.

### 10.10 What the schema does not enforce (must be ensured by the generator)

- Chronological row order and FIFO-consistent `F8`.
- That `PLIFI` items carry `TSubItem` rows and `PLIFIShort` items carry `TShortSubItem` rows.
- That `Type`, `TypeName` and at least one of `Name`/`Code`/`ISIN` are present (all optional in the schema; the form requires type and an identifier).
- Exact `TypeName` wording (validated by eDavki, section 1.4).
- Four-decimal EUR convention (schema allows eight).
- Meaning of `F2`/`F5` codes.

---

## 11. Open questions / ambiguities

1. **Options expiring worthless.** FURS brochure examples show a zero-value disposal with a recognised loss; a FURS reply to an individual (X1, unverified) says expiry is not a disposal and no D-IFI is filed. Which one the software follows is a policy decision. A binding answer would need a written FURS clarification.
2. **Exercise and assignment of physically settled options.** No public guidance. Is the option leg a D-IFI disposal (at 0? at intrinsic value?) or nothing at all? Is the share cost basis on Doh-KDVP the strike alone, or strike adjusted by the premium? What happens to the premium received on an assigned or expired written option? The X1 reply and the forwards brochure (S11) point to "no ZDDOIFI event, shares at strike", which leaves premiums untaxed and undeducted; jamsix/ib-edavki does something else.
3. **Leverage flag for futures and for written options.** Legislative memorandum: margin trading is leveraged (names futures). FURS futures examples: 1 %. No statement for short options.
4. **Physically deliverable commodity futures and options on them** (CL, GC, agricultural) closed before delivery: inside or outside ZDDOIFI? And IBKR spot metals.
5. **Company-issued equity warrants (IBKR `WAR`):** D-IFI or Doh-KDVP?
6. **Type code for ETN/ETC** (03 "opcija in certifikat" vs 04 "drugo"), and how to detect ETN/ETC among IBKR `STK` rows.
7. **Leveraged / inverse ETFs:** treated here as fund units on Doh-KDVP by statutory reasoning; no FURS statement.
8. **IBKR leveraged spot FX (`CASH`):** treated here as spot (currency is actually acquired), hence outside D-IFI and untaxed; FURS's "rolling spot forex" passage could be argued to apply to margin FX. No FURS statement about IBKR.
9. **`TypeName` for type 03 on the short list:** "opcija" (paper form) or "opcija in certifikat" (what the tool sends)?
10. **`DocumentWorkflowID` code list** (O, I, others) is not published. `I` appears to mean self-disclosure, which conflicts with jamsix/ib-edavki's use of `I` for test output.
11. **`PeriodStart` / `PeriodEnd` expected values** (calendar year assumed).
12. **Scope of rows in each list:** only the year's disposals plus the acquisitions they consume, or the instrument's full history including still-open lots? S14's wording suggests the former; not spelled out. Also whether a short position opened in an earlier year and closed in 2026 is accepted by eDavki with its opening row dated in the earlier year (expected yes).
13. **Granularity of the normalised-cost cap** in FURS's computation (per lot pair, per row, per list).
14. **Exchange rate for days without an ECB fixing.**
15. **Unit convention with multipliers** (contracts x contract value vs units x price) - arithmetically neutral, not prescribed; and whether to use four or up to eight decimals for unit values to limit rounding error on large quantities.
16. **Corporate-action adjustments of option/futures contracts** - no guidance.
17. **Dividend adjustments paid on short CFDs** - presumably non-deductible, not stated.
18. **2027 filing season:** exact deadline (expected 1 March 2027) and whether eDavki changes the D-IFI schema or validations after ZDDOIFI-B. Re-check https://edavki.durs.si/EdavkiPortal/OpenPortal/pages/technicals/FormsXml.aspx and the FURS public call before release.
19. **Source access caveat:** uradni-list.si refused automated downloads, so ZDDOIFI-B, the KP_IFI annex, ZTFI-1 Art. 7 and ZDoh-2 Art. 93/96 were read from the racunovodstvo.net mirror. ZDDOIFI-B's content is independently confirmed by the FURS brochure (S3) and FURS pages (S4, S5). A current PISRS consolidated text of ZDDOIFI (after 21.11.2025) was not retrieved; Articles other than 9, 10, 14 and the new 25.a-25.d are unchanged from S1.
