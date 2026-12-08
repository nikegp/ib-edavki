# Doh-KDVP research: rules for a Slovenian tax resident trading through a foreign broker (tax year 2026)

Research date: 2026-12-08. Target: disposals in calendar year 2026, return due early 2027.

Confidence labels used throughout:

- **CONFIRMED** = stated in a primary source (statute on pisrs.si, FURS "podrobnejši opis", official form/instructions, official XSD/XSLT on edavki.durs.si).
- **INFERENCE** = follows from a primary source by reasoning, but the source does not say it in so many words.
- **SECONDARY** = only found in a non-official source.
- **UNCLEAR** = the sources do not settle it.

Slovenian quotes are verbatim; English is my short translation.

---

## 0. Sources (all fetched 2026-12-08; local copies in `(research workspace)/research/dl-kdvp/`)

| ID | Source | URL | Version |
|---|---|---|---|
| S1 | ZDoh-2 (Zakon o dohodnini), unofficial consolidated text NPB 36 | https://pisrs.si/pregledPredpisa?id=ZAKO4697 (text: https://pisrs.si/api/datoteke/integracije/358727637) | includes all amendments up to Uradni list 40/25 (ZINR) |
| S2 | ZDavP-2 (Zakon o davčnem postopku), NPB 32 | https://pisrs.si/pregledPredpisa?id=ZAKO4703 (text: https://pisrs.si/api/datoteke/integracije/594731150) | up to 100/25 and 1102/26 (odl. US) |
| S3 | FURS podrobnejši opis "Obresti, dividende in dobiček iz kapitala in dohodek z INR" | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Obresti_dividende_in_dobicek_iz_kapitala.doc | 15. izdaja, avgust 2026 |
| S4 | FURS podrobnejši opis "Dobiček iz kapitala – pravilo navidezne odsvojitve kapitala" (wash-sale rule, 23 worked examples) | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Dobicek_iz_kapitala_-_pravilo_navidezne_odsvojitve_kapitala.docx | 1. izdaja, januar 2015 |
| S5 | FURS podrobnejši opis "Odlog ugotavljanja davčne obveznosti po 1. in 2. točki drugega odstavka 100. člena ZDoh-2" | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Odlog_ugotavljanja_davcne_obveznosti.doc | marec 2026 |
| S6 | Official instructions for the Doh-KDVP form, tax year 2026 onward ("Od odmernega leta 2026 dalje") | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_kdvp_26.n.sl.pdf | Priloga 9, as amended by Uradni list RS 426/26 (24. 4. 2026) |
| S7 | Official Doh-KDVP form (DOHKAP št. 4), tax year 2026 onward | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_kdvp_26.i.sl.pdf | same |
| S8 | eDavki form page for Doh-KDVP (who/when/how, forms per year) | https://edavki.durs.si/EdavkiPortal/OpenPortal/CommonPages/Opdynp/PageD.aspx?category=vrednostni_papirji_drugi_delezi_investicijski_kuponi | live |
| S9 | Official XML schema | https://edavki.durs.si/Documents/Schemas/Doh_KDVP_9.xsd and https://edavki.durs.si/Documents/Schemas/EDP-Common-1.xsd | version 9 |
| S10 | Official display transform (contains the code lists as rendered by eDavki) | https://edavki.durs.si/Documents/Transforms/Doh_KDVP_9.23-display-sl.xslt | 9.23 |
| S11 | eDavki "XML strukture obrazcev" table (schema versions, import support) | https://edavki.durs.si/EdavkiPortal/OpenPortal/pages/technicals/formsxml.aspx | live |
| S12 | eDavki "Uvoz podatkov iz datoteke" | https://edavki.durs.si/EdavkiPortal/OpenPortal/CommonPages/Opdynp/PageD.aspx?category=technicals_manualimport | live |
| S13 | FURS public call (Javni poziv) for 2025 returns | https://www.gov.si/assets/organi-v-sestavi/FURS/Novice-2026/Javni-poziv-rok-je-2.3.2026.pdf | 2026 |
| S14 | FURS notice: e-filing of Doh-KDVP requires eVročanje | https://www.gov.si/novice/2023-02-10-elektronska-napoved-dobicka-iz-kapitala-in-obvezna-prijava-v-storitev-evrocanje/ | 10. 2. 2023 |
| S15 | FURS podrobnejši opis "Obdavčitev dobička od odsvojitve izvedenih finančnih instrumentov" (scope of D-IFI) | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Davek_od_dobicka_od_odsvojitve_izvedenih_financnih_instrumentov/Opis/Obdavcitev_dobicka_od_odsvojitve_izvedenih_financnih_instrumentov.docx | current |
| S16 | FURS brochure "Mednarodna obdavčitev posameznikov" | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Mednarodno_obdavcenje/Opis/Brosura_Mednarodna_obdavcitev_posameznikov.docx | current |
| S17 | FURS podrobnejši opis "Obdavčitev obresti iz diskontiranih dolžniških vrednostnih papirjev po ZDoh-2" | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Obdavcitev_obresti_iz_diskontiranih_dolzniskih_vrednostnih_papirjev_po_ZDoh-2.doc | current |
| S18 | FURS "Usmeritve pri dostavi podatkov KP-KDVP" (broker reporting, prefill rules) | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Usmeritve_pri_dostavi_podatkov_KP-KDVP.docx | januar 2017 |
| S19 | Broker reporting schema (has the `WashSale` attribute) | https://edavki.durs.si/Documents/Schemas/KP_KDVP_2.xsd | version 2 |
| S20 | ZDoh-2V, Uradni list RS 66/19 | https://pisrs.si/api/uradni-list/objava/u2019066.pdf | 5. 11. 2019 |
| S21 | ZDoh-2Z, Uradni list RS 39/22 | https://pisrs.si/api/uradni-list/objava/u2022039.pdf | 21. 3. 2022 |
| S22 | Pravilnik o obrazcih za napovedi ... (form rulebook), NPB 6 | https://pisrs.si/pregledPredpisa?id=PRAV13926 | UL 80/19 ... 107/25, 426/26 |
| S23 | Banka Slovenije exchange rates page | https://www.bsi.si/en/statistics/exchange-rates | live |
| S24 | DURS pojasnilo št. 42153-18/2008 of 26. 5. 2008 (wash-sale rule). Primary document, but retrieved from a secondary host | https://www.racunovodstvo.net/pojasnila/priloga/6114/42153-18-2008.pdf | 2008 |
| S25 | FURS example of a completed paper return (2021) | https://www.fu.gov.si/fileadmin/Internet/Zivljenjski_dogodki/Primer_Napoved_za_odmero_dohodnine_od_dobicka_od_odsvojitve_vrednostnih_papirjev_in_drugih_delezev_ter_investicijskih_kuponov.pdf | 2022 |
| S26 | FURS podrobnejši opis "Davčna obravnava dohodkov iz kuponskih obveznic in delnic" | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Davcna_obravnava_dohodkov_iz_kuponskih_obveznic_in_delnic.doc | oktober 2023 |
| X1 | Existing project README (SECONDARY; practitioner notes on eDavki import) | `README.md` | repo |

Not reachable: `www.uradni-list.si` (TLS certificate expired on the day of research). All Uradni list content was taken from pisrs.si instead.

---

## 1. What is taxable and where it is reported

### 1.1 Basic definition of "kapital" and "odsvojitev"

**Rule.** Capital gains tax under ZDoh-2 chapter III.6.3 applies to (1) real estate, (2) securities and shares in companies, cooperatives and other organisational forms, (3) investment coupons. Any disposal counts: sale, gift, exchange, redemption of a fund unit, liquidation payout, payout on capital reduction, etc. **CONFIRMED.**

> ZDoh-2, 93. člen: »Za kapital po tem poglavju se štejejo: 1. nepremičnina ...; 2. vrednostni papirji in deleži v gospodarskih družbah, zadrugah in drugih oblikah organiziranja; 3. investicijski kuponi.«
> (Capital is: real estate; securities and shares in companies; investment coupons.)

> ZDoh-2, 94. člen: »Za odsvojitev kapitala po tem poglavju se šteje vsaka odsvojitev kapitala ali dela kapitala, kot je zlasti prodaja kapitala, dajanje kapitala v dar, zamenjava kapitala, unovčitev investicijskega kupona, izplačilo sorazmernega dela likvidacijske mase v primeru likvidacije investicijskega sklada, izplačilo lastniškega deleža v primeru prenehanja gospodarske družbe ..., izplačilo lastniškega deleža v primeru zmanjšanja lastniškega kapitala ..., izstopa ali izključitve ter drugi primeri izplačila lastniškega deleža, izplačanega v denarju ali v naravi, če ni s tem zakonom drugače določeno.«
> (Disposal is every disposal of capital or part of it, in particular sale, gift, exchange, redemption of an investment coupon, liquidation payout, ...)

Source: S1.

A resident is taxed on worldwide disposals, including through foreign platforms. **CONFIRMED**, see section 12.

### 1.2 Instrument-by-instrument

| Instrument | Treatment | Where reported | Confidence |
|---|---|---|---|
| Shares (ordinary, preferred) | Capital under art. 93 point 2 | Doh-KDVP, PLVP | CONFIRMED (S1, S26) |
| Mutual fund / UCITS units | "Investicijski kuponi", art. 93 point 3. Redemption is a disposal | Doh-KDVP, PLVP with `IsFond=true` | CONFIRMED (S1, S3) |
| ETFs | Not named in ZDoh-2 or in the Doh-KDVP instructions. FURS treats a share/unit in an investment fund (even one organised as an investment company / umbrella plc) as an investment coupon under art. 93 point 3. By that reasoning a UCITS ETF is an investment coupon. Tax rate, holding-period schedule and form are the same either way | Doh-KDVP, PLVP | Doh-KDVP: INFERENCE (strong). `IsFond` value for ETFs: UNCLEAR, see 1.3 |
| Switches between sub-funds of an umbrella fund | Exchange = disposal, but deferral possible under art. 100(2) point 3 when the management company is resident in Slovenia or another EU member state and ensures traceability; the management company files the notification for all holders | Deferred: nothing on Doh-KDVP at the switch | CONFIRMED (S1 art. 100; S2 art. 331(6)) |
| Bonds and other debt securities | Gain on disposal is exempt. No Doh-KDVP at all. Interest (incl. accrued) is taxed as interest | Not on Doh-KDVP. Interest goes to Doh-Obr | CONFIRMED (S1 art. 96(2) point 4; S3; S6) |
| T-bills, zero-coupon bonds | Debt securities. The discount is interest, computed for the holding period by constant yield (art. 88) | Doh-Obr, not Doh-KDVP | CONFIRMED (S17) |
| Money-market funds | A fund: redemption/sale of units is a disposal of investment coupons (Doh-KDVP, even when gain is zero). Distributions "in the form of interest" are interest (Doh-Obr); other distributions are dividends | Doh-KDVP for unit sales + Doh-Obr/Doh-Div for distributions | CONFIRMED (S3, Q&A 6.2 no. 12, 18, 18a) |
| ADRs / GDRs | No FURS statement found. They are transferable equity-type securities, so art. 93 point 2 | Doh-KDVP, PLVP | INFERENCE |
| REITs (listed shares) | No FURS statement found. Listed REIT shares are securities | Doh-KDVP, PLVP | INFERENCE |
| Options, futures, CFDs, swaps | Derivatives under ZDDOIFI | D-IFI, not Doh-KDVP | CONFIRMED (S15) |
| Certificates of any kind (discount, bonus, index, turbo, guaranteed) | Derivatives under ZDDOIFI "ne glede na to, kako so strukturirani" | D-IFI | CONFIRMED (S15) |
| ETCs | Debt security without coupon/discount yield, so a derivative under ZDDOIFI | D-IFI | CONFIRMED (S15, point 4.0 e) |
| ETNs | Same reasoning | D-IFI | CONFIRMED (S15, point 4.0 f) |
| Crypto ETPs | Not named by FURS. Most are legally ETNs/ETCs (debt securities), which FURS puts under ZDDOIFI. A crypto product structured as a fund share would instead be Doh-KDVP | D-IFI if ETN/ETC-type | INFERENCE; per-product legal form decides. UNCLEAR for edge cases |
| Warrants | FURS does not name "warrants" separately. Covered warrants issued by banks are certificates/derivatives (D-IFI). Company-issued subscription warrants are closer to the PSR case below | UNCLEAR |
| Subscription rights (PSR) received by existing shareholders | FURS: an equity security; sale is a taxable disposal under chapter III.6.3; purchase value is zero | Doh-KDVP | CONFIRMED (S3, Q&A 6.1 no. 6) |
| Fractional shares | No FURS statement. The XSD allows 8 decimal places in quantities | Doh-KDVP | INFERENCE (schema supports it) |
| Spot FX | Not a derivative, not capital under art. 93; gains of a private individual are not taxed (art. 32 point 1) | Nowhere | CONFIRMED for "not a derivative" (S15 4.0 b); exemption per S1 art. 32 |

Key quotes:

> ZDoh-2, 96. člen (2): »Dohodnine se ne plača tudi od dobička iz kapitala, doseženega pri: ... 4. odsvojitvi dolžniških vrednostnih papirjev;«
> (No income tax on capital gains from the disposal of debt securities.)

> S3, 4.2: »Za vrednostne papirje se ne štejejo dolžniški vrednostni papirji.«
> (Debt securities do not count as securities [for this chapter].)

> S6, Uvod: »Napovedi ne vložijo zavezanci, ki so: – odsvojili dolžniške vrednostne papirje; – odsvojili kapital (ki ni dolžniški vrednostni papir) po petnajstih letih imetništva; ...«
> (No return is filed by taxpayers who disposed of debt securities, or of capital held more than fifteen years.)

> S3, Q&A 6.2 no. 18 (Revolut money-market fund, a "plc" umbrella fund): »kapitalski dobiček, dosežen z odsvojitvijo delnice oz. deleža v investicijskem skladu (tj. investicijski kuponi iz 3. točke 93. člena ZDoh-2), se obdavči v skladu s poglavjem III.6.3. zakona (Dobiček iz kapitala).«
> (A capital gain from disposing of a share or unit in an investment fund, i.e. investment coupons under art. 93 point 3, is taxed under chapter III.6.3.)

> S3, Q&A 6.2 no. 18a: »... ne bo dosegel dobička niti izgube z odsvojitvijo, ne glede na to, pa je dolžan vložiti prej navedeno napoved do zakonsko določenega roka.«
> (Even with neither gain nor loss, the return must still be filed.)

> S15, 4.0: »Za izvedene finančne instrumente po ZDDOIFI se tako štejejo tudi certifikati, in sicer ne glede na to, kako so strukturirani (tj. ne glede na obliko oziroma vrsto).«
> (Certificates count as derivatives under ZDDOIFI regardless of structure.)

> S15, 4.0 e: »... se ETC uvrščajo med izvedene finančne instrumente iz prvega odstavka 8. člena ZDDOIFI. ... dobiček, dosežen z odsvojitvijo ETC, obdavči skladno z določbami ZDDOIFI.«
> S15, 4.0 f: »Produkti Exchange Traded Notes (ETN) se zaradi svoje narave davčno obravnavajo kot izvedeni finančni instrumenti po ZDDOIFI.«
> (ETCs and ETNs are derivatives under ZDDOIFI.) Note that the same FURS text contrasts ETCs with ETFs: »se z njimi trguje podobno kot z ETF in bi jih bilo možno iz tega vidika uvrstiti tudi v skupino lastniških vrednostnih papirjev« (they trade like ETFs and could from that angle be grouped with equity securities), which implies FURS regards ETFs as equity-type securities outside ZDDOIFI.

### 1.3 What the `IsFond` flag changes

**Rule.** In the XML each `Securities`, `SecuritiesShort`, `SecuritiesWithContract`, `SecuritiesWithContractShort` list carries `IsFond` (boolean, default `false`). The schema documents it as "is the security a fund". **CONFIRMED** effects, read from the official display transform (S10):

1. The list title changes: `IsFond='true'` renders »Popisni list investicijskega kupona«, otherwise »Popisni list vrednostnega papirja«.
2. Column 11 (`F11`, reduced purchase value after a capital reduction) and the `Resolution`/`ResolutionDate` lines are shown only when `IsFond!='true'`.
3. From period end year 2026, the legend for code K differs: »prenos investicijskih kuponov iz INR« (fund) versus »prenos vrednostnih papirjev iz INR«.

> S9: `IsFond` documentation: »Indikator ali je vrednostni papir sklad. Če je sklad potem je vrednost 'true', drugače je 'false'.«
> (Indicator whether the security is a fund.)

No source says `IsFond` changes the tax computation; rate schedule (art. 132), FIFO (art. 103) and the wash-sale rule (art. 97(5)) apply equally to art. 93 points 2 and 3. **INFERENCE.**

Whether an exchange-traded ETF should be flagged `IsFond=true` is **UNCLEAR**: FURS has no ETF-specific statement. The existing project sets `IsFond=false` for everything (X1 code, SECONDARY).

---

## 2. Popisni list types

The schema enumeration `typeInventory` has exactly six values; there are no others. **CONFIRMED** (S9).

| `InventoryListType` | XML element | Official name | When used |
|---|---|---|---|
| `PLVP` | `Securities` | Popisni list vrednostnega papirja oziroma investicijskega kupona | Normal long positions in shares / fund units. One list per kind of security. This is the list for a self-directed IBKR account |
| `PLVPSHORT` | `SecuritiesShort` | Popisni list vrednostnega papirja oziroma investicijskega kupona za posle na kratko | Short sales (sale first, covering purchase later) |
| `PLVPGB` | `SecuritiesWithContract` | Popisni list vrednostnega papirja, ki je v gospodarjenju pri borznoposredniški družbi na podlagi pogodbe o gospodarjenju | Only when the taxpayer keeps a separate stock record for securities under a discretionary portfolio-management contract (art. 103(2)). Adds `StockExchangeName` (name of the brokerage, max 30 chars) |
| `PLVPGBSHORT` | `SecuritiesWithContractShort` | same, for short transactions | Short transactions inside such a managed portfolio |
| `PLD` | `Shares` | Popisni list deleža v gospodarskih družbah, zadrugah in drugih oblikah organiziranja | Non-securitised ownership stakes (d.o.o. shares etc.). Not relevant to a brokerage account |
| `PLVPZOK` | `SecuritiesCapitalReduction` | Popisni list vrednostnega papirja za primer zmanjšanja osnovnega kapitala ob nespremenjeni količini vrednostnega papirja | Payout on a reduction of share capital where the number of shares stays the same |

> S6, point 13: »Popisni list se izpolnjuje, kadar zavezanec vodi ločeno evidenco zalog vrednostnih papirjev, ki jih ima v gospodarjenju pri borznoposredniški družbi na podlagi pogodbe o gospodarjenju z vrednostnimi papirji.«
> (The managed-portfolio list is used when the taxpayer keeps a separate stock record for securities under a management contract.)

> S18 (prefill rules, shows how FURS itself classifies): »PLVP: iz PODVP --> MAN=false, SHORT=false ...; PLVPSHORT: ... SHORT je true ...; PLVPGB: MAN=true, SHORT=false ...; PLVPGBSHORT: MAN=true, SHORT=true«.

### Short selling of shares

**Rule.** Short sales of securities are reported on Doh-KDVP (not D-IFI) on the `PLVPSHORT` list: each sale first, then each covering purchase. The list is filled in for the year in which the **covering purchase** (acquisition) happens. **CONFIRMED** (S6 point 12, S7).

> S6, point 12: »Popisni list se izpolnjuje za tiste vrednostne papirje, ki so bili v koledarskem letu pridobljeni pred potekom petnajstih let od dneva, ko so bili odsvojeni.«
> (The list is completed for securities that were acquired in the calendar year, within fifteen years of the day they were disposed of.)

> S6, point 12: »V popisni list se vpišeta ločeno za vsako vrsto vrednostnega papirja najprej vsaka odsvojitev in nato vsaka pridobitev vrednostnega papirja. Posamezna odsvojitev ... se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 1, 2, 3 in 7. Posamezna pridobitev ... stolpci 4, 5, 6, 7, 8 in 9.«
> (First each disposal, then each acquisition; disposal rows fill columns 1, 2, 3, 7; acquisition rows fill columns 4–9.)

Differences from the long list (**CONFIRMED**, S7/S9/S10): no wash-sale column, no F11, no loss-transfer / EU-exchange / venture-capital flags on the paper list (only "Davek, plačan v tujini"), and a **different code list for "način pridobitve"** (see 3.3).

The statute treats the lending leg as a non-disposal for the lender:

> ZDoh-2, 95. člen point 4: »prenos kapitala posojilojemalcu ali zastavnemu upniku v primeru ustanovitve zastavne pravice na kapitalu, in prenos nazaj posojilodajalcu oziroma zastavitelju, razen prenosa nazaj v primeru, ko se posojeni kapital proda in vrne novo kupljeni kapital;«
> (Transfer to a borrower or pledgee and the transfer back is not a disposal, except a transfer back where the lent capital was sold and newly bought capital is returned.)

How the 15-year exemption, the rate schedule and losses work for short positions is not spelled out anywhere beyond the sentence above. **UNCLEAR** in detail; in practice a short is always held well under five years.

---

## 3. Row fields, codes and flags

### 3.1 PLVP (`Securities`) rows

Mapping of paper columns to XML elements is **CONFIRMED** by the display transform (S10), which renders, in this order: `Purchase/F1, Purchase/F2, Purchase/F3, Purchase/F4, Purchase/F5, Sale/F6, Sale/F7, F8, Sale/F9, Sale/F10, Purchase/F11`.

A row is either a `Purchase` or a `Sale` (XSD `xs:choice`), plus `ID` and `F8`.

| Col | XML | Meaning (S6 point 11) | Type / format (S9) |
|---|---|---|---|
| Zap. št. | `Row/ID` | Running number | int ≥ 0, **required** |
| 1 | `Purchase/F1` | Datum pridobitve. Chronological order, starting with the first acquisition of the security that was disposed of within 15 years | `xs:date` (YYYY-MM-DD) |
| 2 | `Purchase/F2` | Način pridobitve (code) | enumeration A–K, see 3.3 |
| 3 | `Purchase/F3` | Količina acquired in the single transaction | `typeDecimalPos12_8`: `\d{1,12}(\.\d{1,8})?`, unsigned |
| 4 | `Purchase/F4` | Nabavna vrednost ob pridobitvi (na enoto), in EUR | `typeDecimalPos14_8`: `\d{1,14}(\.\d{1,8})?`, unsigned |
| 5 | `Purchase/F5` | Plačan davek na dediščine in darila (inheritance and gift tax the taxpayer paid on acquiring these securities) | `typeDecimalPos14_4`: `\d{1,10}(\.\d{1,4})?`, unsigned |
| 6 | `Sale/F6` | Datum odsvojitve | `xs:date` |
| 7 | `Sale/F7` | Količina odsvojenega v. p. | `typeDecimalPos12_8`, unsigned |
| 8 | `Row/F8` | Zaloga v. p. (running stock after the row), FIFO | `typeDecimalNeg12_8`: `[-]?\d{1,12}(\.\d{1,8})?` (may be negative) |
| 9 | `Sale/F9` | Vrednost ob odsvojitvi (na enoto), in EUR | `typeDecimalPos14_8`, unsigned |
| 10 | `Sale/F10` | »Pravilo iz drugega odstavka v povezavi s petim odstavkom 97. člena ZDoh-2« (DA/NE) | `xs:boolean` |
| 11 | `Purchase/F11` | Reduced per-unit purchase value after an earlier capital reduction at unchanged quantity. Only if such a payout happened before | `typeDecimalPos14_8` |

> S6: »Posamezna pridobitev ... se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 1, 2, 3, 4, 5 in 8 ter 11. Posamezna odsvojitev ... se vpiše v samostojno vrstico tako, da se izpolnijo stolpci 6, 7, 8, 9 in 10.«
> (An acquisition row fills columns 1–5, 8 and 11; a disposal row fills columns 6–10.)

Sign rules: all quantities and prices are unsigned in the schema; a sale is expressed by being a `Sale` row, not by a negative number. Only `F8` (stock) may carry a minus sign. **CONFIRMED** (S9).

Decimals: the paper form says »Zneski se vpisujejo v EUR s centi« (amounts in EUR with cents), but the XSD allows up to 8 decimals for quantity and unit values, and the display transform formats them with 4 to 8 decimals (template `Amount4to8`). **CONFIRMED** (S7, S9, S10). The existing project writes 4 decimals (X1, SECONDARY).

List header fields (S9): `ISIN` (max 12 chars), `Code` (trading code, max 10 chars), `Name` (max 100 chars), `IsFond`, `Resolution` (max 100) and `ResolutionDate` (only for capital-reduction cases). All optional in the schema.

> S6: »Zavezanec na popisnem listu navede ISIN kodo, trgovalno kodo ali naziv vrednostnega papirja oziroma investicijskega kupona ali naziv izdajatelja ...«
> (State the ISIN, the trading code, or the name of the security or of the issuer.)

### 3.2 PLVPSHORT (`SecuritiesShort`) rows

The XML reuses the **same F-codes as the long list**, but the paper column numbers differ. **CONFIRMED** by S10, which renders in this order: `Sale/F6, Sale/F7, Sale/F9, Purchase/F1, Purchase/F2, Purchase/F3, F8, Purchase/F4, Purchase/F5`.

| Paper col | XML | Meaning |
|---|---|---|
| 1 | `Sale/F6` | Datum odsvojitve (chronological, starting with the first sale) |
| 2 | `Sale/F7` | Količina odsvojenega v. p. |
| 3 | `Sale/F9` | Vrednost ob odsvojitvi (na enoto) |
| 4 | `Purchase/F1` | Datum pridobitve |
| 5 | `Purchase/F2` | Način pridobitve, **short code list A–D** (3.3) |
| 6 | `Purchase/F3` | Količina pridobljenega v. p. |
| 7 | `Row/F8` | Zaloga v. p. |
| 8 | `Purchase/F4` | Nabavna vrednost ob pridobitvi (na enoto) |
| 9 | `Purchase/F5` | Plačan davek na dediščine in darila |

There is no `F10` and no `F11` in `SecuritiesShort`. Whether stock (`F8`) on a short list should run negative (sale reduces from zero) is not stated in the instructions; the schema type allows a minus sign and the existing project writes negative running stock (X1, SECONDARY). **UNCLEAR** officially.

### 3.3 "Način pridobitve" codes

The XSD has one shared enumeration `typeGainType` with values A–K (S9). Which letters are valid, and what they mean, depends on the list type. **CONFIRMED** from the 2026 paper form (S7) and the transform legends (S10).

**PLVP (long list), tax year 2026:**

| Code | Meaning (S7) | When it applies |
|---|---|---|
| A | vložek kapitala | Capital contribution on founding a company |
| B | nakup | Purchase. The normal case for broker trades |
| C | povečanje kapitala družbe z lastnimi sredstvi zavezanca | New shares subscribed and paid by the holder in a capital increase |
| D | povečanje kapitala družbe iz sredstev družbe | New shares from a capital increase out of company funds (purchase value = 0, date = date of the resolution; art. 98(4), 101(6)) |
| E | zamenjava kapitala ob statusnih spremembah družbe | Shares received in exchange in mergers, divisions and similar status changes |
| F | dedovanje | Inheritance |
| G | darilo | Gift |
| H | drugo | Other |
| J | pridobitev delnic v inovativnih zagonskih podjetjih – posebna davčna obravnava po 45.b členu ZDoh-2 | Shares received as income by employees of innovative start-ups (shown from period year 2025) |
| K | prenos vrednostnih papirjev ali investicijskih kuponov z INR na trgovalni račun davčnega zavezanca | Transfer from an individual investment account (INR) to the trading account (shown from period year 2026) |

Code I does not appear on the 2026 PLVP list. In the XSD its documentation is »povečanje kapitalskega deleža v osebni družbi zaradi pripisa dobička kapitalskemu deležu / prenos investicijskih kuponov iz INR ...«; it is used on PLD (personal-company profit attribution) and, per S10, as the INR-transfer code on the managed-portfolio list.

**PLVPSHORT and PLVPGBSHORT (short lists):** a different, four-letter list. **CONFIRMED** (S7, S10, S6 points 12 and 14).

| Code | Meaning |
|---|---|
| A | nakup |
| B | dedovanje |
| C | darilo |
| D | drugo |

> S6, point 12: »V stolpec 5 se vpiše način pridobitve po oznakah (A, B, C, D), navedenih na obrazcu.«

So a covering purchase on a short list is `F2 = "A"`, whereas an ordinary purchase on a long list is `F2 = "B"`. The schema cannot enforce this (same enumeration type). The existing project follows this (X1).

Inconsistency to be aware of (**CONFIRMED** as an inconsistency between official artefacts): on the 2026 paper form the capital-reduction list (PLVPZOK) labels the start-up code as I and the INR code as J, while the transform S10 uses J and K for the same list; and the paper managed-portfolio list (PLVPGB) uses I for the INR transfer. None of this affects a foreign-broker account.

Which code to use for corporate-action acquisitions that are neither D nor E (for example shares received on option assignment, RSU vesting, ADR conversions) is not defined beyond "H – drugo". **UNCLEAR.**

### 3.4 Gift / inheritance tax field (F5)

**Rule.** F5 is the amount of Slovenian inheritance-and-gift tax the taxpayer paid when acquiring the securities. It is one of the few costs that increase the value at acquisition. **CONFIRMED.**

> S6: »V stolpec 5 se vpiše znesek davka na dediščine in darila, ki ga je plačal zavezanec ob pridobitvi vrednostnih papirjev oziroma investicijskih kuponov.«
> ZDoh-2, 98. člen (7): »Stroški iz prvega odstavka tega člena so: ... 2. znesek davka na dediščine in darila in davka na promet nepremičnin, ki ga je plačal zavezanec ob pridobitvi kapitala; ...«

Note the unit: F4 is per unit, F5 is described as "znesek" (an amount) with a 4-decimal type. Whether F5 is the total for the row or per unit is not stated; the natural reading is the total for the row. **UNCLEAR.**

### 3.5 Zaloga (running stock, F8)

**Rule.** F8 is the computed stock of the same kind of security after each row, kept by FIFO. **CONFIRMED.**

> S6: »V stolpec 8 se vpiše izračunana zaloga vrednostnih papirjev oziroma investicijskih kuponov. Zaloge istovrstnega kapitala se vodijo po metodi zaporednih cen (FIFO).«

**Partially sold lots from earlier years.** In a later year's return, the acquisition row shows only the **remaining** quantity, with the original acquisition date. **CONFIRMED** (S3, Q&A 6.1 no. 17).

> S3, Q&A 17: »V kolikor davčni zavezanec pridobi, npr. v letu 2020, delnice in del teh delnic odsvoji v letu 2024, drugi del pa v letu 2025, mora v napoved, vloženo za opravljeno odsvojitev v letu 2025, vpisati pridobitev, to je zalogo vrednostni papirjev, ki jo zavezanec še ima (razliko). Pri tem mora navesti tudi datum pridobitve.«
> (If shares bought in 2020 are partly sold in 2024 and partly in 2025, the 2025 return must show the acquisition as the stock still held (the difference), with the acquisition date.)
> FURS example: 320 bought 12. 1. 2020; 2024 return shows purchase 320, sale 160, stock 160; 2025 return shows purchase **160** (same date), sale 160.

Ending stock need not be zero: FURS's own example return (S25) shows purchase of 32, sale of 30, stock 2. **CONFIRMED.** (The project README's "stock at the last entry must be 0" is a project convention, not a FURS rule.)

In the FURS paper example (S25) the stock cell on the purchase row is left blank and only the sale row carries stock, although S6 says purchase rows also fill column 8.

Which purchases must be listed: S6 says »vsaka pridobitev in vsaka odsvojitev« (every acquisition and every disposal), while the broker-prefill guidance S18 only requires »transakcije o pridobitvah, ki zapirajo transakcije odsvojitve (ne glede na leto)« (purchases that close the disposals, regardless of year). Whether purchases not yet sold (but relevant for the 30-day rule, possibly in January of the next year) must be listed is **UNCLEAR**.

### 3.6 Wash-sale rule (30 days) and column 10 / `F10`

**Rule (statute).** A loss on securities, shares or fund units does not reduce the positive tax base if (1) the taxpayer acquires substantially identical replacement capital, or a right or obligation to buy it, within 30 days before or after the disposal, or (2) a family member, or a legal person in which the taxpayer holds at least 25 %, directly or indirectly acquires the same kind of capital. **CONFIRMED.**

> ZDoh-2, 97. člen (5): »Ne glede na drugi odstavek tega člena, negativna razlika (izguba), ki je dosežena z odsvojitvijo kapitala iz 2. in 3. točke 93. člena tega zakona, ne zmanjšuje pozitivne davčne osnove po tem poglavju: 1. če zavezanec v roku 30 dni pred ali po odsvojitvi kapitala pridobi vsebinsko istovrstni nadomestni kapital, ali pridobi pravico do nakupa ali obveznost nakupa istovrstnega kapitala ali 2. če zavezanec odsvoji kapital in zavezančev družinski član ali pravna oseba, v kateri ima zavezanec lastniški delež ali pravico do lastniškega deleža v višini najmanj 25% ..., neposredno ali posredno pridobi istovrstni kapital.«

Family member for this purpose (art. 16(7)): spouse, child, adopted child, stepchild, child of the unmarried partner, parents and adoptive parents, same-sex registered partner and their child. **CONFIRMED** (S1).

Note that "pravico do nakupa ali obveznost nakupa istovrstnega kapitala" covers buying a call or writing a put on the same share. **CONFIRMED** by the wording; no FURS example of it.

**How FURS applies it (S4, S24). CONFIRMED:**

> S4: »V obdobje navidezne odsvojitve kapitala za kakršno koli odsvojitev z izgubo se torej všteva 61 dni: dan odsvojitve, 30 dni pred odsvojitvijo in 30 dni po odsvojitvi.«
> (The window is 61 days: the day of disposal, 30 days before and 30 days after.)

- It applies only to losses. The disallowed loss simply gives a tax base of zero for that transaction; it is **not** added to the cost of the replacement shares and does not change their holding period (»Pravilo ne vpliva na rok imetništva kapitala«; »ne vpliva na pravila določanja vrednosti ob pridobitvi ali vrednosti ob odsvojitvi "starega" in "nadomestnega" kapitala«).
- "Vsebinsko istovrsten" is glossed as "(identičen)" (identical).
- It is **quantitative**: »Izraz "nadomestni kapital" je potrebno razumeti "količinsko"«. A sale can be partly disallowed, e.g. example 3: sale of 25 at a loss, 20 repurchased 26 days later gives "NE-20 DA-5".
- If the whole holding is sold in one disposal so that stock is zero (and nothing is bought within 30 days after), the loss is fully recognised even if some of the lots were bought within the previous 30 days (examples 14, 18): »Če zavezanec ves pridobljeni kapital odsvoji zgolj v eni odsvojitvi, torej je zaloga nič, se izguba v celoti prizna ... Če pa ne odsvoji ves kapital, torej je zaloga večja od nič, se uporabi pravilo navidezne odsvojitve.«
- Purchases within 30 days **after** a full liquidation do disallow the loss up to the repurchased quantity (examples 9, 12, 20, 21).
- With several loss sales the rule is applied chronologically; replacement purchases are consumed by the earliest loss sale first (examples 16, 17).
- FURS applies the rule in its own computation: »Pravilo je upoštevano pri programskem izračunu odmere dohodnine od dobička iz kapitala ...« (S24, 2008: the rule is built into the programmatic assessment calculation).

All 23 FURS examples are in S4 (local text copy: `dl-kdvp/txt/Dobicek_iz_kapitala_-_pravilo_navidezne_odsvojitve_kapitala.txt`); they are the best available test vectors.

**How to mark it on the return: the meaning of column 10 / `F10` is UNCLEAR.** The official artefacts point in opposite directions:

- Paper form and instructions (S6, S7): column 10 is "DA" when the **conditions for reducing the positive tax base are fulfilled**, i.e. the loss may be used: »V stolpec 10 se vpiše »DA«, če je izpolnjen pogoj za zmanjšanje pozitivne davčne osnove, oziroma »NE«, če pogoj ni izpolnjen.« In S4, likewise, "DA" means the loss is recognised and "NE" that it is not.
- FURS's own completed example (S25) writes "NE" on an ordinary **profitable** sale.
- The broker-reporting schema (S19) names the corresponding attribute `WashSale`, boolean, **default `false`**, with the same documentation string as `F10`. A default of `false` only makes sense if `true` means "the wash-sale rule applies (loss not recognised)".
- The display transform (S10) renders `F10` true as "Da" and false or missing as "Ne".
- The existing project never writes `F10` (X1), so eDavki shows "Ne" for every sale.

No primary source documents how eDavki's calculation uses `F10`. Given S24 (FURS computes the rule itself), the flag may be informational. This needs a test in eDavki (see Open questions).

### 3.7 KDVPItem flags

All four are optional booleans on `KDVPItem` and correspond to the DA/NE lines at the top of each paper popisni list. **CONFIRMED** (S6, S7, S9).

| XML | Paper line | Meaning | For an IBKR retail account |
|---|---|---|---|
| `HasForeignTax` (+ `ForeignTax`, `FTCountryID`, `FTCountryName`) | »Davek, plačan v tujini« | "DA" if tax on the capital gain was paid abroad; feeds table 7 "Uveljavljanje odbitka davka, plačanega v tujini" (security label, foreign tax in EUR, country). `ForeignTax` type `\d{1,10}(\.\d{1,4})?`; `FTCountryID` is three digits | Normally `false`: under treaties such gains are taxed only in Slovenia (S16) |
| `HasLossTransfer` | »Prenos izgube po tretjem odstavku 97. člena ZDoh-2« | "DA" on lists for disposed shares that were acquired **before** receiving new shares in a capital increase from company funds, so that an unused loss can be carried forward (the only carry-forward that exists) | Normally `false` |
| `ForeignTransfer` | »Odsvojitev deleža, ki je bil v tujini pridobljen z zamenjavo deleža skladno z Direktivo 90/434/EGS ...« | "DA" if the disposed foreign security was acquired in an exchange under the EU Merger Directive and that exchange was not declared as a disposal at the time (deferral was used) | Normally `false` |
| `TaxDecreaseConformance` (nillable) | »Uveljavljanje oprostitve po 5. točki drugega odstavka 96. člena ZDoh-2« | Claiming the venture-capital-company exemption | `false` |
| `TaxDecreaseCooperative` (nillable) | »Odsvojitev deleža lastniški zadrugi ... ZLZD« | PLD only, from 2026 | not applicable |

> S6, point 11: »Zavezanec v popisnih listih, ki jih izpolnjuje za vrednostne papirje, odsvojene v tujini, označi polje »DA«, če je bil v tujini plačan davek na dobiček iz kapitala.«
> S6: »Zavezanec v popisnih listih, ki jih izpolnjuje za odsvojene vrednostne papirje, ki jih je pridobil pred pridobitvijo novih delnic pri povečanju osnovnega kapitala iz sredstev družbe, označi polje »DA« zaradi kasnejšega prenosa morebitne izgube v naslednja davčna leta.«
> S16, 1.11: »Dobički iz odsvojitve vrednostnih papirjev ... ki jih slovenski rezidenti dosegajo v tujini, so obdavčeni samo v državi rezidentstva prejemnika takšnega dohodka – torej v Sloveniji. V teh primerih se v tujini plačan davek ne upošteva kot odbitek. Vračilo tujega davka se lahko zahteva pri pristojnem organu v tujini.«
> (Such gains are taxed only in Slovenia; foreign tax paid is not credited and must be reclaimed abroad.)

Document-level tables related to these flags: `TaxBaseDecrease` (carried-forward loss under art. 97(3): decision number, decision date, tax office code/name, loss) and `TaxRelief` (offset against real-estate gains/losses: decision number/date, acquisition and disposal dates, loss, gain, assessed tax, `IsPrefilled`).

---

## 4. Cost-basis rules

### 4.1 FIFO and its scope

**Rule.** FIFO is mandatory, per kind of capital ("istovrstni kapital"), for the taxpayer as a whole. The statute gives only two exceptions (a separate record for a managed portfolio under a management contract; separate records per class of units of the same mutual fund). There is no exception per broker or per account, so FIFO runs **across all brokers and accounts**. **CONFIRMED** for the rule and the two exceptions; "across brokers" is an **INFERENCE** from the absence of any other exception.

> ZDoh-2, 103. člen: »(1) Zavezanec je dolžan voditi evidenco zalog istovrstnega kapitala iz 2. in 3. točke 93. člena tega zakona. Zaloge takega kapitala se vodijo po metodi zaporednih cen (FIFO). (2) Ne glede na prvi odstavek tega člena, lahko zavezanec vodi ločeno evidenco zalog istovrstnih vrednostnih papirjev, ki jih ima v gospodarjenju pri borznoposredniški družbi na podlagi pogodbe o gospodarjenju z vrednostnimi papirji. (3) ... lahko zavezanec vodi evidenco zalog investicijskih kuponov istega vzajemnega sklada ločeno po posameznih razredih kuponov.«

"Istovrstni" is not defined further. Same ISIN is the obvious identity; whether the same share traded on different exchanges under different tickers, or a share and its ADR, are "istovrstni" is **UNCLEAR** (the wash-sale guidance glosses the term as "identičen").

One statutory exception to FIFO, outside Doh-KDVP: buy-backs of own shares by the company outside an organised market are taxed as dividends, using LIFO (art. 90(4) point 6; S3 3.1).

### 4.2 Tax base and "normirani stroški"

**Rule (from 1 Jan 2020).** Tax base = value at disposal minus value at acquisition. If positive, it is reduced by standardised costs, capped at the lower of (a) 1 % of the purchase value plus 1 % of the disposal value, and (b) the positive difference itself. For a loss there are no standardised costs. **CONFIRMED.**

> ZDoh-2, 97. člen (1): »Davčna osnova od dobička iz kapitala je razlika med vrednostjo kapitala ob odsvojitvi in vrednostjo kapitala ob pridobitvi. Kadar je razlika ... pozitivna, je davčna osnova razlika, zmanjšana za normirane stroške, povezane s pridobitvijo in odsvojitvijo kapitala. Normirani stroški ... se priznajo največ v višini, ki ne sme preseči nižjega od: 1. seštevka 1% od nabavne vrednosti kapitala in 1% od vrednosti kapitala ob odsvojitvi, ali 2. pozitivne razlike med vrednostjo kapitala ob odsvojitvi in vrednostjo kapitala ob pridobitvi.«

Before 2020 the 1 % was added to the purchase value and deducted from the sale value in every case, so it also enlarged losses (S3, 4.2: »vrednost kapitala ob pridobitvi (velja do 31. 12. 2019) = nabavna vrednost kapitala + stroški (normirani stroški v višini 1 odstotka ...)«). The change was made by ZDoh-2V art. 13 and applies to tax years from 1 Jan 2020 (S20, art. 30). The year of **disposal** decides which rule applies. **CONFIRMED.**

**Who applies it.** The form has no field for costs other than F5; F4 and F9 are the per-unit purchase and disposal values taken from the trade confirmation. The standardised costs are therefore applied in the assessment (and by eDavki's informative "Izračun"), not by the taxpayer in the reported prices. **INFERENCE** (strong: no field exists, and S6 defines F4/F9 as the value shown in the contract or trade confirmation).

At what granularity the cap in point 2 is applied (per FIFO lot match, per sale row, per security, per year) is not stated. **UNCLEAR.**

### 4.3 Actual broker commissions

**Rule.** Actual commissions are not a recognised cost. Art. 98(7) is a closed list (real-estate investments, inheritance/gift tax and real-estate transfer tax, appraisal costs, later capital contributions of a partner), and art. 99(2) lists only real-estate items. The purchase value is "the value of the capital stated in the sale or other contract". So F4 and F9 should be the trade price **without** commissions. **CONFIRMED** for the closed list; the conclusion for commissions is an **INFERENCE**. FURS says so explicitly only for derivatives:

> ZDoh-2, 98. člen (2): »Za nabavno vrednost kapitala ... se šteje v prodajni ali drugi pogodbi navedena vrednost kapitala v času pridobitve.«
> S15, 11.3: »Stroški financiranja in stroški morebitnih provizij, ki jih je plačal zavezanec, ne zmanjšujejo davčne osnove, se pa posredno upoštevajo preko z zakonom določene višine 1% ...« (financing costs and commissions do not reduce the tax base; they are taken into account indirectly through the statutory 1 %).

### 4.4 Inherited and gifted securities

**Rule.** Purchase value = the value on which inheritance/gift tax was assessed; if no such tax was assessed, the comparable market price at the time of acquisition, proven by the taxpayer. Acquisition date follows art. 101 (for inheritance: finality of the inheritance decision; see S3 for details). Exception: when the donor used the art. 100 deferral for a gift to spouse or child, the recipient takes over the **donor's** acquisition date and purchase value. **CONFIRMED.**

> ZDoh-2, 98. člen (2): »Če je bil kapital pridobljen po 1. točki 95. člena tega zakona ali na podlagi darilne pogodbe, se za nabavno vrednost kapitala v času pridobitve šteje vrednost, od katere je bil odmerjen davek na dediščine in darila, če davek ni bil odmerjen, pa primerljiva tržna cena kapitala v času pridobitve, ki jo zavezanec dokazuje z ustreznimi dokazili.«
> ZDoh-2, 100. člen (5) point 1 and (6) point 1: »datum, ko je darovalec pridobil kapital« / »nabavna vrednost kapitala v času, ko je kapital pridobil darovalec«.

### 4.5 Securities acquired long ago

**Rule.** For securities acquired before 1 Jan 2003 the purchase value is the market value on 1 Jan 2006 (if no proof, book value on that date), unless the proven actual purchase value is higher. For investment coupons acquired before 1 Jan 2003: value on 1 Jan 2006. There is no special rule for securities bought between 2003 and 2006. **CONFIRMED** (art. 152). Since the exemption now starts after 15 years of holding, any lot acquired before 2003 is exempt anyway when sold in 2026, so these rules no longer matter for 2026 disposals. **INFERENCE** (arithmetic).

> ZDoh-2, 152. člen (4): »... se za nabavno vrednost vrednostnih papirjev in deležev iz 2. točke 93. člena tega zakona, ki so bili pridobljeni pred 1. januarjem 2003, šteje tržna vrednost na dan 1. januarja 2006, ki jo zavezanec dokazuje z ustreznimi dokazili, če teh dokazil ni, pa se upošteva knjigovodska vrednost na dan 1. januarja 2006. Če je dejanska nabavna vrednost ... višja ..., se upošteva dejanska nabavna vrednost.«

### 4.6 Other special purchase values (all CONFIRMED, S1 art. 98 and S6)

- New shares from a capital increase out of company funds: purchase value **zero** (art. 98(4)); acquisition date = date of the resolution on the increase (art. 101(6)).
- Shares acquired through an employer-granted right to buy/receive shares at a discount (art. 43(4)): comparable **market price on the day the right was exercised or the shares were acquired** (art. 98(3)).
- Shares received under the start-up regime of art. 45.b: value of the benefit on the day of acquisition, reduced by a possible negative difference (art. 98(10), from tax year 2025).
- Securities transferred from an INR to the trading account: the value used in computing INR income (art. 98(11)); acquisition date = date of transfer (art. 101(7)).
- Abandoned securities later re-acquired: purchase value zero (S3, Q&A 6.1 no. 1).
- Subscription rights (PSR) received free by existing shareholders: purchase value zero (S3, Q&A 6.1 no. 6).

---

## 5. Tax rate, holding period, losses

### 5.1 Rate schedule

**Current (disposals from 1 Jan 2022, so also 2026). CONFIRMED** (S1 art. 132, art. 96(1); S21).

| Holding period completed | Rate |
|---|---|
| under 5 years | 25 % |
| 5 years | 20 % |
| 10 years | 15 % |
| 15 years | exempt (0 %) |

> ZDoh-2, 132. člen: »(1) Od dohodka iz kapitala ... se dohodnina izračuna in plača ... po 25 % stopnji in se šteje kot dokončni davek. (2) Ne glede na prvi odstavek tega člena, se stopnja dohodnine od dobička iz kapitala znižuje vsakih pet let imetništva kapitala in znaša po dopolnjenih: 1. petih letih imetništva kapitala: 20%, 2. desetih letih imetništva kapitala: 15%.«
> ZDoh-2, 96. člen (1): »Dohodnine se ne plača od dobička iz kapitala, doseženega pri odsvojitvi kapitala po 15 letih imetništva.«

**History (CONFIRMED** by comparing consolidated versions NPB 28, 29, 30 on pisrs.si and S20/S21):

| Disposal in tax year | <5 y | ≥5 y | ≥10 y | ≥15 y | ≥20 y | Amending act |
|---|---|---|---|---|---|---|
| up to 2019 | 25 % | 15 % | 10 % | 5 % | 0 % | — |
| 2020 and 2021 | 27.5 % | 20 % | 15 % | 10 % | 0 % | ZDoh-2V (UL 66/19), art. 25; applies »za davčna leta, ki se začnejo od vključno 1. januarja 2020« (art. 30) |
| 2022 onward | 25 % | 20 % | 15 % | 0 % | 0 % | ZDoh-2Z (UL 39/22), art. 12 and 25; applies »za davčna leta, ki se začnejo od vključno 1. januarja 2022« |

The schedule in force in the **year of disposal** applies to the whole gain, whatever year the lot was bought. There are no grandfathering rules for older lots. **CONFIRMED** (the amending acts apply by tax year; S3 states »pri odsvojitvah, doseženih v letu 2022 ... po 15 letih imetništva. Za odsvojitve do vključno leta 2021 velja ... 20 let«).

For tax year 2022 only, taxpayers could opt to include capital income in the annual (progressive) tax base; this does not exist for 2023 onward (S3, Uvod). **CONFIRMED.**

The tax is final (»dokončni davek«) and is not included in the annual income tax return. **CONFIRMED.**

### 5.2 Counting the holding period

**Rule.** From the acquisition date (art. 101) to the disposal date (art. 102), per FIFO lot. The reduced rate applies "po dopolnjenih" (after completing) 5 / 10 years; exemption "po 15 letih imetništva". **CONFIRMED** for the principle. Whether a disposal exactly on the anniversary date already counts as "completed" is not stated. **UNCLEAR** (edge case; FURS computes it).

Special start dates (**CONFIRMED**): deferred gift to spouse/child = donor's acquisition date (art. 100(5)); deferred exchange in a qualifying reorganisation = date the exchanged shares were acquired; bonus shares = date of the resolution (art. 101(6)); INR transfer = transfer date (art. 101(7)). The wash-sale rule does not alter holding periods (S4, S24). A change of tax residence does not reset the acquisition date (S3, Q&A 6.1 no. 13).

When gains fall into different holding-period classes and there are losses, the yearly net positive base is split across the classes in proportion to each class's positive base:

> ZDoh-2, 97. člen (4): »... se dohodnina odmeri od skupne letne pozitivne davčne osnove, ki se razdeli med posamezna obdobja imetništva kapitala iz drugega odstavka 132. člena tega zakona upoštevaje sorazmerne deleže. Sorazmerni deleži se ugotovijo kot razmerje med pozitivno davčno osnovo posameznega obdobja imetništva kapitala in seštevkom pozitivnih davčnih osnov posameznih obdobij imetništva kapitala v davčnem letu.« **CONFIRMED.**

### 5.3 Losses

- Losses offset gains of the **same tax year** only, across **all** kinds of capital, including real estate, up to the amount of the positive base. **CONFIRMED.**

> ZDoh-2, 97. člen (2): »Kadar je razlika ... negativna (izguba), se lahko v letu, za katero se odmerja dohodnina, za navedeno izgubo zmanjšuje pozitivna davčna osnova za dobiček iz kapitala po tem poglavju, vendar ne več, kot znaša pozitivna davčna osnova.«
> S3, Q&A 6.1 no. 4: »... se lahko v letu, za katerega se odmerja dohodnina, med seboj pobotajo vsi dobički in izgube, doseženi z odsvojitvijo vseh vrst kapitala (nepremičnim, vrednostnih papirjev in deležev ... ter investicijskih kuponov). Prenos neizkoriščenih izgub v naslednja davčna obdobja ni mogoč.«

- No carry-forward, with a single exception: the unused loss from disposing of shares acquired before receiving new shares in a capital increase out of company funds (art. 97(3)); flagged with `HasLossTransfer`, used via `TaxBaseDecrease`. **CONFIRMED.**
- Offsetting against real-estate gains/losses is claimed in this same return (table 6, XML `TaxRelief`) (S2 art. 326(5); S6 point 7). **CONFIRMED.**
- Losses on exempt disposals (15+ years, debt securities, etc.) do not reduce the base (art. 96(3)). **CONFIRMED.**
- Wash-sale losses do not reduce the base (3.6).
- Losses on derivatives (D-IFI, a different tax under ZDDOIFI) are not capital losses under ZDoh-2 chapter III.6.3; nothing allows cross-offsetting. **INFERENCE.**

---

## 6. Currency conversion

**Rule.** Purchase value is converted to EUR at the rate published by Banka Slovenije valid on the **day of acquisition**; disposal value at the rate valid on the **day of disposal**. **CONFIRMED.**

> ZDoh-2, 98. člen (9): »Nabavna vrednost in stroški v tuji valuti ... se preračunajo v eure po tečaju, ki ga objavlja Banka Slovenije. Preračun se opravi po tečaju, ki velja na dan pridobitve kapitala oziroma na dan nastanka stroškov.«
> ZDoh-2, 99. člen (3): »Vrednost kapitala ob odsvojitvi ... v tuji valuti se preračunajo v eure po tečaju, ki ga objavlja Banka Slovenija. Preračun se opravi po tečaju, ki velja na dan odsvojitve kapitala oziroma na dan nastanka stroškov.«
> S6 repeats both sentences for columns 4 and 9.

Which Banka Slovenije rate: Banka Slovenije publishes the ECB reference rates as its exchange-rate list (»Banka Slovenije's exchange rates – ECB reference rates«); a single rate per currency, quoted as foreign-currency units per 1 EUR (so EUR = amount / rate). **CONFIRMED** (S23). ZDavP-2 separately says, for another context (international recovery assistance), »Za preračun valut se uporabi referenčni tečaj Evropske centralne banke, objavljen na spletni strani Banke Slovenije« (S2).

Trade date or settlement date: "dan pridobitve / dan odsvojitve" is defined by art. 101/102 as the date the contract is concluded, i.e. the trade date (section 7). **INFERENCE** from CONFIRMED statute.

No rate on that day: Banka Slovenije publishes »soon after 16:15 on every TARGET working day« (S23), so weekends and TARGET holidays have no new list. Neither ZDoh-2 nor FURS says which rate "applies" on such a day. **UNCLEAR.** The Banka Slovenije page offers »Display the exchange rates valid on date«, which suggests the last published list remains valid until the next one. Stock exchanges are occasionally open on TARGET holidays (e.g. US markets on 1 May or 26 December), so this case does occur. The existing project (X1) says it converts "po tečaju Banke Slovenije na dan posla" without documenting a fallback.

Also unsettled: the trade-date rate is published after 16:15 CET that day, i.e. it is the same-day rate rather than the previous day's. The statute says the rate "valid on the day", and the FURS worked example in S15 uses »Referenčni tečaj na dan odsvojitve« (reference rate on the day of disposal). **CONFIRMED** that the same-day rate is intended.

Currencies not covered by the ECB reference list: Banka Slovenije has a separate monthly list (»Currencies not published as ECB reference rates«). How to use it for a daily conversion is **UNCLEAR**.

---

## 7. Trade date vs settlement date

**Rule.** Acquisition and disposal are dated by the conclusion of the contract or other legal transaction. For exchange trades that is the trade (execution) date, not the settlement date. The tax year is the year in which the disposal date falls. **CONFIRMED** for the statutory wording; that "contract date = trade date" for broker trades is an **INFERENCE** (FURS never uses the words "trade date"/"settlement date").

> ZDoh-2, 101. člen (1): »Za čas pridobitve kapitala se šteje datum sklenitve pogodbe ali drugega pravnega posla oziroma datum pravnomočnosti sodne odločbe ali dokončnosti odločbe upravnega organa, na podlagi katerih je fizična oseba pridobila kapital. V drugih primerih pridobitve se za čas pridobitve kapitala šteje datum, ki je razviden iz drugih dokazil.«
> ZDoh-2, 102. člen: »Za čas odsvojitve kapitala se šteje datum sklenitve pogodbe ali drugega pravnega posla ... V drugih primerih odsvojitve se za čas odsvojitve kapitala šteje datum, ki je razviden iz drugih dokazil.«
> ZDoh-2, 104. člen: »V dohodek, dosežen kot dobiček iz kapitala, se vštevajo v davčnem letu doseženi dobički iz kapitala ali realizirane izgube iz kapitala. Šteje se, da je dobiček dosežen ali izguba realizirana v času odsvojitve kapitala.«
> S6: column 6 date is »razviden iz prodajne ali druge pogodbe oziroma iz drugih dokazil«; quantities are »razvidna iz obračuna o opravljenem poslu« (from the trade confirmation).

Consequence: a sale executed on 30 or 31 December 2026 that settles in January 2027 belongs to tax year 2026. **INFERENCE.**

Counter-indication worth knowing: in one specific case (shares of Vzajemna, S3 Q&A 19d) FURS took the date the shares arrived on the securities account as the acquisition date, citing case law. That concerned a non-contractual allotment, not a market trade.

Time zones (a US trade late in the evening CET falls on the next calendar day in Slovenia): not addressed anywhere. **UNCLEAR.**

---

## 8. Corporate actions

What the statute says is not a disposal (art. 95), all **CONFIRMED**:

> 95. člen: »5. zamenjava vrednostnih papirjev z istovrstnimi papirji istega izdajatelja, pri kateri se ne spreminjajo razmerja med družbeniki in kapital izdajatelja ter ni denarnega toka; 6. razdelitev delnic istega izdajatelja na delnice ali združitev delnic istega izdajatelja v delnice, ki se opravi pri nespremenjenem osnovnem kapitalu izdajatelja, razen morebitnih denarnih izplačil; za delnico po tej točki se šteje tudi začasnica; 7. zamenjava prednostnih delnic z navadnimi delnicami istega izdajatelja; morebitna denarna izplačila ob zamenjavi se štejejo za delno odsvojitev; 8. zmanjšanje deleža v okviru zmanjšanja osnovnega kapitala, ki je namenjeno kritju prenesene izgube ... ali umiku delnic ...«

| Event | Rule | Confidence | Reporting on Doh-KDVP |
|---|---|---|---|
| Forward split | Not a disposal (art. 95 point 6) | CONFIRMED | Nothing in the year of the split. How to show split-adjusted lots when later sold is not described by FURS. Practice is to restate the original purchase rows (quantity × ratio, unit price ÷ ratio, original dates). **UNCLEAR** officially |
| Reverse split | Not a disposal (art. 95 point 6), »razen morebitnih denarnih izplačil«: cash paid for fractions is outside the exclusion, i.e. a disposal of that fraction | CONFIRMED for the rule; mechanics UNCLEAR | Cash-in-lieu: sale row for the fractional quantity (INFERENCE) |
| Bonus shares from a capital increase out of company funds | New shares: purchase value 0, acquisition date = date of the resolution, code D (art. 98(4), 101(6); S3 Q&A 2 and 4) | CONFIRMED | Purchase row, F2 = D, F4 = 0 |
| "Stock dividend" of a foreign company | Art. 90(3) taxes »razdelitev v obliki delnic« (a distribution in the form of shares) as a **dividend** (Doh-Div). Whether a given foreign stock dividend is that, or a capital increase out of company funds (code D, cost 0), is not addressed by FURS. If taxed as a dividend, the purchase value of the new shares is not stated either (art. 152(5) gives nominal value only for 2005/2006 cases) | UNCLEAR | — |
| Spin-off | Not specifically addressed for foreign companies. Candidates: (a) division/"oddelitev" = »zamenjava kapitala (tudi v primeru združitev in delitev gospodarskih družb)«, a taxable disposal unless art. 100 deferral; (b) dividend in kind under art. 90. Cost allocation between parent and spun-off shares is not regulated | UNCLEAR | — |
| Merger / acquisition for cash | Sale; taxable disposal (art. 94). Squeeze-out compensation and court-awarded top-ups (with interest) are capital gains too (S3 Q&A 6.1 no. 5) | CONFIRMED | Sale row at cash per share |
| Merger for stock | »zamenjava kapitala« = taxable disposal at the value of what is received (art. 94, 99(1) comparable market price). Deferral under art. 100(2) point 2 exists only for exchanges, mergers and divisions as defined in the Corporate Income Tax Act (ZDDPO-2, implementing the EU Merger Directive) and requires the **company** to notify FURS under ZDavP-2 art. 380/381 (S5). For a US or other non-EU merger that will not have happened, so it is a taxable disposal; new shares get a new acquisition date and market value, code E | Rule CONFIRMED; application to non-EU deals INFERENCE | Sale row for old shares; in the new security's list a purchase row with F2 = E |
| Mixed cash + stock | No specific rule; by art. 94 the whole exchange is a disposal | INFERENCE | — |
| Ticker / ISIN / CUSIP change without economic change | No disposal (same security; cf. art. 95 point 5) | INFERENCE | Keep original lots under the new identifier |
| Rights issue: receiving and selling rights | Rights (PSR) are equity securities; receiving them is not taxable; purchase value is zero; selling them is a taxable disposal (S3 Q&A 6.1 no. 6) | CONFIRMED | Own list for the right; purchase F4 = 0; sale row |
| Rights issue: exercising rights | New shares paid by the holder: code C. Their date and whether the right's cost carries over are not stated | UNCLEAR beyond the code | — |
| Rights lapsing worthless | Not addressed | UNCLEAR | — |
| Delisting | No disposal by itself | INFERENCE | — |
| Bankruptcy / liquidation / company ceases to exist | Disposal = payout of the ownership share on termination (art. 94). Date = date of the resolution on termination; FURS reads this for liquidation as the court decision on deletion from the register (S3 Q&A 6.1 no. 11). Value at disposal = payout (possibly zero) | CONFIRMED for domestic law; mapping to a foreign bankruptcy and to the broker's "worthless security removal" entry is UNCLEAR | Sale row with F9 = payout per share |
| Abandonment of worthless securities ("opustitev") | **Not** a disposal; no gain or loss is established and no return is filed (S3 Q&A 6.1 no. 1) | CONFIRMED | Nothing. The loss is not usable |
| Tender offer | Sale; taxable disposal. But a buy-back by the **issuing company itself outside an organised market** is a dividend (art. 90(4) point 6), not a capital disposal; buy-backs on an organised market are capital disposals | CONFIRMED | Sale row (unless the dividend case) |
| Return of capital / capital reduction with payout | »izplačilo lastniškega deleža v primeru zmanjšanja lastniškega kapitala« is a disposal (art. 94). With unchanged share count it goes on the separate **PLVPZOK** list (purchase rows; then date, % of capital reduction, amount paid out), and later sales of those shares use F11 (reduced unit cost = cost − cost × %). The list needs the resolution number and date. Whether a foreign broker's "return of capital" distribution is such a reduction or a dividend is not addressed | Rule CONFIRMED (S6 points 11 and 16); mapping from broker data UNCLEAR | PLVPZOK |
| Capital reduction to cover losses, or cancellation of shares | Not a disposal (art. 95 point 8) | CONFIRMED | Nothing |
| Conversion of share classes | Preferred to ordinary of the same issuer: not a disposal; cash paid on conversion is a partial disposal (art. 95 point 7). Other same-issuer like-for-like exchanges without change in holders' proportions, issuer's capital or cash flow: not a disposal (point 5) | CONFIRMED | Nothing; keep lots |
| ADR fees, custody fees | Not on the closed list of costs (art. 98(7), 99(2)), so not deductible | INFERENCE | Not reported |

> S6, point 16 (PLVPZOK): »Popisni list se izpolnjuje za tiste vrednostne papirje, katerih količina je ostala nespremenjena, zmanjšala se je pa njihova vrednost zaradi zmanjšanja osnovnega kapitala gospodarke družbe, kar se po Zakonu o dohodnini šteje za odsvojitev ...«

PLVPZOK XML fields (S9, S10): `Purchase/F1` date, `F2` code, `F3` quantity (`typeDecimalPos12_8`), `F4` unit purchase value; `Sale/F5` date of disposal, `Sale/F6` % reduction of share capital (`typePercent_4`: `\d{1,3}(\.\d{1,4})?`, 0–100), `Sale/F7` amount paid out (`typeDecimalPos14_8`). Paper columns are numbered 1, 2, 3, 4, 6, 7, 8.

---

## 9. Transfers, gifts, inheritance, employee plans

**Transfers between brokers or between the taxpayer's own accounts.** Not listed as a disposal in art. 94, and there is no change of owner and no payment. FURS's reasoning on abandonment confirms that "odsvojitev" means two-sided transactions where another person acquires the capital and/or the holder is paid (S3 Q&A 6.1 no. 1: »V opredelitvi odsvojitve so tako vsebovani primeri dvostranskih poslov, pri katerih odsvojeni kapital pridobi druga oseba in/ali pri katerih odsvojitelj za odsvojeni kapital prejme določeno plačilo.«). So an own-account transfer is not a disposal; lots keep their dates and costs, and FIFO continues across accounts (4.1). **INFERENCE** (no FURS sentence says "transfer between brokers").

**Gifts given.** A gift is a taxable disposal for the **donor**, at comparable market price (art. 94; art. 99(1)). **CONFIRMED.**

> S5: »V primeru, da davčni zavezanec, ki podari kapital svojemu zakoncu ali otroku, ne uveljavlja odloga, se podaritev kapitala pri davčnemu zavezancu (darovalcu) ne more šteti za neobdavčljivo odsvojitev kapitala.«

**Deferral for gifts to spouse or child (art. 100).** Optional. The donor files the form »Priglasitev uveljavljanja odloga ugotavljanja davčne obveznosti pri podaritvi kapitala zavezančevemu zakoncu ali otroku« **instead of** Doh-KDVP for that disposal, by the Doh-KDVP deadline (28 February); FURS decides within 15 days. "Child" = own child, adopted child, stepchild; "spouse" includes a long-term cohabiting partner. The recipient then takes the donor's acquisition date and purchase value. Since Supreme Court judgments X Ips 3/2024 and X Ips 18/2025 the deferral can also be claimed late through self-disclosure or by amending a timely return before the assessment decision. **CONFIRMED** (S1 art. 100; S2 art. 331; S5; warning text on the form S7).

**Inheritance.** Transfer from the deceased to the heir is not a disposal (art. 95 point 1). The heir's purchase value is the value on which inheritance tax was assessed, otherwise market price at acquisition (4.4); code F. **CONFIRMED.**

**Employee share plans (RSU / ESPP / options).** The benefit is employment income, measured on the day the right is exercised or the shares are acquired (art. 43(4)). On a later sale the purchase value is the comparable market price on that day (art. 98(3)). **CONFIRMED.**

> ZDoh-2, 98. člen (3): »Kadar zavezanec pridobi delnice ali drug kapital na način, določen v četrtem odstavku 43. člena tega zakona, se za nabavno vrednost delnice ali drugega kapitala šteje primerljiva tržna cena delnice ali drugega kapitala na dan, ko je bila pravica izvršena oziroma na dan, ko je zavezanec pridobil delnice ali drug kapital.«
> S6: »če delodajalec delojemalcu zagotovi pravico do nakupa oziroma pridobitve delnic po znižani vrednosti, velja za nabavno vrednost delnice primerljiva tržna cena delnice na dan, ko je zavezanec pridobil delnice;«

Note the wording is "market price on the acquisition day", not "the amount taxed as employment income"; the two coincide when the full discount was taxed. Which F2 code to use (B, H) is not stated. **UNCLEAR.** Sale of the employee option itself is employment income, not a capital gain and not D-IFI (art. 32 point 1; S15 5.0). Shares under the worker profit-sharing act ZUDDob-1 (applies from 11 Mar 2026): purchase value = value on the day received (S3 Q&A 6.1 no. 18).

---

## 10. Options exercised or assigned into shares

Nothing found in FURS guidance. S15 covers buying and selling/closing/expiry of options (taxed under ZDDOIFI, D-IFI) with examples, but has no example of physical exercise or assignment, and S3/S6 do not mention options at all. **UNCLEAR.**

What the statute gives:

- Share purchase value = »v prodajni ali drugi pogodbi navedena vrednost kapitala« (art. 98(2)), which for an exercised option points to the strike price; the list of add-on costs (art. 98(7)) is closed and does not include an option premium.
- Disposal value = contract value, with a fallback to comparable market price if the contract value »ne ustreza vrednosti kapitala, ki bi se dala doseči v prostem prometu« (art. 99(1)).
- Whether the premium is then handled separately on D-IFI as a disposal of the derivative, and at what value, is not stated.
- Buying a call or writing a put on a share is "pridobi pravico do nakupa ali obveznost nakupa istovrstnega kapitala" for the wash-sale rule (art. 97(5) point 1).

---

## 11. Filing

**Deadline. CONFIRMED.** 28 February of the current year for the previous year (S2 art. 326(1); S6; S8). For tax year 2026 that is 28 February 2027, which is a Sunday. For 2025 returns, where 28 February 2026 was a Saturday, FURS's public call set the deadline at Monday 2 March 2026 (S13: »Rok za vložitev napovedi je 2. 3. 2026«). By the same practice the 2026 deadline should be **Monday 1 March 2027**; the 2027 public call (to be published at least 30 days before the deadline, S2 art. 61(3)) will state it. **INFERENCE** for the 2027 date.

FURS issues the assessment decision by 30 April (S2 art. 330(2)). **CONFIRMED.**

**Who must file. CONFIRMED.**

> S13: »Davčni zavezanec rezident, ki je v letu 2025 odsvojil vrednostne papirje in druge deleže ter investicijske kupone, mora vložiti napoved ...«

- Also when there are **only losses**: »Davčni zavezanec je dolžan vložiti napoved ... ne glede na to ali s trgovanjem realizira dobiček ali izgubo.« (S3 Q&A 6.1 no. 14.) And also when gain is exactly zero (S3 Q&A 6.2 no. 18a).
- **Not** for disposals of debt securities, nor for capital disposed of after 15 years of holding (S6 Uvod; S8). A popisni list is completed only for securities »odsvojeni pred potekom petnajstih let od dneva, ko so bili pridobljeni«. With FIFO lots of mixed age, which lots of a sale are over 15 years must be worked out per lot; how to present a sale that consumes both exempt and taxable lots is **UNCLEAR**.
- Not for abandonment (S3 Q&A 1), nor where the art. 100 deferral form is filed instead (S7).
- Non-residents: within 15 days of disposal, or by 28 February if they declare all disposals of the year; in most cases they are not liable at all (S3 Q&A 6.1 no. 15).

**Mandatory e-filing.** If the taxpayer made more than ten transactions (acquisitions in previous years plus taxable disposals in the previous year), the return must be filed electronically. **CONFIRMED** (S2 art. 326(7); S6; S13).

> ZDavP-2, 326. člen (7): »Davčni zavezanec napoved ... vloži v elektronski obliki, če je v zvezi s tem kapitalom opravil več kot deset transakcij – pridobitev v preteklih letih in obdavčljivih odsvojitev v preteklem letu.«

Since February 2023 only a taxpayer enrolled in **eVročanje** can file Doh-KDVP through eDavki; otherwise eDavki first routes them to the form "eVrocanje-POS" (S14). **CONFIRMED.**

**Status of the return (paper form point 1, "Oznaka statusa napovedi"). CONFIRMED** (S6 point 2, S7):

| Value | Meaning | Legal basis |
|---|---|---|
| (empty) | First, timely return | — |
| 1 | Filing after the deadline with justified reasons | ZDavP-2 art. 62 |
| 2 | Self-disclosure (samoprijava), possible until service of the assessment decision or start of an inspection / offence / criminal procedure; interest of 3 % per year; cannot be repeated for the same liability | ZDavP-2 art. 63 |
| 3 | Correction of an already filed return before the assessment decision is served | ZDavP-2 art. 64 |

**`DocumentWorkflowID` values: UNCLEAR.** The XSD only says »Vrsta dokumenta – šifra«, type `edp:DocumentIDType` = string of max length 1, with no enumeration. The transform S10 prints the raw value. No official document lists the allowed letters or how they map to the paper statuses 1/2/3. The only evidence is SECONDARY: the existing project writes `O` for a normal return and `I` for a trial run, and its README says of the eDavki "new document" screen: »Vrsta dokumenta naj bo **O**. Če si za preteklo leto že oddal obrazec, pa želiš le testno narediti izračun davka za tekoče leto, izberi **I**.« (X1). FURS's broker-reporting guidance mentions »Vrsta dokumenta (na voljo samo O- original)« for a different form (S18), which confirms that "O" means original in eDavki generally. The letters for self-disclosure, late filing and correction, and the exact meaning of "I", need to be read off the eDavki form.

**Period fields. CONFIRMED** (S9, S10): `Year` (four-digit int), `PeriodStart` and `PeriodEnd` (dates »znotraj leta zgoraj«, within that year). For a resident's annual return: 1 January to 31 December. The transform chooses the code-list legend from the year in `PeriodEnd` (≥ 2026, = 2025, earlier), so `PeriodEnd` must lie in 2026 for 2026 code lists.

**Schema version. CONFIRMED** (S11): Doh-KDVP version 9, namespace `http://edavki.durs.si/Documents/Schemas/Doh_KDVP_9.xsd`, valid from 1 Jan 2014 for business periods from 1 Jan 2013 with no end date; "Uvoz" (import) = yes, "VD" (large document) = yes, SOAP = no; filer type FO. Versions 7 and 8 cover 2010–2012.

**How import works. CONFIRMED** (S12):

> »V spletne obrazce lahko uvozite podatke iz datoteke zapisane v XML obliki. Ko so podatki v spletnem obrazcu, jih lahko spreminjate. Oddajo obrazca opravite po običajnem postopku vlaganja dokumenta. ... XML struktura podatkov za uvoz v obrazec je predpisana z XML shemo ki služi osnovnemu preverjenju strukture podatkov.«
> (XML data can be imported into the web form, edited there, and then submitted in the normal way; the XSD is used for basic structural validation.)

Practitioner steps (X1, SECONDARY): menu Dokumenti > Uvoz with the whole XML file; or New document > Doh-KDVP > choose period and "Vrsta dokumenta" > "Nov prazen dokument" > "Uvoz popisnih listov"; then open each list and press "Izračun". eDavki only accepts lists for the **previous** year, not the current one (X1).

A sandbox exists: »Testno okolje ... http://beta.edavki.durs.si/ (t.i. Peskovnik)« (developer page, https://edavki.durs.si/EdavkiPortal/OpenPortal/CommonPages/Opdynp/PageB.aspx?category=razvijalci). **CONFIRMED.**

**Common import validation errors.** No official list exists for Doh-KDVP (FURS publishes an error list only for the broker form KP-KDVP). **UNCLEAR.** What can be said from the XSD (S9), which is what import validates against:

- Element order inside every `xs:sequence` is fixed (e.g. in `KDVP`: `DocumentWorkflowID, DocumentWorkflowName, Year, PeriodStart, PeriodEnd, IsResident, CountryOfResidenceID, CountryOfResidenceName, TelephoneNumber, SecurityCount, SecurityShortCount, SecurityWithContractCount, SecurityWithContractShortCount, ShareCount, SecurityCapitalReductionCount, RemissionState, RemissionArticle, ResConfirmationInstitution, ResConfirmationDate, Email`).
- `SecurityCount`, `SecurityShortCount`, `SecurityWithContractCount`, `SecurityWithContractShortCount`, `ShareCount` have no `minOccurs="0"`, so they are **required** elements (int ≥ 0).
- `InventoryListType` and `Row/ID` are required; `IsFond` is required inside each securities list (no `minOccurs="0"`).
- Decimal patterns reject a sign, exponent, thousands separator, comma, more than 8 (or 4, or 2) decimals, and a bare leading dot.
- Length limits: ISIN 12, Code 10, Name 100, `StockExchangeName` 30, attachment document name 70.
- Country codes are three digits; taxpayer tax number is eight digits.
- Within a row, `Purchase` or `Sale` must come before `F8`.

---

## 12. FURS guidance specific to foreign brokers / Interactive Brokers

**CONFIRMED** (S3, Q&A 6.1 no. 12, which names eToro and Interactive Brokers):

> »Vprašanje 12: Ali je davčni zavezanec-rezident RS, ki doseže dohodek iz kapitala z virom v tujini (npr. odsvojitev vrednostnih papirjev preko tujih trgovalnih platform, kot so eToro, Interactive Brokers, …), dolžan vložiti napoved ..., plačati dohodnino v RS in predložiti dokazila o pridobitvah in odsvojitvah kapitala ...? Da. Davčni zavezanec-rezident RS je obdavčen skladno z načelom svetovnega dohodka. ... Davčni zavezanec je dolžan davčnemu organu dati resnične, pravilne in popolne podatke ... in hkrati mora za svoje trditve v davčnem postopku predložiti ustrezna dokazila. Razna obvestila tujih trgovalnih platform (npr. obvestilo eToro: Please be adviced that your country of residence is not eligible for tax report) ne vzdržijo ... V kolikor je davčni zavezanec-rezident RS plačal davek v tujini in v RS uveljavlja odbitek za ustrezni znesek plačanega davka v tujini, se mu ob predpostavki izpolnjevanja zakonskih pogojev, davčna obveznost v RS sorazmerno zniža.«
> (Yes: a resident trading through foreign platforms such as eToro or Interactive Brokers must file, pay tax in Slovenia and provide evidence of acquisitions and disposals; worldwide-income principle; platform notices do not excuse; foreign tax paid can be credited if the legal conditions are met.)

Other points relevant to a foreign broker (**CONFIRMED** unless noted):

- A foreign broker is not a reporting entity under ZDavP-2 art. 339 (that covers legal persons resident in Slovenia or with a Slovenian branch), so there is no prefill; the taxpayer supplies all rows. **INFERENCE** from art. 339(1).
- Interest paid by »Interacitve Broker Central Europe Zrt. ... Interacitve Brokers Ireland Limited« is taxed at 25 % and declared on Doh-Obr; the EUR 1,000 bank-deposit exemption does not apply (S3 Q&A 6.2 no. 24). Not a Doh-KDVP item, but shows FURS knows the IBKR entities.
- Foreign tax on capital gains: per S16 normally none is creditable (gains taxable only in Slovenia under treaties), so `HasForeignTax` stays false.
- Evidence (broker statements) can be attached; the form has a "Priloge" list (XML `Attachment/Document`, max 70 chars each). Proof must be provided on request (S3 Q&A 12).

---

## 13. Complete field-by-field reference of `Doh_KDVP_9.xsd`

Namespace: `http://edavki.durs.si/Documents/Schemas/Doh_KDVP_9.xsd`, `elementFormDefault="qualified"`. Imports `http://edavki.durs.si/Documents/Schemas/EDP-Common-1.xsd` (prefix `edp`).

### 13.1 Document structure

```
Envelope
├─ edp:Header                      (required)
│   ├─ taxpayer (required)         choice taxNumber | vatNumber, then taxpayerType, name, address1, address2,
│   │                              city, postNumber, postName, municipalityName, birthDate, maticnaStevilka,
│   │                              invalidskoPodjetje, resident, activityCode, activityName, countryID, countryName
│   ├─ responseTo                  (0..1)
│   ├─ Workflow                    (0..1)  DocumentWorkflowID, DocumentWorkflowName
│   ├─ CustodianInfo               (0..1)  name, address1, address2, city, CustodianNotes, CustodianSubmitDate
│   └─ domain                      (0..1)
├─ edp:AttachmentList              (0..1)  ExternalAttachment* (attachmentId, type, filename, mimetype, hash@type, description)
├─ edp:Signatures                  (required; content is an optional choice, so it may be empty)
└─ body                            (required)
    ├─ edp:bodyContent             (required, empty element)
    ├─ Doh_KDVP                    (required)
    │   ├─ KDVP                    (required, exactly 1)
    │   ├─ TaxRelief               (0..n)
    │   ├─ TaxBaseDecrease         (0..n)
    │   ├─ Attachment              (0..n)
    │   └─ KDVPItem                (0..n)
    └─ AttachmentHash              (0..1)  Hash
```

`edp:Header/taxpayer` types: `taxNumber` = positive integer matching `[0-9]{8}`; `vatNumber` = `[A-Z][A-Z].+`; `taxpayerType` enumeration `FO` (fizična oseba), `PO` (pravna oseba), `SP` (fizična oseba z dejavnostjo); `postNumber` max 12 chars; `birthDate` `xs:date`; `resident` boolean; the rest `xs:string`. All children of `taxpayer` are optional.

### 13.2 `KDVP` (header of the return), in schema order

| Element | Type | Occurs | Meaning |
|---|---|---|---|
| `DocumentWorkflowID` | `edp:DocumentIDType` (string, maxLength 1) | 0..1 | Vrsta dokumenta – šifra (see section 11) |
| `DocumentWorkflowName` | string | 0..1 | Vrsta dokumenta – naziv |
| `Year` | `typeYear` (int, pattern `[1-9][0-9]{3}`) | 0..1 | Leto napovedi |
| `PeriodStart` | date | 0..1 | Začetek obdobja napovedi (within `Year`) |
| `PeriodEnd` | date | 0..1 | Konec obdobja napovedi (within `Year`) |
| `IsResident` | boolean | 0..1 | Zavezanec je rezident Republike Slovenije |
| `CountryOfResidenceID` | `typeCountryCode` (`[0-9]{3}`) | 0..1 | Koda države rezidentstva |
| `CountryOfResidenceName` | `typeCountryName` (max 40) | 0..1 | Naziv države rezidentstva |
| `TelephoneNumber` | string | 0..1 | Telefonska številka |
| `SecurityCount` | `typeCounter` (int ≥ 0), default 0 | **1** | Number of PLVP lists |
| `SecurityShortCount` | `typeCounter`, default 0 | **1** | Number of PLVPSHORT lists |
| `SecurityWithContractCount` | `typeCounter`, default 0 | **1** | Number of PLVPGB lists |
| `SecurityWithContractShortCount` | `typeCounter`, default 0 | **1** | Number of PLVPGBSHORT lists |
| `ShareCount` | `typeCounter`, default 0 | **1** | Number of PLD lists |
| `SecurityCapitalReductionCount` | `typeCounter`, default 0 | 0..1 | Number of PLVPZOK lists |
| `RemissionState` | `typeRemission` (string max 4) | 0..1 | Treaty relief (non-residents): paragraph |
| `RemissionArticle` | `typeRemission` (max 4) | 0..1 | Treaty relief: article |
| `ResConfirmationInstitution` | `typeInstitutionName` (max 100) | 0..1 | Authority that issued the residence certificate |
| `ResConfirmationDate` | date | 0..1 | Date of the residence certificate |
| `Email` | string | 0..1 | E-mail (the XSD documentation string wrongly says "Telefonska številka") |

### 13.3 `TaxRelief` (0..n): offset with real-estate gains/losses (paper table 6)

`OrderNumber` (`typeOrderNumber`, max 50; decision number), `OrderDate` (date), `AcquirementDate` (date), `ExpropriationDate` (date), `Loss` (`typeDecimalPos14_2`: `\d{1,12}(\.\d{1,2})?`), `Profit` (same), `IncomeTax` (same), `IsPrefilled` (boolean). All 0..1.

### 13.4 `TaxBaseDecrease` (0..n): carried-forward loss under art. 97(3) (paper table 5)

`OrderNumber` (max 50), `OrderDate` (date), `TaxOfficeID` (`typeTaxOfficeCode`, `[0-9]{2}`), `TaxOfficeName` (max 40), `Loss` (`typeDecimalPos14_2`). All 0..1.

### 13.5 `Attachment` (0..n)

`Document` (`typeDocumentName`, max 70), 0..1. A plain list of attachment names (paper point 10).

### 13.6 `KDVPItem` (0..n): one popisni list each, in schema order

| Element | Type | Occurs | Meaning |
|---|---|---|---|
| `ItemID` | `typeRunningNumber` (int ≥ 0) | 0..1 | ID popisnega lista |
| `InventoryListType` | `typeInventory` | **1** | `PLVP`, `PLVPSHORT`, `PLVPGB`, `PLVPGBSHORT`, `PLD`, `PLVPZOK` |
| `Name` | `typeNaziv` (max 100) | 0..1 | Naziv popisnega lista. Used by eDavki as the label of the list and in the foreign-tax table |
| `HasForeignTax` | boolean | 0..1 | Davek plačan v tujini |
| `ForeignTax` | `typeDecimalPos14_4` (`\d{1,10}(\.\d{1,4})?`) | 0..1 | Tuji davek (EUR) |
| `FTCountryID` | `typeCountryCode` (`[0-9]{3}`) | 0..1 | Country where foreign tax was paid (code) |
| `FTCountryName` | `typeCountryName` (max 40) | 0..1 | ... (name) |
| `HasLossTransfer` | boolean | 0..1 | Prenos izgube po tretjem odstavku 97. člena ZDoh-2 |
| `ForeignTransfer` | boolean | 0..1 | Disposal of a stake acquired abroad by exchange under Directive 90/434/EEC |
| `TaxDecreaseConformance` | boolean, nillable | 0..1 | Claiming the exemption of art. 96(2) point 5 |
| `TaxDecreaseCooperative` | boolean, nillable | 0..1 | Disposal to an employee-ownership cooperative (ZLZD) |
| one of: `Securities` \| `SecuritiesShort` \| `Shares` \| `SecuritiesWithContract` \| `SecuritiesWithContractShort` \| `SecuritiesCapitalReduction` | element refs, each `minOccurs="0"` inside an `xs:choice` | at most one | The list body. The schema does not tie the chosen element to `InventoryListType` |

### 13.7 `Securities` (PLVP)

Header, in order: `ISIN` (`typeISIN`, max 12, 0..1), `Code` (`typeKDVPItemCode`, max 10, 0..1), `Name` (`typeNaziv`, max 100, 0..1), `IsFond` (boolean, default false, **required**), `Resolution` (`typeResolution`, max 100, 0..1), `ResolutionDate` (date, 0..1), `Row` (0..n).

`Row`: `ID` (int ≥ 0, **required**); then exactly one of `Purchase` or `Sale`; then `F8` (`typeDecimalNeg12_8`, 0..1).

`Purchase` (all 0..1, in order): `F1` date; `F2` `typeGainType`; `F3` `typeDecimalPos12_8`; `F4` `typeDecimalPos14_8`; `F5` `typeDecimalPos14_4`; `F11` `typeDecimalPos14_8`.

`Sale` (all 0..1, in order): `F6` date; `F7` `typeDecimalPos12_8`; `F9` `typeDecimalPos14_8`; `F10` boolean.

Meanings: section 3.1.

### 13.8 `SecuritiesShort` (PLVPSHORT)

Header: `ISIN`, `Code`, `Name`, `IsFond` (required) and `Row*`. No `Resolution` fields.

`Row`: `ID` (required); `Purchase` (`F1` date, `F2` `typeGainType`, `F3` `typeDecimalPos12_8`, `F4` `typeDecimalPos14_8`, `F5` `typeDecimalPos14_4`) or `Sale` (`F6` date, `F7` `typeDecimalPos12_8`, `F9` `typeDecimalPos14_8`); then `F8` (`typeDecimalNeg12_8`). No `F10`, no `F11`. Meanings and paper column mapping: section 3.2. `F2` uses the short code list A–D (3.3).

### 13.9 `SecuritiesWithContract` (PLVPGB)

As `Securities`, plus `StockExchangeName` (`typeStockExchangeName`, max 30, 0..1; despite the element name it is the name of the brokerage company) placed after `IsFond` and before `Resolution`. Rows identical to `Securities` (including `F10`, `F11`).

### 13.10 `SecuritiesWithContractShort` (PLVPGBSHORT)

As `SecuritiesShort`, plus `StockExchangeName` after `IsFond`.

### 13.11 `Shares` (PLD)

Header: `Name` (`typeShareName`, max 100), `ForeignCompany` (boolean), `DivestmentTaxNumber` (`edp:TaxNumberType`, 8 digits), `SubsequentPayments` (boolean; claiming later capital contributions under art. 98(7) point 4), `SubsequentPaymentRow*` (`PaymentTaxNumber`, `PaymentDate`, `PaymentAmount` `typeDecimalPos14_4`), `Row*`.

`Row`: `ID` (required); `Purchase` (`F1` date, `F2` `typeGainType`, `F3` purchase value `typeDecimalPos14_8`, `F4` inheritance/gift tax `typeDecimalPos14_4`) or `Sale` (`F5` date, `F6` % of the stake disposed `typePercent_4`, `F8` value at disposal `typeDecimalPos14_8`, `F9` wash-sale boolean); then `F7` remaining stake value (`typeDecimalPos14_8`). Not relevant to brokerage accounts.

### 13.12 `SecuritiesCapitalReduction` (PLVPZOK)

Header: `ISIN`, `Code`, `Name`, `Resolution`, `ResolutionDate`, `Row*`. No `IsFond`.

`Row`: `ID` (required); `Purchase` (`F1` date, `F2` `typeGainType`, `F3` quantity `typeDecimalPos12_8`, `F4` unit purchase value `typeDecimalPos14_8`) or `Sale` (`F5` date of disposal, `F6` % reduction of share capital `typePercent_4`, `F7` amount paid out `typeDecimalPos14_8`). No stock field.

### 13.13 Simple types

| Type | Base | Constraint |
|---|---|---|
| `typeYear` | int | pattern `[1-9][0-9]{3}` |
| `typeCounter` | int | ≥ 0 |
| `typeRunningNumber` | int | ≥ 0 |
| `typeDecimalPos12_0` | decimal | 0 fraction digits, 12 total digits, ≥ 0 (not used by any element) |
| `typeSecuritiesQuantity` | decimal | 4 fraction digits, 12 total digits (not used) |
| `typeSecuritiesShortQuantity` | decimal | 4 fraction digits, 14 total digits (not used) |
| `typeDecimalPos14_2` | decimal | pattern `\d{1,12}(\.\d{1,2})?` |
| `typeDecimalPos14_4` | decimal | pattern `\d{1,10}(\.\d{1,4})?` |
| `typeDecimalPos12_8` | decimal | pattern `\d{1,12}(\.\d{1,8})?` |
| `typeDecimalNeg12_8` | decimal | pattern `[-]?\d{1,12}(\.\d{1,8})?` |
| `typeDecimalPos14_8` | decimal | pattern `\d{1,14}(\.\d{1,8})?` |
| `typePercent_2` | decimal | pattern `\d{1,3}(\.\d{1,2})?`, 0–100 (not used) |
| `typePercent_4` | decimal | pattern `\d{1,3}(\.\d{1,4})?`, 0–100 |
| `typeName` | string | no restriction |
| `typeNaziv` | string | maxLength 100 |
| `typeCountryName` | `typeName` | maxLength 40 |
| `typeCountryCode` | string | pattern `[0-9]{3}` |
| `typeInventory` | string | enumeration: `PLVP`, `PLVPSHORT`, `PLVPGB`, `PLVPGBSHORT`, `PLD`, `PLVPZOK` |
| `typeRemission` | string | maxLength 4 |
| `typeInstitutionName` | `typeName` | maxLength 100 |
| `typeTaxOfficeName` | `typeName` | maxLength 40 |
| `typeTaxOfficeCode` | string | pattern `[0-9]{2}` |
| `typeOrderNumber` | `typeName` | maxLength 50 |
| `typeDocumentName` | `typeName` | maxLength 70 |
| `typeISIN` | string | maxLength 12 (no pattern, no minimum) |
| `typeKDVPItemCode` | string | maxLength 10 |
| `typeStockExchangeName` | `typeName` | maxLength 30 |
| `typeResolution` | string | maxLength 100 |
| `typeShareName` | `typeName` | maxLength 100 |
| `typeGainType` | string | enumeration A, B, C, D, E, F, G, H, I, J, K |

`typeGainType` documentation strings in the XSD: A »vložek kapitala«; B »nakup«; C »povečanje kapitala družbe z lastnimi sredstvi zavezanca«; D »povečanje kapitala družbe iz sredstev družbe«; E »zamenjava kapitala ob statusnih spremembah družbe«; F »dedovanje«; G »darilo«; H »drugo«; I »povečanje kapitalskega deleža v osebni družbi zaradi pripisa dobička kapitalskemu deležu / prenos investicijskih kuponov iz INR na trgovalni račun davčnega zavezanca«; J »pridobitev kapitala v inovativnih zagonskih podjetjih«; K »prenos vrednostnih papirjev iz INR na trgovalni račun davčnega zavezanca / prenos investicijskih kuponov iz INR na trgovalni račun davčnega zavezanca«.

From `EDP-Common-1.xsd`: `DocumentIDType` (string, maxLength 1); `TaxNumberType` (positiveInteger, `[0-9]{8}`); `VatNumberType` (`[A-Z][A-Z].+`); `taxpayerTypeType` (`FO`, `PO`, `SP`); `PostNumberType` (max 12).

### 13.14 Other constraints and quirks

- Decimal separator is a dot; patterns forbid signs (except `F8`), exponents and grouping.
- Dates are `xs:date` (`YYYY-MM-DD`; a time-zone suffix is legal XML Schema but not used).
- Booleans are `xs:boolean` (`true`/`false`/`1`/`0`); the transform compares against `'true'` case-insensitively, so write lowercase `true`/`false`.
- The three `xs:unique` constraints declared on `Doh_KDVP` (`uniqueSecurities`, `uniqueSecuritiesWithContract`, `uniqueShares`, each on `Name`) use selectors `r:Securities`, `r:SecuritiesWithContract`, `r:Shares` relative to `Doh_KDVP`. Those elements are actually nested under `KDVPItem`, so the selectors match nothing and the XSD itself does **not** enforce unique names. eDavki may still enforce uniqueness in application logic (unknown).
- Nothing in the XSD forces one list per ISIN, chronological row order, consistency of `F8`, or agreement between the `...Count` fields and the number of `KDVPItem` elements. Any such checks are application-level and undocumented.
- Element `Row/ID` numbering: the transform displays `position()`, not `ID`.

---

## 14. Open questions / ambiguities

1. **Meaning of `F10` in the XML.** Paper instructions: "DA" = conditions for using the loss are met. Broker schema attribute `WashSale` (default false) and FURS's own example ("NE" on a profitable sale) suggest `true` = wash-sale rule applies. No primary source documents how eDavki's calculation reads it; a 2008 DURS note says FURS applies the rule programmatically anyway. Needs a test in eDavki (or the beta sandbox): import a loss sale with a repurchase inside 30 days, with `F10` true, false and absent, and compare "Izračun".
2. **Partial wash sales.** FURS examples disallow part of a sale's loss by quantity ("NE-20 DA-5"). The form has one DA/NE per sale row. Whether to split the sale into two rows is not stated.
3. **Wash-sale inputs across year-end and across instruments.** Purchases in January following a December loss sale are in the next tax year's data; purchases of call options or sold puts count as "right/obligation to buy"; acquisitions by family members and 25 %-owned companies count. None of these are visible in a single-year broker export. How FURS expects them to be shown is not stated.
4. **`DocumentWorkflowID` code list.** Only `O` (original) and `I` (used by the existing project for trial calculations) are evidenced, both from secondary/practitioner sources. Letters for late filing (status 1), self-disclosure (2) and correction (3) are unknown, as is the exact meaning of `I`.
5. **ETFs: `IsFond` true or false.** FURS has no ETF-specific statement. FURS treats shares in investment funds as investment coupons (which points to true); the existing project uses false. Tax outcome appears identical; display and code legends differ.
6. **Exchange rate on days without a published rate** (weekends, TARGET holidays on which foreign exchanges trade). Statute: rate "valid on the day"; no rule for gaps.
7. **Trade date vs settlement date** is never addressed in those words; trade date follows from "datum sklenitve pogodbe". Time-zone effects on the date are not addressed.
8. **Options exercised/assigned into shares.** No FURS guidance on whether the premium adjusts the share purchase/sale value or is settled separately on D-IFI.
9. **Corporate actions of foreign issuers**: how to present split-adjusted lots; stock dividends (dividend vs. zero-cost bonus shares, and the resulting cost); spin-offs (taxable division vs. dividend in kind; cost allocation); exercised and lapsed rights; cash-and-stock mergers; "return of capital" distributions (PLVPZOK needs a resolution number, date and percentage that a broker statement does not give); worthless-security removals after foreign bankruptcy (disposal date and whether it counts as a disposal at all, given that abandonment does not).
10. **"Istovrstni kapital" across listings.** Same ISIN on two exchanges is presumably one kind; share vs ADR, or a security whose ISIN changed, is not addressed.
11. **Granularity of the standardised-cost cap** (per lot match, per row, per security or per year) and rounding rules in FURS's calculation.
12. **Which acquisition rows to list**: every acquisition (instructions) or only those closing the year's disposals plus the remaining stock (FURS Q&A 17 and broker prefill rules).
13. **Sales that consume both lots older than 15 years (exempt, "no list is completed") and younger lots**: presentation not described.
14. **Running stock on short lists**: sign convention of `F8` not stated officially.
15. **`F5` unit**: total gift/inheritance tax for the row or per unit.
16. **F2 code for non-standard acquisitions** (option assignment, RSU vesting, conversions): only "H – drugo" is available; no guidance.
17. **eDavki application-level validations on import** (uniqueness of list names, count fields, required-in-practice fields, behaviour when `ISIN` is missing or longer than 12 characters, maximum file size/row count) are undocumented; no official error list for Doh-KDVP was found.
18. **2027 deadline**: 28 February 2027 is a Sunday; 1 March 2027 is expected by analogy with 2026 but will only be confirmed by the January 2027 public call.
19. **Paper vs electronic code letters** for the start-up and INR acquisition codes differ between the 2026 paper form and the display transform on the PLVPGB and PLVPZOK lists (not relevant to foreign-broker accounts, but shows the artefacts are not fully aligned).
