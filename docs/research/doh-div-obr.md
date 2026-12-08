# Doh-Div (dividends) and Doh-Obr (interest) — research for the IBKR → eDavki specification

Research date: 2026-12-08. Target: tax year 2026 (returns filed in early 2027).
Scope: Slovenian tax-resident individual (not performing a business activity) holding an account with a foreign broker (Interactive Brokers).

## 0. How to read this file

Confidence labels used on every rule:

- **CONFIRMED** — stated in a primary source that I opened and quote (statute text from PISRS, FURS "podrobnejši opis", official form instructions, eDavki import instructions/templates, the XSD itself).
- **INFERRED** — not stated literally; follows from a quoted primary text by straightforward reading. The reasoning is given.
- **SECONDARY** — only found in a non-official source (IBKR pages, the existing repo, community practice).
- **UNCLEAR** — no source found, or primary sources conflict. Listed again in section 11.

### Primary sources used (all fetched 2026-12-08, no-cache)

| ID | Document | URL |
|---|---|---|
| S1 | FURS, *Dohodek iz kapitala – Obresti, dividende, dobiček iz kapitala in dohodek z INR*, Podrobnejši opis, **15. izdaja, avgust 2026** | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Obresti_dividende_in_dobicek_iz_kapitala.doc |
| S2 | FURS, *Obdavčitev obresti iz diskontiranih dolžniških vrednostnih papirjev po ZDoh-2* | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Obdavcitev_obresti_iz_diskontiranih_dolzniskih_vrednostnih_papirjev_po_ZDoh-2.doc |
| S3 | FURS, *Davčna obravnava dohodkov iz kuponskih obveznic in delnic* | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Dohodnina/Dohodek_iz_kapitala/Opis/Davcna_obravnava_dohodkov_iz_kuponskih_obveznic_in_delnic.doc |
| S4 | FURS, *Mednarodno obdavčenje – Dividende, obresti in premoženjske pravice*, **3. izdaja, marec 2026** (treaty rate tables as of 1 Jan 2026) | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Mednarodno_obdavcenje/Opis/Dividende_obresti_in_premozenjske_pravice.docx |
| S5 | FURS, *Seznam veljavnih mednarodnih pogodb … ki se uporabljajo v letu 2026* | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Mednarodno_obdavcenje/Zakonodaja/Seznam_veljavnih_MP.docx |
| S6 | FURS, *Mednarodna obdavčitev posameznikov* (brošura), 7. izdaja, junij 2025 | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Mednarodno_obdavcenje/Opis/Brosura_Mednarodna_obdavcitev_posameznikov.docx |
| S7 | FURS, *Izvajanje mednarodnih pogodb o izogibanju dvojnega obdavčevanja dohodka in premoženja* | https://www.fu.gov.si/fileadmin/Internet/Davki_in_druge_dajatve/Podrocja/Mednarodno_obdavcenje/Opis/Izvajanje_mednarodnih_pogodb_o_izogibanju_dvojnega_obdavcevanja_dohodka_in_premozenja.docx |
| S8 | Form DOHKAP št. 3 (Doh-Div), paper form | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_div20.i.sl.pdf |
| S9 | *Navodilo za izpolnjevanje obrazca napovedi za odmero dohodnine od dividend* | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_div20.n.sl.pdf |
| S10 | *Navodilo za pripravo in uvoz dokumenta (XML) v napoved … od dividend* | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_div_xml.n.sl.pdf |
| S11 | FURS XML template workbook for Doh-Div (contains the exact XML skeleton) | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_div_xml.i.xlsx |
| S12 | *Navodilo za predizpolnitev datoteke (CSV)* Doh-Div | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_div_csv.n.docx |
| S13 | Form DOHKAP št. 1 (Doh-Obr), paper form | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_dr_obr20.i.sl.pdf |
| S14 | *Navodilo za izpolnjevanje obrazca napovedi za odmero dohodnine od obresti* | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_dr_obr20.n.sl.pdf |
| S15 | *Navodilo za pripravo in uvoz dokumenta (XML) v napoved … od obresti* | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_obr_xml.n.sl.pdf |
| S16 | FURS XML template workbook for Doh-Obr | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_obr_xml.i.xlsx |
| S17 | *Navodilo za predizpolnitev datoteke (CSV)* Doh-Obr | https://edavki.durs.si/OpenPortal/Dokumenti/doh_odm_obr_csv.n.docx |
| S18 | eDavki page "Napoved dohodnine od dividend" | https://edavki.durs.si/EdavkiPortal/OpenPortal/CommonPages/Opdynp/PageD.aspx?category=odmera_dohodnine_od_dividend |
| S19 | eDavki page "Napoved dohodnine od drugih obresti" | https://edavki.durs.si/EdavkiPortal/OpenPortal/CommonPages/Opdynp/PageD.aspx?category=odmera_dohodnine_od_drugih_obresti |
| S20 | FURS *Javni poziv* for tax year 2025 (deadline 2 March 2026) | https://www.gov.si/assets/organi-v-sestavi/FURS/Novice-2026/Javni-poziv-rok-je-2.3.2026.pdf |
| S21 | ZDoh-2, neuradno prečiščeno besedilo **NPB36** (includes ZDoh-2AB, Ur. l. 104/24, and ZINR, Ur. l. 40/25), PISRS id ZAKO4697 | https://pisrs.si/api/datoteke/integracije/358727637 (page: https://pisrs.si/pregledPredpisa?id=ZAKO4697) |
| S22 | FURS, *NF-LD – Lastni dokument, navodilo za oddajo napovedi po že vročeni odločbi* | https://edavki.durs.si/OpenPortal/Dokumenti/doh_nfld.n.docx |
| S23 | FURS life-event page "Odsvojil sem izvedene finančne instrumente" | https://www.fu.gov.si/zivljenjski_dogodki_prebivalci/odsvojil_sem_izvedene_financne_instrumente |
| S24 | MF consolidated treaty texts (MLI-synthesised, Slovenian), e.g. Ireland | https://www.gov.si/assets/ministrstva/MF/Davcni-direktorat/KIDO/ZB-MLI-KIDO-SLO-IRS-slov.pdf (others listed in section 3.4) |
| S25 | Slovenia–USA convention, Uradni list RS – MP št. 10/01 (11 May 2001) | https://pisrs.si/api/uradni-list/objava/m2001035.pdf |
| S26 | Constitutional Court decision U-I-175/11 (Ur. l. RS 29/14) — partial annulment of ZDoh-2 art. 90(3) (text read on a secondary mirror) | https://www.racunovodstvo.net/zakonodaja/predpis/7650/odlocba-o-razveljavitvi-dela-besedila-tretjega-odstavka-90-clena-9-tocke-95-clena-in-sestega-odstavka-98-clena-zakona-o-dohodnini |
| X1 | `Doh_Div_3.xsd`, `Doh_Obr_2.xsd`, `EDP-Common-1.xsd` (local) | (research workspace)/xsd/ |

Not obtained: ZDavP-2 consolidated text (PISRS is a JavaScript application; uradni-list.si refused scripted access). ZDavP-2 articles are therefore cited only as FURS quotes them (S1, S2, S3, S9, S14, S20).
Downloaded copies and text conversions: `(research workspace)/research/dl-divobr/` (text in the `txt/` subfolder).

### Rule changes since 2020 (summary)

| When | Change | Source |
|---|---|---|
| Tax years 2020–2021 | Rate on interest/dividends 27.5 % | S1 §2.5, §3.3 — CONFIRMED |
| From 1 Jan 2020 | New forms DOHKAP 1 / DOHKAP 3; dividend type 7 (own-share buy-backs, ZDoh-2 art. 90(4) pt 6) added | S9, S18 ("za odmerna leta 2020, 2021 in od 2023 dalje") — CONFIRMED |
| 1 Jul 2019 (still relevant) | Self-report (samoprijava) no longer possible once the assessment decision has been served; later additions go in as "Lastni dokument" | S22 — CONFIRMED |
| From 1 Jan 2022 | Rate back to 25 % | S1 §2.5 — CONFIRMED |
| Tax year 2022 only | Taxpayer could opt to include capital income in the annual (progressive) base; separate 2022 form version | S1 §1.0, S18 — CONFIRMED |
| Tax years 2024–2026 | The 1,000 EUR exemption (art. 133) also covers retail Republic of Slovenia bonds issued 2024–2026 (ZORZFS, Ur. l. 131/23) | S1 §2.6, S21 art. 133 — CONFIRMED |
| 1 Aug 2024 | IB Central Europe Zrt. merged into IB Ireland Ltd — payer of broker interest changes | IBKR FAQ (section 10) — SECONDARY |
| 2025 (ZINR, Ur. l. 40/25) | New category "dohodek z INR" (art. 80(1) pt 4); interest/dividends earned inside an INR account are not Doh-Obr/Doh-Div income (arts. 81(6), 90(5)) | S21 — CONFIRMED |
| 2026 | Sweden: new convention MP 13/21 applies since 1 Jan 2022; Switzerland protocol MP 9/23 applies from 1 Jan 2025; Australia (MP 13/24) and New Zealand (MP 8/25) ratified but **not yet in force/applied** | S5 — CONFIRMED |

---

# DIVIDENDS (Doh-Div)

## 1. What counts as a dividend

### 1.1 Statutory definition — CONFIRMED

ZDoh-2 art. 90 (S21):

> »(1) Dividende po tem poglavju so dividende in drugi dohodki, doseženi na podlagi lastniškega deleža. …
> (3) Kot dividenda se po tem poglavju obdavčuje vsaka razdelitev dohodka imetniku deleža iz premoženja plačnika … na podlagi njegovega lastniškega deleža v plačniku, ki ne predstavlja zmanjšanja njegovega lastniškega deleža, vključno z razdelitvijo v obliki delnic ali zamenljivih obveznic ter pripisom dobička kapitalskemu deležu družbenika.
> (4) Kot dividende se po tem poglavju obdavčuje tudi: 1. prikrito izplačilo dobička …; 2. dobiček, ki se razdeli v zvezi z dolžniškimi vrednostnimi papirji, ki zagotavljajo udeležbo v dobičku plačnika; 3. dohodek, ki ga zavezanec doseže na podlagi delitve dobička, čistega dobička ali prihodkov investicijskega sklada, ki niso zajeti z 81. členom tega zakona; 4. vrednost vrnjenega naknadnega vplačila …; 5. dodatno naknadno izplačilo …; 6. izplačana vrednost delnic ali deležev v primeru odsvojitve delnic ali deležev v okviru pridobivanja lastnih delnic oziroma deležev družbe, razen v primeru, ko družba pridobiva lastne delnice na organiziranem trgu. …
> (5) Ne glede na druge odstavke tega člena se dividende, dosežene na podlagi sredstev INR …, obdavčijo, kot je določeno v poglavju 6.4 Dohodek z INR.«

English: a dividend is any distribution of income to a holder out of the payer's assets on the basis of the ownership share that does not reduce that ownership share, including distributions in the form of shares or convertible bonds; also hidden profit distributions, profit-participating debt, fund distributions that are not "interest" under art. 81, and buy-back proceeds (except buy-backs on an organised market).
Note: the words »ter pripisom dobička kapitalskemu deležu družbenika« were annulled by the Constitutional Court (Ur. l. RS 29/14, S26); the rest of paragraph 3, including »razdelitvijo v obliki delnic«, stands.

Tax base, art. 91(1): »Davčna osnova je dosežena dividenda, če ni s tem zakonom drugače določeno.« (the base is the dividend received — no deductions). CONFIRMED.

When received, art. 15(5): »Dohodek je pridobljen oziroma dosežen v davčnem letu, v katerem je prejet … Šteje se, da je dohodek prejet, ko je izplačan fizični osebi ali je kako drugače dan na razpolago fizični osebi.« CONFIRMED.
Income in kind, art. 15(4): »Dohodek, prejet v naravi, se določi na podlagi primerljive tržne cene …« CONFIRMED.

### 1.2 Item-by-item classification

| Item (IBKR term) | Treatment | Confidence | Basis |
|---|---|---|---|
| Ordinary cash dividend from a company | Dividend, Doh-Div type **1** | CONFIRMED | art. 90(1),(3); S9 code list |
| Special / extraordinary cash dividend | Dividend, type 1 — it is a distribution that does not reduce the ownership share | INFERRED | art. 90(3). FURS does not discuss "special dividends" separately |
| ETF / mutual-fund distribution (equity or mixed fund) | Dividend, type **4** ("delitev dobička, čistega dobička ali prihodkov investicijskega sklada", art. 90(4) pt 3) | CONFIRMED for the rule; which IBKR instruments are "investicijski sklad" must be decided per instrument | S1 Q12, S9 |
| Fund distribution "in the form of interest" (money-market fund; possibly bond funds) | **Interest**, Doh-Obr type **7**, not a dividend | CONFIRMED for money-market funds; UNCLEAR for bond ETFs | S1 Q12, Q18 (see below and 6.2) |
| Accumulating ETF (no distribution) | Nothing to report on Doh-Div/Doh-Obr; taxed only on disposal (KDVP) | INFERRED | income arises only when "izplačan ali kako drugače dan na razpolago" (art. 15(5)); S1 Q12 lists only distributions and disposals |
| REIT distribution | If the REIT is a company: dividend type 1. If legally an investment fund: type 4 | INFERRED | art. 90(2)–(4). No FURS text on REITs |
| US fund "capital gain distribution" | Dividend type 4 (a fund distribution not covered by art. 81); it is not a KDVP event because no units are disposed of | INFERRED | art. 90(4) pt 3; art. 94 (disposal requires a disposal/redemption). No FURS text |
| Return of capital | A payout that **reduces the ownership share / equity capital** is a disposal of capital (KDVP), not a dividend. US-style "non-dividend distributions" that reduce tax basis without cancelling shares: **UNCLEAR** | CONFIRMED for formal capital reductions; UNCLEAR for RoC labels in broker reports | art. 90(3) ("ki ne predstavlja zmanjšanja njegovega lastniškega deleža"); art. 94 ("izplačilo lastniškega deleža v primeru zmanjšanja lastniškega kapitala") |
| Stock dividend / scrip | Statute: a distribution "v obliki delnic" is a dividend (valued at comparable market price, art. 15(4)). But shares obtained in a capital increase from company funds have cost basis zero (art. 98(4), S1 §3.1, S3) which is the regime for bonus issues. Which regime applies to a given foreign stock dividend is **UNCLEAR** | UNCLEAR | art. 90(3), art. 15(4); S3: »Kadar zavezanec pridobi delnico pri povečanju osnovnega kapitala iz sredstev družbe, se šteje, da je nabavna vrednost tako pridobljene delnice enaka nič« |
| Dividend received in kind | Must be declared on Doh-Div | CONFIRMED | S1 §3.3: »vir izven Slovenije in so prejete v naravi ali so izven Slovenije neposredno reinvestirane« |
| Dividend reinvestment (DRIP) | The dividend is still declared in full; the purchased shares are a normal acquisition for KDVP | CONFIRMED | S20: »Navedeni napovedi se vložita tudi v primeru, če so obresti ali dividende reinvestirajo.« |
| Payment in lieu of dividends (shares lent out / on margin) | **UNCLEAR.** No FURS text. It is paid by the borrower/broker, not by the company on the basis of the ownership share, so art. 90 does not obviously cover it; alternative is "drug dohodek" (art. 105). jamsix/ib-edavki reports it as a dividend (type 1) | UNCLEAR / SECONDARY | jamsix/ib-edavki 1.4.8, `ib_edavki.py` line 1236 |
| ADR dividend | Dividend type 1; payer = the foreign company; see 2.4 for source country | INFERRED | art. 90 |
| ADR / depositary fees | No rule found. Not foreign tax (must not go into `ForeignTax`). Base is the gross dividend (art. 91; form: "bruto znesek"), and no deduction is provided | INFERRED (gross amount) / UNCLEAR (FURS silent on fees) | art. 91(1); S9 |
| Liquidation distribution of a company or fund | Disposal of capital (KDVP), not a dividend | CONFIRMED | art. 94: »izplačilo sorazmernega dela likvidacijske mase v primeru likvidacije investicijskega sklada, izplačilo lastniškega deleža v primeru prenehanja gospodarske družbe« |
| Share buy-back / tender proceeds | Off-market buy-back by the issuer: dividend type **7** (optionally reduced by cost basis, LIFO, section 6 of the form). Buy-back on an organised market: ordinary disposal (KDVP) | CONFIRMED | art. 90(4) pt 6; S1 §3.1; S9 §7 |
| Dividends inside an INR account | Not Doh-Div | CONFIRMED | art. 90(5) |

FURS on fund income (S1, Q12):

> »… dohodek, ki ga zavezanec prejme iz naložb v investicijski sklad, lahko obdavči kot: 1. obresti, 2. dividende ali 3. dobiček iz kapitala odvisno od vrste doseženega dohodka. … Kot obresti se, po prvem odstavku 81. člena ZDoh-2, obdavči dohodek, ki ga zavezanec doseže na podlagi delitve prihodkov investicijskega sklada v obliki obresti. … Kot dividende se, po 3. točki četrtega odstavka 90. člena ZDoh-2, obdavči dohodek, ki ga zavezanec doseže na podlagi delitve dobička, čistega dobička ali prihodkov investicijskega sklada, ki niso zajeti z 81. členom tega zakona.«

English: fund income is taxed as interest, dividend or capital gain depending on its kind; a distribution "in the form of interest" is interest, every other fund distribution is a dividend.
FURS gives no test for when a distribution is "in the form of interest" other than the Revolut money-market example (Q18, where the product terms themselves call the income interest). Whether a distributing **bond** ETF pays "interest" or "dividends" is UNCLEAR.

Who must file — CONFIRMED (S1 §3.3):

> »V primeru, da dividendo izplača oseba, ki ni plačnik davka (v primeru, ko zavezanec dosega dividende neposredno iz tujine), mora davčni zavezanec dosežene dividende napovedati sam v napovedi, in sicer do 28. februarja tekočega leta za preteklo leto.«

## 2. Doh-Div fields

### 2.1 XSD reference — `Doh_Div_3.xsd` (CONFIRMED, X1)

Namespace `http://edavki.durs.si/Documents/Schemas/Doh_Div_3.xsd`, `elementFormDefault="qualified"`; imports `EDP-Common-1.xsd` (prefix `edp`).

`Envelope` (sequence, order is mandatory):

| # | Element | Occurs | Notes |
|---|---|---|---|
| 1 | `edp:Header` | 1 | see 2.3 |
| 2 | `edp:AttachmentList` | 0..1 | |
| 3 | `edp:Signatures` | 1 | may be empty (`<edp:Signatures/>`) — inner choice has minOccurs 0 |
| 4 | `body` | 1 | sequence below |

`body` (sequence): `Doh_Div` (exactly 1) → `Dividend` (0..∞) → `CorpData` (0..∞) → `CorpDataDetail` (0..∞) → `SubseqSubmissDecision` (0..1) → `SubseqSubmissProposal` (0..1).
Note: `Dividend` elements are **siblings** of `Doh_Div` inside `body`, not children of it.

`Doh_Div` (sequence; every child minOccurs 0):

| Element | Type | XSD doc / meaning |
|---|---|---|
| `Period` | xs:string | tax year (FURS template: `2024`) |
| `EmailAddress` | xs:string | taxpayer e-mail |
| `PhoneNumber` | xs:string | taxpayer phone |
| `ResidentCountry` | xs:string | FURS template: `SI` |
| `IsResident` | xs:boolean, default false | FURS template: `true` |
| `Locked` | xs:boolean, default false | not in FURS template |
| `SelfReport` | xs:boolean | FURS template: `false`. Presumably status 2 "samoprijava" on the paper form — INFERRED |
| `WfTypeU` | xs:boolean | FURS template: `false`. Meaning not documented — UNCLEAR |
| `Notes` | xs:string | not in FURS template |

`Dividend` (sequence; every child minOccurs 0 in the XSD — the portal enforces more, see 2.2):

| # | Element | Type | XSD documentation |
|---|---|---|---|
| 1 | `Date` | xs:date (`YYYY-MM-DD`) | Datum prejema dividend |
| 2 | `PayerTaxNumber` | xs:string | Davčna številka izplačevalca dividend |
| 3 | `PayerIdentificationNumber` | xs:string (no length limit in XSD) | Identifikacijska številka izplačevalca dividend |
| 4 | `PayerName` | xs:string | Naziv izplačevalca dividend |
| 5 | `PayerAddress` | xs:string | Naslov izplačevalca dividend |
| 6 | `PayerCountry` | xs:string | Država izplačevalca dividend |
| 7 | `Type` | xs:string (no enumeration in XSD) | Vrsta dividende |
| 8 | `Value` | `Amount_Type` | Znesek dividend (v EUR) |
| 9 | `ForeignTax` | `Amount_Type` | Tuji davek (v EUR) |
| 10 | `SourceCountry` | xs:string | Država vira |
| 11 | `ReliefStatement` | xs:string (no length limit in XSD) | Uveljavljam oprostitev po mednarodni pogodbi |

`Amount_Type`: restriction of xs:decimal with `fractionDigits = 2`. No sign restriction, no totalDigits, decimal separator `.`. (The XSD would accept a negative number; the portal does not — see 2.2.)

`CorpData` / `CorpDataDetail` (section 6 of the paper form, only for dividend type 7 — buy-backs; not produced from IBKR data in normal cases):

- `CorpData`: `Id` xs:int; `TradeId` xs:string (Naziv družbe ali ISIN koda, trgovalna koda ali naziv delnice); `SoldDate` xs:date; `CorpAmount` xs:decimal; `CorpShare` xs:decimal (%); `CorpSoldAmount` xs:decimal; `CorpSoldShare` xs:decimal (%); `NominalTotalValue` Amount_Type; `Sum` Amount_Type.
- `CorpDataDetail`: `Id` xs:int (CorpData id); `PurchDate` xs:date; `PurchType` xs:string (A–I: A vložek kapitala, B nakup, C povečanje kapitala z lastnimi sredstvi zavezanca, D povečanje kapitala iz sredstev družbe, E zamenjava kapitala ob statusnih spremembah, F dedovanje, G darilo, H lastninsko preoblikovanje, I drugo — S8); `PurchAmount`, `PurchShare` xs:decimal; `ValueOfPurchased`, `ValueAtPurchase` Amount_Type; `SoldAmount`, `SoldShare` xs:decimal; `SoldValue`, `SoldSharesValueAtPurchase`, `GrossSoldValue` Amount_Type.

`SubseqSubmissDecision` (late filing allowed by decision): `DecisionId` xs:string, `DecisionDate` xs:date, `SubmissionDeadline` xs:date.
`SubseqSubmissProposal` (request for late filing): `ProposalSubmitted` xs:boolean, `StartDate` xs:date, `ProposalDeadline` xs:date, `DelayReasons` xs:string.

### 2.2 Field semantics from FURS instructions

All quotes in this subsection are from S10 (XML import instructions) unless marked; S9 = paper-form instructions, S12 = CSV instructions.

| Field | Rule | Quote (SL) | Confidence |
|---|---|---|---|
| `Date` | Date the dividend was **received** (paid / made available); must fall inside the tax year | »Vpišite datum prejema dividend. Datum mora biti znotraj obdobja, za katerega oddajate napoved … Vnos je obvezen.« | CONFIRMED. Mapping to IBKR: the cash-transaction pay/settle date, not ex-date or record date — INFERRED from art. 15(5) |
| `PayerTaxNumber` | Only for Slovenian payers; leave out for foreign payers | »Če izplačevalec dividend ni iz Slovenije, vnos davčne številke izplačevalca dividend ni obvezen – pustite prazno.« | CONFIRMED |
| `PayerIdentificationNumber` | Number used for tax purposes in the payer's country (tax number or other identification number). Optional per paper instructions; see duplicate rule in 5.3 | S9: »Če izplačevalcu ni dodeljena davčna številka po ZDavP-2 … se navede številka, ki se uporablja za davčne namene v državi rezidentstva izplačevalca dohodka (davčna številka ali druga identifikacijska številka). Podatek o tej številki ni obvezen.« S10: »Vnos ni obvezen, razen v primerih, ko je izplačevalec iz tujine.« | CONFIRMED that it is the foreign tax/ID number; the two instructions disagree on whether it is mandatory for foreign payers — UNCLEAR. Max length: none in XSD; jamsix/ib-edavki strips non-alphanumerics and truncates to 12 characters when longer (commit 7ca44d5, "Trim tax number when longer than 12") — SECONDARY, reason not documented |
| `PayerName` | Mandatory | »Vnesite naziv izplačevalca. Vnos je obvezen.« | CONFIRMED |
| `PayerAddress` | Mandatory | »Vnesite naslov izplačevalca. Vnos je obvezen.« | CONFIRMED |
| `PayerCountry` | Mandatory, ISO 2-letter code | »… vpišite dvomestno oznako države, iz katere je izplačevalec dividend. Vnos je obvezen.« | CONFIRMED |
| `Type` | Mandatory code 1–7 (table below) | »Vnesite šifro vrste dividend … Vnos je obvezen.« | CONFIRMED |
| `Value` | **Gross** dividend in EUR, 2 decimals, must be > 0 | »Vnesite bruto znesek prejetih dividend v EUR, zaokrožen na dve decimalni mesti. Znesek prejetih dividend mora biti večji od nič.« | CONFIRMED (gross = before foreign tax — INFERRED from "bruto" plus the separate foreign-tax column) |
| `ForeignTax` | Foreign tax paid, EUR, 2 decimals. Mandatory when payer country ≠ SI (enter 0.00 if none); must be absent when payer country = SI | »Znesek tujega davka je lahko manjši od zneska dividend. Vnos je obvezen, razen v primeru, ko je v polju "Država izplačevalca dividend" vpisana država Slovenija, v tem primeru polje "Tuji davek" ne sme biti izpolnjeno – pustite prazno.« | CONFIRMED. ("lahko manjši" reads as "must be smaller than the dividend" — INFERRED) |
| `SourceCountry` | Mandatory ISO 2-letter code of the source country; may differ from payer country | »Vpišite dvomestno oznako države vira prejetih dividend. Država vira je lahko enaka ali pa se razlikuje od države izplačevalca dividend. Država vira je razvidna iz oznake za dividende (npr. ISIN). Vnos je obvezen.« | CONFIRMED |
| `ReliefStatement` | Paragraph and article of the treaty under which the resident claims relief; optional; max 100 characters | S9: »… se vpiše številka odstavka in člena mednarodne pogodbe o izogibanju dvojnega obdavčevanja dohodka, sklenjene med Republiko Slovenijo in državo, v kateri je bil dohodek dosežen, na podlagi katere davčni zavezanec rezident uveljavlja oprostitev plačila dohodnine.« S12: »… države, iz katere ste prejeli dividende in v kateri ste plačali davek od teh dividend … Dolžina polja je omejena na 100 znakov. Vnos ni obvezen.« | CONFIRMED for content and length. Conflict: S10 says »Vnesite DA/NE, če želite uveljavljati oprostitev po KIDO« — see 11.3 |

Type codes (S9, S10 — CONFIRMED):

| Code | Meaning (SL) | English |
|---|---|---|
| 1 | Dividende kot izplačilo udeležbe v dobičku podjetja, na podlagi lastniškega deleža (tretji odstavek 90. člena ZDoh-2) | ordinary dividend |
| 2 | Prikrito izplačilo dobička, določeno v zakonu, ki ureja davek od dohodkov pravnih oseb | hidden profit distribution |
| 3 | Dobiček, ki se razdeli v zvezi z dolžniškimi vrednostnimi papirji, ki zagotavljajo udeležbo v dobičku plačnika | profit-participating debt |
| 4 | Dohodek, dosežen na podlagi delitve dobička, čistega dobička ali prihodkov investicijskega sklada, razen … v obliki obresti (3. točka četrtega odstavka 90. člena) | investment-fund distribution other than interest |
| 5 | Vrednost vrnjenega naknadnega vplačila (4. točka) | returned subsequent contribution |
| 6 | Dodatna naknadna izplačila v zvezi z odsvojitvijo deleža (5. točka) | earn-out payment |
| 7 | Vrednost delnic ali deležev v primeru odsvojitve … v okviru pridobivanja lastnih delnic oziroma deležev družbe (6. točka) | buy-back by the company |

Currency conversion — CONFIRMED:

- Statute, art. 16(6) (S21): »Pridobljeni dohodek in nastali stroški v tuji valuti se preračunajo v eure po tečaju, ki ga objavlja Banka Slovenije. Preračun se opravi po tečaju, ki velja na dan pridobitve dohodka oziroma nastanka stroškov, če ni s tem zakonom drugače določeno.«
- S9: »Pridobljeni dohodek v tuji valuti se preračuna v eure po tečaju, ki ga objavlja Banka Slovenije in velja na dan pridobitve dividende.« and for tax: »Znesek tujega davka v tuji valuti se preračuna v eure po tečaju, ki ga objavlja Banka Slovenije in velja na dan pridobitve dividende.«

English: both the dividend and the foreign tax are converted at the Banka Slovenije rate valid on the day the dividend was received (the same date for both, even if the broker books the tax on another day).
Not stated by FURS: which rate applies when no rate is published for that day (weekend/holiday). UNCLEAR; jamsix/ib-edavki falls back to the previous published rate (SECONDARY).

Rounding: 2 decimals (S9, S10). FURS does not say whether to round each payment or the merged row; UNCLEAR, immaterial.

### 2.3 Header (`EDP-Common-1.xsd`) — CONFIRMED (X1)

`edp:Header` sequence: `taxpayer` (1) → `responseTo` (0..1) → `Workflow` (0..1) → `CustodianInfo` (0..1) → `domain` (0..1).

`taxpayer` (`taxPayerType`): choice of `taxNumber` (`TaxNumberType`: positiveInteger, pattern `[0-9]{8}`) or `vatNumber` (pattern `[A-Z][A-Z].+`); then `taxpayerType` (enumeration `FO` fizična oseba, `PO` pravna oseba, `SP` fizična oseba z dejavnostjo), `name`, `address1`, `address2`, `city`, `postNumber` (max 12 chars), `postName`, `municipalityName`, `birthDate` (xs:date), `maticnaStevilka`, `invalidskoPodjetje` (boolean), `resident` (boolean), `activityCode`, `activityName`, `countryID`, `countryName` — all optional.

`Workflow` (`workflowType`): `DocumentWorkflowID` (`DocumentIDType`: string, maxLength 1), `DocumentWorkflowName` (string).

Other common types present but unused here: `Decimal14_0Type`, `Decimal14_2Type` (`\d{1,14}(\.\d{1,2})?`), `NegativeDecimal14_0Type`, `NegativeDecimal14_2Type`, element `NER`, signature elements, `AttachmentList/ExternalAttachment` (`attachmentId` int?, `type`?, `filename`, `mimetype`, `hash` with required attribute `type`, `description`?).

### 2.4 Payer and source country for foreign shares — INFERRED / partly UNCLEAR

- Payer = the company (or fund) that distributes the dividend, not the broker. S9: »Davčni zavezanec vpiše podatke o izplačevalcu (… naziv, naslov oziroma sedež, država in davčna številka izplačevalca).«
- Source country: FURS says it is visible from the security identifier, "e.g. ISIN" (S10). For ADRs the ISIN prefix is the depositary's country (US) while the paying company is resident elsewhere; treaties allocate taxing rights to the state of which the paying company is resident (e.g. S25 art. 10). Which code FURS expects for ADRs is UNCLEAR. The country that actually levied the withholding tax is the one relevant for the credit (S12: »države, iz katere ste prejeli dividende in v kateri ste plačali davek«).

### 2.5 Exact XML produced by the FURS template (S11) — CONFIRMED

```xml
<?xml version="1.0" encoding="utf-8"?>
<Envelope xmlns="http://edavki.durs.si/Documents/Schemas/Doh_Div_3.xsd" xmlns:edp="http://edavki.durs.si/Documents/Schemas/EDP-Common-1.xsd">
<edp:Header>
<edp:taxpayer>
<edp:taxNumber>12345678</edp:taxNumber>
<edp:taxpayerType>FO</edp:taxpayerType>
</edp:taxpayer>
<edp:Workflow>
<edp:DocumentWorkflowID>O</edp:DocumentWorkflowID>
<edp:DocumentWorkflowName/>
</edp:Workflow>
<edp:domain>edavki.durs.si</edp:domain>
</edp:Header>
<edp:AttachmentList />
<edp:Signatures />
<body>
<Doh_Div>
<Period>2024</Period>
<EmailAddress>…</EmailAddress>
<PhoneNumber>…</PhoneNumber>
<ResidentCountry>SI</ResidentCountry>
<IsResident>true</IsResident>
<SelfReport>false</SelfReport>
<WfTypeU>false</WfTypeU>
</Doh_Div>
<Dividend><Date>YYYY-MM-DD</Date><PayerTaxNumber>…</PayerTaxNumber><PayerIdentificationNumber>…</PayerIdentificationNumber><PayerName>…</PayerName><PayerAddress>…</PayerAddress><PayerCountry>..</PayerCountry><Type>.</Type><Value>0.00</Value><ForeignTax>0.00</ForeignTax><SourceCountry>..</SourceCountry><ReliefStatement>…</ReliefStatement></Dividend>
</body></Envelope>
```

Template behaviour worth copying: an element is **omitted** when its cell is empty; `&` in name/address is escaped to `&amp;`; amounts are `ROUND(x,2)` with `.` as separator; the template's own data validation limits the year to 1990–2050, the tax number to exactly 8 characters and up to 4,995 dividend rows.

## 3. Rate and foreign-tax credit

### 3.1 Rate — CONFIRMED

ZDoh-2 art. 132(1) (S21): »Od dohodka iz kapitala iz 1. do 3. točke prvega odstavka 80. člena tega zakona se dohodnina izračuna in plača … po 25 % stopnji in se šteje kot dokončni davek.«
English: 25 %, final tax. (27.5 % for 2020–2021, S1.) FURS computes the tax and issues the decision; the software only reports gross income and foreign tax (S1 §3.3: decision by 30 April).

### 3.2 Credit mechanism — CONFIRMED (S21)

> Art. 136(1): »Rezident lahko od dohodnine, odmerjene po tem zakonu, odšteje znesek ustreznega dela dohodnine (… odbitek), ki jo je plačal od dohodkov z virom izven Slovenije …«
> Art. 137: »(1) Odbitek dohodnine od tujih dohodkov … ne sme preseči nižjega od: 1. zneska dohodnine od tujih dohodkov, ki je bil dokončen in dejansko plačan, ali 2. zneska dohodnine, ki bi ga bilo treba plačati po tem zakonu od tujih dohodkov, če odbitek ne bi bil možen. (2) Če ima Slovenija sklenjeno mednarodno pogodbo o izogibanju dvojnega obdavčevanja dohodka z drugo državo, se za dokončen tuji davek na dohodke iz te države šteje znesek tujega davka po stopnji, določeni v mednarodni pogodbi. (3) Če je znesek iz 1. točke … višji od zneska iz 2. točke …, se razlika ne more uveljavljati kot odbitek v naslednjih ali preteklih davčnih obdobjih.«
> Art. 138(1): »Zavezanec, ki uveljavlja odbitek … je dolžan davčnemu organu predložiti ustrezna dokazila glede davčne obveznosti izven Slovenije, zlasti znesek dohodnine, plačane od tujih dohodkov, osnovo za plačilo dohodnine ter dokazilo, da je bil znesek dohodnine dokončen in dejansko plačan.«
> Art. 139: »Če se zaradi sprememb, zlasti vračil tujega davka, spremeni odbitek, mora zavezanec v obdobju, ko je do spremembe prišlo, povečati dohodnino za znesek, ki je enak razliki med priznanim odbitkom in odbitkom, ki bi bil mogoč, če bi se sprememba upoštevala.«
> Art. 140: »… znesek odbitkov ne more preseči zneska dohodnine. Odbitki, ki presegajo znesek dohodnine, se ne morejo uveljavljati kot odbitki v prihodnjih ali preteklih davčnih letih.«

English summary:

1. The credit is the **lower of** (a) foreign tax that is final and actually paid and (b) the Slovenian tax on that income (25 % of the gross dividend).
2. With a treaty country, "final foreign tax" is **capped at the treaty rate**. Example: US shares, 30 % withheld because no W-8BEN → only 15 % is creditable; the other 15 % must be reclaimed from the US, not from FURS. With W-8BEN, 15 % withheld = 15 % credited, leaving 10 % payable in Slovenia.
3. Without a treaty: credit = actual final foreign tax, capped at 25 % of the dividend.
4. Excess credit is lost (no carry-forward or carry-back).
5. A later refund of foreign tax obliges the taxpayer to increase the tax "in the period when the change occurred" (art. 139).

FURS restatement (S6 §1.9): »Pri odmeri dohodnine od teh dohodkov v Sloveniji se rezidentom prizna odbitek tujega davka po stopnji, določeni v mednarodni pogodbi, pod pogojem, da znesek tujega davka ne presega zneska davka, ki bi ga bilo treba plačati po določbah ZDoh-2.«

Capital gains are different (S6 §1.9, S7): foreign tax on securities gains is not creditable — irrelevant here but note that IBKR withholding labelled against sales must not be put in Doh-Div.

Is the credit computed per dividend or in aggregate? Not stated. UNCLEAR (FURS performs the computation).

### 3.3 Proof required — CONFIRMED

S9: »Kadar davčni zavezanec uveljavlja odbitek davka, plačanega v tujini, so sestavni del napovedi tudi ustrezna dokazila glede davčne obveznosti izven Republike Slovenije, zlasti o znesku davka, plačanega v tujini, o osnovi za plačilo davka in o tem, da je znesek davka, plačan v tujini, dokončen in dejansko plačan.« Examples of attachments (S9 §6): »potrdilo o plačanem davku v tujini«.
English: evidence of the amount of foreign tax, its base, and that it is final and actually paid forms part of the return. In practice this is the broker's dividend/withholding report attached to the eDavki document; FURS does not name a specific document. Which IBKR report FURS accepts is SECONDARY/unknown.

### 3.4 Treaty table (27 requested jurisdictions)

Columns: MP reference = publication in *Uradni list RS – Mednarodne pogodbe* from S5 (list applicable in 2026) — CONFIRMED. Dividend rates = S4 table "na dan 1. 1. 2026" — CONFIRMED (the lowest rates are for qualifying corporate shareholders; a private investor gets the "all other cases" rate). Article/paragraph for portfolio dividends: "text" = I opened the Slovenian treaty text and read art. 10 (CONFIRMED); "inferred" = not opened, derived from the S4 rate structure and the standard OECD layout (INFERRED — verify before hard-coding). Interest = S4 table, art. 11(2) where the text was opened.

| ISO | Country | MP reference (S5) | Dividend rates (S4) | Portfolio rate | Art./para for portfolio dividends | Basis | Interest max (S4) |
|---|---|---|---|---|---|---|---|
| US | ZDA | 10/01 | 5; 15 | 15 % | 10. člen, 2. odstavek, pododstavek b | text (S25) | 5 % (art. 11(2), text) |
| GB | Velika Britanija in S. Irska | 12/08 | 15; 0 | 15 % | 10. člen, 2. odstavek, pododstavek a | text | 5 % (text) |
| DE | Nemčija | 22/06 (+ protokol 14/11) | 5; 15 | 15 % | 10(2)(b) | inferred | 5 % |
| FR | Francija | 4/05 | 15; 0 | 15 % | 10(2)(a) | text | 5; 0 (5 % art. 11(2), text) |
| NL | Nizozemska | 4/05 | 5; 15 | 15 % | 10(2)(b) | text | 5 % (text) |
| IE | Irska | 25/02 | 5; 15 | 15 % | 10(2)(b) | text | 5 % (text) |
| CH | Švica | 15/97 (+ protokola 5/13, 9/23) | 15; 0 | 15 % | 10(2) | inferred | 5; 0 |
| CA | Kanada | 6/01 | 5; 15 | 15 % | 10(2)(b) | text | 10 % (text) |
| JP | Japonska | 5/17 | 5 | 5 % | 10(2) | inferred | 5; 0 |
| CN | Kitajska | 13/95 | 5 | 5 % | 10(2) (single rate) | text | 10 % (text) |
| HK | Hong Kong | — no treaty in S5 | — | no treaty | — | S5 | — |
| AU | Avstralija | 13/24 — ratified, **not in force / not applied** in 2026 | — | no treaty applicable | — | S5 section II | — |
| ES | Španija | 6/02 | 5; 15 | 15 % | 10(2)(b) | text | 5 % (text) |
| IT | Italija | 8/02 | 5; 15 | 15 % | 10(2)(b) | inferred | 10 % |
| SE | Švedska | 13/21 (applies from 1 Jan 2022; old SFRJ treaty 7/81 ended 31 Dec 2021) | 5; 15 | 15 % | 10(2)(b) | inferred | 5 % |
| NO | Norveška | 7/09 | 0; 0; 15 | 15 % | 10(2)(c) | text | 5 % (text) |
| FI | Finska | 12/04 | 5; 15 | 15 % | **10. člen, 1. odstavek, pododstavek b** (rates are in paragraph 1; paragraph 2 gives exclusive taxation in Slovenia in a special case) | text | 5 % (text) |
| DK | Danska | 6/02 | 5; 5; 5; 15 | 15 % | 10(2)(d) | text | 5 % (text) |
| BE | Belgija | 5/99 | 5; 15 | 15 % | 10(2)(b) | text | 10 % (text) |
| LU | Luksemburg | 6/02 (+ protokol 6/14) | 5; 15 | 15 % | 10(2)(b) | text | 5 % (text) |
| AT | Avstrija | 4/98 (+ protokola 22/06, 6/12) | 5; 15 | 15 % | 10(2)(b) | text | 5; 0 (5 % text) |
| IL | Izrael | 15/07 | 5; 10; 15 | 15 % | 10(2)(c) | text | 5 % (text) |
| KR | Republika Koreja | 16/05 | 5; 15 | 15 % | 10(2)(b) | text | 5 % (text) |
| SG | Singapur | 16/10 | 5 | 5 % | 10(2) (single rate) | text | 5 % (text) |
| IN | Indija | 13/04 (+ protokol 16/16) | 5; 15 | 15 % | 10(2)(b) | text | 10 % (text) |
| TW | Tajvan | — no treaty in S5 | — | no treaty | — | S5 | — |
| BR | Brazilija | — no treaty in S5 | — | no treaty | — | S5 | — |
| HU | Madžarska (relevant for IBCE interest) | 16/05 | 5; 15 | 15 % | 10(2)(b) | text | 5 % (text) |

Treaty text sources ("text" rows): `https://www.gov.si/assets/ministrstva/MF/Davcni-direktorat/` + `KIDO/ZB_MLI_KIDO_SLO_-_ZK_slov.pdf` (GB), `KIDO/ZB_MLI_KIDO_SLO_-_FRA_slov.pdf` (FR), `KIDO/ZB-MLI-KIDO-SLO-NIZ-slov-v2.pdf` (NL), `KIDO/ZB-MLI-KIDO-SLO-IRS-slov.pdf` (IE), `KIDO/ZB-MLI-KIDO-SLO-KAN-slov-v2.pdf` (CA), `KIDO-2023/ZB-MLI-KIDO-SLOV-KIT-slov.pdf` (CN), `KIDO-2023/ZB-MLI-KIDO-SLO-SPA-slov.pdf` (ES), `KIDO/ZB-MLI-KIDO-SLO-NOR-slov-v2.pdf` (NO), `KIDO-2023/ZB-MLI-KIDO-SLO-FIN-slov.pdf` (FI), `KIDO/ZB-MLI-KIDO-SLO-DAN-slov.pdf` (DK), `KIDO/ZB-MLI-KIDO-SLO-BEL-slov-v2.pdf` (BE), `KIDO/ZB-MLI-KIDO-SLO-LUK-slov-v2.pdf` (LU), `KIDO/ZB_MLI_KIDO_SLO_-_AVST_slov.pdf` (AT), `KIDO/ZB_MLI_KIDO_SLO_-_IZR_slov.pdf` (IL), `KIDO-2021/ZB-MLI-KIDO-SLO-KOR-slov.pdf` (KR), `KIDO/ZB-MLI-KIDO-SLO-SIN-slov.pdf` (SG), `KIDO/Update-9-3-2020/ZB-MLI-KIDO-SLO-IND-slov.pdf` (IN), `KIDO-2022/ZB-MLI-KIDO-SLO-MAD-slov.pdf` (HU); US: S25.

Discrepancies with jamsix/ib-edavki's `relief-statements.xml` (SECONDARY data, community-maintained):

- **FI**: repo says "2c odstavek 10. člena"; the treaty text has the 15 % rate in paragraph **1(b)**.
- **JP**: repo says "2c"; FURS shows a single 5 % rate (S4). Treaty text not opened — verify.
- **CH**: repo string "15/97, 5/137" looks like a typo for the protocol "5/13".
- **GB**: repo "2. odstavek" is consistent but the precise reference is 2(a).
- **DK, ES, IT, SE, LU, KR, SG, HU** are missing from that file; **AT** that file says "2 odstavek" (text: 2(b)).

Sample treaty wording (US, S25, art. 10(2)): »… tako obračunani davek ne presega: a) 5 odstotkov bruto zneska dividend, če je upravičeni lastnik družba, ki ima neposredno v svoji lasti vsaj 25 odstotkov delnic z glasovalno pravico …; b) 15 odstotkov bruto zneska dividend v vseh drugih primerih.«

Special regimes inside treaties (e.g. REIT/RIC dividends under the US convention, exemptions for pension funds) were not analysed.

## 4. Reversals, corrections, later-year adjustments, negative amounts, short positions

| Question | Rule | Confidence |
|---|---|---|
| Negative amounts | Not allowed: »Znesek prejetih dividend mora biti večji od nič.« (S10, S12). The XSD type itself would accept a minus sign, the portal rule does not | CONFIRMED |
| Dividend booked and reversed by the broker in the same year (reversal + re-booking) | No FURS text. Income counts when paid or made available (art. 15(5)); a booking that is cancelled was not kept by the taxpayer. Netting the reversal against the original and reporting only the surviving payment is the reading consistent with the statute. jamsix/ib-edavki removes a dividend and its exact-negative reversal when both carry the same date and security | INFERRED / SECONDARY |
| Reversal booked in a later year than the original dividend | No rule found. Options: correct the earlier return (popravek before the decision is served; after that only through "Lastni dokument"/FURS reopening — S22) | UNCLEAR |
| Withholding-tax adjustment booked in a later year (refund of foreign tax) | Art. 139 ZDoh-2: the taxpayer must increase the tax "v obdobju, ko je do spremembe prišlo" by the difference in credit. FURS publishes no form field for this on Doh-Div; the procedure is UNCLEAR | CONFIRMED (obligation) / UNCLEAR (procedure) |
| Additional foreign tax withheld in a later year for an earlier dividend | No rule found | UNCLEAR |
| Which date does withholding tax belong to | Converted at the rate of the day the **dividend** was received (S9) and reported on the dividend's row | CONFIRMED |
| Dividends paid by the taxpayer on a short position | No deduction exists: the base is the dividend received (art. 91(1)), and Doh-Div has no expense field. Whether the payment affects the KDVP/IFI computation of the short trade was not researched here | INFERRED (not deductible on Doh-Div) / UNCLEAR (other treatment) |

## 5. Filing

### 5.1 Deadline — CONFIRMED / INFERRED

- Rule: by 28 February of the current year for the previous year (S1 §3.3, S9, S18; ZDavP-2 art. 326(1) as cited in S3).
- For 2025 income the FURS public call set **2 March 2026** because 28 Feb 2026 was a Saturday (S20). 28 Feb 2027 is a **Sunday**, so the last day for 2026 income should be **Monday 1 March 2027** — INFERRED by analogy; the FURS call for 2026 income is not yet published.
- FURS issues the assessment by 30 April (S1).
- Electronic filing is **mandatory** if more than five dividend payments were received in the year: »Davčni zavezanec napoved za odmero dohodnine od dividend vloži v elektronski obliki preko portala eDavki, če je v davčnem letu prejel več kot pet izplačil iz naslova dividend« (S9; same in S18, S20). CONFIRMED.
- Penalty for late/non-filing: fine of 250–400 EUR (ZDavP-2 art. 394 as cited on S18). CONFIRMED.

### 5.2 Document workflow / status

| Mechanism | Values | Source | Confidence |
|---|---|---|---|
| `edp:Header/edp:Workflow/edp:DocumentWorkflowID` (Doh-Div) | `O` = original (first filing); `P` = popravek (correction before the decision is issued) | S10: »Če napovedi še niste vložili, potem pod vrsto dokumenta pustite navedeno oznako O – original. Če ste napoved že vložili in jo želite do izdaje odločbe popraviti, potem vpišite oznako P – popravek. Vnos je obvezen.« | CONFIRMED |
| Other workflow letters | jamsix/ib-edavki writes `I` in its test mode. No FURS document found that defines `I` or any letter other than O/P for these forms | SECONDARY / UNCLEAR |
| Paper-form status field | 1 = vložitev po izteku roka (ZDavP-2 art. 62), 2 = samoprijava (art. 63), 3 = popravljanje že vložene napovedi, če odločba še ni bila vročena (art. 64); left empty for a first, timely filing | S8, S9 | CONFIRMED |
| XML `SelfReport`, `WfTypeU`, `SubseqSubmissDecision`, `SubseqSubmissProposal` | FURS template sets `SelfReport=false`, `WfTypeU=false`. Mapping of these flags to statuses 1/2 is not documented | S11 | UNCLEAR |
| After the decision has been served | The form can no longer be used; additional income is filed on paper or via eDavki "Lastni dokument" (category DAV, type "Vložitev napovedi (DOH-DIV, DOH-OBR, DOH-DHO, DOH-PREM) po izdaji odmerne odločbe/obvestila") | S22 | CONFIRMED |

### 5.3 Merging rows — CONFIRMED portal constraint

S12 (CSV instructions, Doh-Div):

> »Vnos ni obvezen, razen v primerih, ko je pri istem izplačevalcu iz tujine, v istem dnevu, izplačanih več posameznih dividend. Namreč, če je vpisana ista identifikacijska številka v istem dnevu za več zapisov, napovedi za dividende ni možno vložiti, ker vam bo sistem javil kritično napako. Da bi napoved lahko uspešno vložili, vam priporočamo vpis zaporednih številk (npr. v 1. zapis vpišete št. 1, v 2. zapis vpišete št 2...)«

English: if the same payer identification number appears on more than one record with the same date, the return cannot be submitted — the system reports a critical error. FURS's own workaround is to put sequential numbers into the identification-number field.
Consequences:

- Two rows with the same (`Date`, `PayerIdentificationNumber`) are rejected. Either merge them into one row (sum `Value` and `ForeignTax`) or give them different identification numbers.
- There is no legal rule that small dividends *must* or *may* be merged; merging per payer per day is a practical response to the portal check. Whether the check also considers `Type` or `SourceCountry` is not documented — UNCLEAR.
- What happens when the identification number is empty on several same-day rows of the same payer is not documented — UNCLEAR.

### 5.4 Import specifics and validation rules

Import path: eDavki → *Dokumenti → Uvoz* → choose the `.xml` file → *Prenesi datoteko* (S10 §4; S18). After import the document is opened in the portal, where attachments are added and the return is signed/submitted — the XML carries no signature (`<edp:Signatures />`).

Validation rules stated by FURS (S10, S12) — CONFIRMED:

1. Taxpayer tax number mandatory (8 digits).
2. Workflow O or P mandatory.
3. `Date` mandatory and inside the declared period.
4. `PayerName`, `PayerAddress`, `PayerCountry`, `Type`, `Value`, `SourceCountry` mandatory.
5. `Value` > 0.
6. `ForeignTax` mandatory unless payer country is SI; must be empty when payer country is SI; "may be smaller than" the dividend.
7. Same identification number twice on one date → critical error.
8. Relief statement ≤ 100 characters.
9. Country codes are 2-letter codes from the FURS code list (the template's hidden *Šifranti* sheet lists them, e.g. `AD`, `AE`, … and still contains `AN`).

Typical errors seen by users of the portal were not documented by FURS beyond: »Če ste pri pripravi datoteke storili napako, pa vam javi obvestilo glede napake.« No published list of error messages was found.

---

# INTEREST (Doh-Obr)

## 6. What is reported on Doh-Obr

### 6.1 Statutory definition — CONFIRMED (S21)

> Art. 81: »(1) Obresti po tem poglavju so obresti od posojil, obresti od dolžniških vrednostnih papirjev, obresti od denarnih depozitov pri bankah in hranilnicah ter drugih podobnih finančnih terjatev do dolžnikov, dohodek iz oddajanja v finančni najem, dohodek iz življenjskega zavarovanja ter dohodek, ki ga zavezanec doseže na podlagi delitve prihodkov investicijskega sklada v obliki obresti.
> (2) Kot obresti se po tem poglavju obdavčuje vsako nadomestilo, ki ne predstavlja vračila glavnice iz finančno dolžniškega razmerja, vključno z nadomestili za tveganje ali za zmanjšanje vrednosti glavnice … Kot obresti se obdavčujejo tudi diskonti, bonusi, premije in podobni dohodki iz finančno dolžniškega razmerja ali dogovora, ki se nanaša na finančno dolžniško razmerje. …
> (6) … obresti, dosežene na podlagi sredstev INR …, obdavčijo, kot je določeno v poglavju 6.4 Dohodek z INR.«
> Art. 83: »Davčna osnova so dosežene obresti, če ni s tem zakonom drugače določeno.«

When received (S1 §2.2): »Obresti so dosežene, ko so prejete. To pomeni, ko so izplačane ali kako drugače dane na razpolago fizični osebi v davčnem letu, ki je enako koledarskemu.« CONFIRMED. For IBKR this means the date the interest is credited, not the accrual period (INFERRED).

### 6.2 Item-by-item

| Item | Treatment | Confidence | Basis |
|---|---|---|---|
| Interest on cash balances paid by Interactive Brokers | Taxable interest, declared on **Doh-Obr (DOHKAP št. 1)**, 25 %, **no 1,000 EUR exemption** | CONFIRMED | S1 Q20, Q24 (quotes below) |
| Bond coupons | Interest; base = coupon received (art. 87: »Davčna osnova od obresti, doseženih z unovčitvijo kupona za izplačilo obresti, so dosežene obresti.«). Foreign-source coupons are assessed on the basis of the taxpayer's return | CONFIRMED | S21 art. 87; S3 §a2 |
| Gain on sale of a bond or T-bill (price difference) | Not taxed with income tax | CONFIRMED | S23: »Med izvedene finančne instrumente ne sodijo tisti dolžniški vrednostni papirji, pri katerih »glavni« donos imetniki dosegajo v obliki obresti (obveznice, zakladne menice). Obresti so v tem primeru obdavčene po ZDoh-2, od morebitnega dobička, ki ga imetniki dosegajo z odsvojitvijo, pa se dohodnina ne plača.« S1 §4.2: »Za vrednostne papirje se ne štejejo dolžniški vrednostni papirji.« |
| Accrued interest **received** when selling a coupon bond | No explicit FURS text. Art. 81(2) taxes "any compensation that is not a return of principal from a financial debt relationship", which would cover it; art. 87 only addresses coupon redemption | UNCLEAR |
| Accrued interest **paid** when buying a coupon bond | No deduction is provided: the buyer is taxed on the full coupon (art. 87; art. 83) | INFERRED (no deduction rule exists) / FURS silent |
| Discount on T-bills and zero-coupon bonds | Interest, taxed at sale before maturity or at redemption; base = interest accrued from acquisition date to disposal/redemption date, by the constant-yield method — see 6.3 | CONFIRMED | S21 art. 88; S2 |
| Securities-lending income (IBKR Stock Yield Enhancement Program) | **UNCLEAR.** No FURS text found. Candidates: interest under art. 81(2) (a payment from a debt-type arrangement) or "drug dohodek" (art. 105). IBKR itself calls it interest and says it is outside Irish withholding | UNCLEAR / SECONDARY |
| Distributions of money-market funds | **Interest** (Doh-Obr type 7), not deposit interest, no 1,000 EUR exemption; reinvested amounts are still declared, and create new fund units for KDVP | CONFIRMED | S1 Q18, Q18a |
| Distributions of bond funds / bond ETFs | Interest (type 7) only if the distribution is "in the form of interest"; otherwise dividend (Doh-Div type 4). No FURS criterion | UNCLEAR | S1 Q12 |
| Interest earned inside an INR account | Not Doh-Obr | CONFIRMED | art. 81(6) |
| Late-payment interest etc. | Not relevant for broker data (S1 Q17) | — |

FURS on Interactive Brokers interest (S1):

> Q20: »Dosežene obresti je potrebno napovedati na Napoved za odmero dohodnine od obresti (razen od obresti na denarne depozite pri bankah in hranilnicah, ustanovljenih v Republiki Sloveniji in drugih državah članicah EU) (DOHKAP št. 1) do 28. februarja tekočega leta za obresti, dosežene v preteklem letu. Navedene obresti se ne štejejo za obresti, opredeljene v 133. členu ZDoh-2, ker niso dosežene pri banki in hranilnici ustanovljeni v Sloveniji ali v državi članici EU. Enako velja tudi za obresti, dosežene pri Interactive Brokers.«
> Q24 (institutions that are not banks, expressly naming »Interacitve Broker Central Europe Zrt. Iz Madžarska, Interacitve Brokers Ireland Limited iz Irske«): »Od zneska obresti, doseženih pri navedenih institucijah, se izračuna in plača dohodnina po stopnji 25 %, ki se šteje za dokončen davek. Dosežene obresti je potrebno napovedati na Napoved za odmero dohodnine od obresti … (DOHKAP št. 1) … Navedene obresti NISO dosežene pri bankah in hranilnicah, ustanovljenih v Sloveniji in EU, zato za te obresti NE VELJA oprostitev dohodnine od seštevka davčnih osnov v višini 1.000 eurov, ki so opredeljene v 133. členu ZDoh-2.«

English: interest paid by Interactive Brokers (IBCE, IBIE) is declared on Doh-Obr, taxed at 25 % as a final tax, and the 1,000 EUR allowance does not apply because the broker is not a bank established in Slovenia or the EU.

Exemptions and thresholds — CONFIRMED:

- Art. 133 (S21): the 1,000 EUR reduction applies only to the sum of (1) interest on deposits »pri bankah in hranilnicah, ustanovljenih v skladu s predpisi v Republiki Sloveniji, ter pri bankah in hranilnicah drugih držav članic EU« and (2) retail Republic of Slovenia bonds issued 2024–2026. That income goes on a *different* return (Doh-Obr-DD / "obresti na denarne depozite"), not on Doh-Obr.
- Doh-Obr has **no minimum threshold**: every amount is declarable (no de-minimis rule appears in art. 81–89 or in S14).
- Art. 82 pt 2 (interest on a transaction account up to the sight-deposit rate) applies to accounts with a payment-service provider; FURS refused it for a broker-type account (S1 Q22, Trade Republic). For IBKR accounts: not applicable — INFERRED.

### 6.3 Discounted debt securities (T-bills, zero-coupon bonds) — CONFIRMED rule, UNCLEAR mechanics

ZDoh-2 art. 88 (S21):

> »(1) Davčna osnova od obresti, doseženih ob odsvojitvi diskontiranega dolžniškega vrednostnega papirja pred dospelostjo papirja ali pri odkupu diskontiranega dolžniškega vrednostnega papirja pred ali ob dospelosti papirja, so obresti, obračunane za obdobje od dneva pridobitve do dneva odsvojitve ali odkupa … (2) Za diskontirani dolžniški vrednostni papir … se šteje tudi brezkuponski dolžniški vrednostni papir. (3) Višina obresti iz prvega odstavka tega člena se določi po metodi enakomernega (konstantnega) donosa. (4) Za odkup … se šteje tudi unovčitev …«

FURS explanation (S2): »Davčna osnova od obresti od zakladnih menic je tako enaka obrestim, obračunanim oziroma »natečenim« v obdobju imetništva zakladne menice, ne glede na nabavno oziroma prodajno ceno zakladne menice, če je ta pridobljena oziroma odsvojena na sekundarnem trgu.«

FURS worked example (S2): 12-month bill, nominal 1,000.00, auction price 965.07, discount 34.93, life 364 days. Bought at auction and sold after 344 days: `34.93 × 344 / 364 = 33.01` EUR base. Bought on the secondary market and held 20 days to maturity: `34.93 × 20 / 364 = 1.92`. Bought and sold on the secondary market, 162 days: `34.93 × 162 / 364 = 15.55`.

Consequences for the specification:

- The base is the **original issue discount pro-rated over the holding period**, not sale price minus purchase price.
- Inputs needed: issue price (or issue discount), issue date, maturity date, nominal, acquisition date, disposal date. IBKR trade reports do not carry the issue price/date — the user must supply them (INFERRED).
- The holding period in the FURS example runs from the acquisition day to the day **before** the sale/maturity day inclusive ("od 29. 9. 2019 do vključno 7. 9. 2020: 344 dni").
- The statute says "constant yield method" while the FURS example is a straight-line day count (equivalent for a bill under one year; for multi-year zero-coupon bonds the two differ). UNCLEAR which FURS expects for long zero-coupon bonds.
- The income is declared in the year of sale/redemption (S2 §4).
- Which type code to use (2 or 8) is UNCLEAR — see 7.2.

## 7. Doh-Obr fields

### 7.1 XSD reference — `Doh_Obr_2.xsd` (CONFIRMED, X1)

Namespace `http://edavki.durs.si/Documents/Schemas/Doh_Obr_2.xsd`, `elementFormDefault="qualified"`.

`Envelope` sequence: `edp:Header` (1) → `edp:AttachmentList` (0..1) → `edp:Signatures` (1) → `body` (1).
`body` sequence: `edp:bodyContent` (**required**, empty element) → `Doh_Obr` (1) → `SubseqSubmissDecision` (0..1) → `SubseqSubmissProposal` (0..1).
Differences from Doh-Div: `edp:bodyContent` is required here; `Interest` rows are **children** of `Doh_Obr`; the workflow ID is a child of `Doh_Obr` (the FURS template does not write `edp:Workflow` in the header for this form).

`Doh_Obr` (sequence; all minOccurs 0):

| # | Element | Type | Documentation / FURS template value |
|---|---|---|---|
| 1 | `SelfReport` | xs:boolean | template `false` |
| 2 | `WfTypeU` | xs:boolean | template `false` |
| 3 | `Notes` | xs:string | — |
| 4 | `Period` | xs:string | Obdobje (year) |
| 5 | `DocumentWorkflowID` | `edp:DocumentIDType` (string, maxLength 1) | Vrsta dokumenta – šifra; `O` / `P` |
| 6 | `Email` | xs:string | Elektronski naslov zavezanca |
| 7 | `TelephoneNumber` | xs:string | Telefonska številka zavezanca |
| 8 | `ResidentOfRepublicOfSlovenia` | xs:boolean | Rezident Republike Slovenije; template `true` |
| 9 | `Country` | xs:string | Država rezidentstva; template `SI` |
| 10 | `Interest` | 0..∞ | rows, below |
| 11 | `Reduction` | 0..1 | **non-residents only** (section 5 of the paper form) |
| 12 | `Attachment` | 0..∞ (untyped) | Priloge |
| 13 | `CustodianNotes` | xs:string | custodian use |
| 14 | `CustodianSubmitDate` | xs:date | custodian use |

`Interest` (sequence; all minOccurs 0):

| # | Element | Type | XSD documentation |
|---|---|---|---|
| 1 | `Date` | xs:date | Datum prejema obresti |
| 2 | `TaxNumber` | **xs:int** | Davčna številka izplačevalca obresti (Slovenian payers only) |
| 3 | `IdentificationNumber` | `typeText30` (string, **maxLength 30**) | Identifikacijska številka izplačevalca obresti |
| 4 | `Name` | xs:string | Naziv izplačevalca obresti |
| 5 | `Address` | xs:string | (XSD documentation mistakenly repeats "Naziv izplačevalca obresti"; it is the address) |
| 6 | `Country` | xs:string | Država izplačevalca obresti |
| 7 | `Type` | xs:string | Šifra vrste obresti |
| 8 | `Value` | `Decimal12_2Type` | Znesek obresti (v EUR) |
| 9 | `ForeignTax` | `Decimal12_2Type` | Tuji davek (v EUR) |
| 10 | `Country2` | xs:string | Država vira |
| 11 | `ReliefStatement` | `typeText100` (string, **maxLength 100**) | Uveljavljam oprostitev po mednarodni pogodbi |

`Decimal12_2Type`: xs:decimal with pattern `\d{1,12}(\.\d{1,2})?` — **no sign** (negative values are schema-invalid), 1–12 integer digits, optional `.` plus 1–2 decimals, no thousands separators.
Other simple types: `typeText100` (maxLength 100), `typeText30` (maxLength 30), `typeText20` (maxLength 20, defined but unused).

`Reduction` (non-resident treaty claim): `Paragraph`, `Article`, `Country1` (between Slovenia and …), `Country2` (I am resident of …), `Country3`, `CompetentAuthorityOfCertificateOfResidency` (all xs:string), `DateOfCertificateOfResidency` (xs:date), `Country4`, `Country5` (xs:string). Not used for a Slovenian resident (S13: »izpolni samo zavezanec, ki je označil, da ni rezident RS«).

`SubseqSubmissDecision` / `SubseqSubmissProposal`: identical to Doh-Div.

FURS template XML (S16) — CONFIRMED:

```xml
<?xml version="1.0" encoding="utf-8"?>
<Envelope xmlns="http://edavki.durs.si/Documents/Schemas/Doh_Obr_2.xsd" xmlns:edp="http://edavki.durs.si/Documents/Schemas/EDP-Common-1.xsd">
<edp:Header>
<edp:taxpayer>
<edp:taxNumber>12345678</edp:taxNumber>
<edp:taxpayerType>FO</edp:taxpayerType>
</edp:taxpayer>
<edp:domain>edavki.durs.si</edp:domain>
</edp:Header>
<edp:AttachmentList />
<edp:Signatures />
<body>
<edp:bodyContent/>
<Doh_Obr>
<SelfReport>false</SelfReport>
<WfTypeU>false</WfTypeU>
<Period>2024</Period>
<DocumentWorkflowID>O</DocumentWorkflowID>
<Email>…</Email>
<TelephoneNumber>…</TelephoneNumber>
<ResidentOfRepublicOfSlovenia>true</ResidentOfRepublicOfSlovenia>
<Country>SI</Country>
<Interest><Date>YYYY-MM-DD</Date><TaxNumber>…</TaxNumber><IdentificationNumber>…</IdentificationNumber><Name>…</Name><Address>…</Address><Country>..</Country><Type>.</Type><Value>0.00</Value><ForeignTax>0.00</ForeignTax><Country2>..</Country2><ReliefStatement>…</ReliefStatement></Interest>
</Doh_Obr></body></Envelope>
```

### 7.2 Field semantics (S14 paper instructions, S15 XML instructions, S17 CSV instructions)

| Field | Rule | Quote | Confidence |
|---|---|---|---|
| `Date` | Date the interest was received; inside the period; mandatory | S15: »Vpišite datum prejema obresti. Datum mora biti znotraj obdobja, za katerega oddajate napoved … Vnos je obvezen.« | CONFIRMED |
| `TaxNumber` | Slovenian payer only; empty for foreign payer | S15: »Če izplačevalec obresti ni iz Slovenije, vnos davčne številke izplačevalca obresti ni obvezen – pustite prazno.« | CONFIRMED |
| `IdentificationNumber` | Number used for tax purposes in the payer's country; ≤ 30 chars; duplicate (same number + same date) → critical error | S14: »… številka, ki se uporablja za davčne namene v državi rezidentstva izplačevalca dohodka (davčna številka ali druga identifikacijska številka). Podatek o tej številki ni obvezen.« S17: »… če je vpisana ista identifikacijska številka v istem dnevu za več zapisov, napovedi za obresti ni možno vložiti, ker vam sistem javlja kritično napako.« | CONFIRMED |
| `Name`, `Address`, `Country` | Mandatory; country = 2-letter code | S15 | CONFIRMED |
| `Type` | Mandatory code (table below) | S15 | CONFIRMED |
| `Value` | Gross interest in EUR, 2 decimals, > 0 | S15: »Vnesite bruto znesek prejetih obresti v EUR, zaokrožen na dve decimalni mesti. Znesek prejetih obresti mora biti večji od nič.« | CONFIRMED |
| `ForeignTax` | Foreign tax in EUR; mandatory unless payer country = SI (then must be empty) | S15: »Znesek tujega davka je lahko manjši od zneska obresti. Vnos je obvezen, razen v primeru, ko je v polju "Država izplačevalca obresti" vpisana država Slovenija …« | CONFIRMED |
| `Country2` | Source country, 2-letter code, mandatory; may differ from payer country | S15: »Vpišite dvomestno oznako države vira prejetih obresti. Država vira je lahko enaka ali pa se razlikuje od države izplačevalca obresti. Država vira je razvidna iz oznake za obresti (npr. ISIN). Vnos je obvezen.« | CONFIRMED |
| `ReliefStatement` | Paragraph and article of the treaty; optional; ≤ 100 chars (same DA/NE conflict as Doh-Div) | S14, S17 | CONFIRMED / conflict |
| `ResidentOfRepublicOfSlovenia` | `true` for a Slovenian tax resident; with `Country` = `SI` | S13 ("Država rezidentstva"), S16 | CONFIRMED |

Type codes (S14; identical list in S15 and the template's code sheet) — CONFIRMED. There is **no code 10**.

| Code | Meaning (SL) | English |
|---|---|---|
| 1 | Obresti od posojil | loan interest |
| 2 | Obresti od dolžniških vrednostnih papirjev, vključno z zamenljivimi dolžniškimi vrednostnimi papirji | interest on debt securities |
| 3 | Obresti na denarne depozite pri bankah in hranilnicah, ki niso ustanovljene v Republiki Sloveniji ter v drugih državah članicah EU | deposits with non-SI/non-EU banks |
| 4 | Obresti od podobnih finančnih terjatev do dolžnikov | similar financial claims |
| 5 | Dohodek iz oddajanja v finančni najem | finance lease |
| 6 | Dohodek iz življenjskega zavarovanja | life insurance |
| 7 | Dohodek, dosežen na podlagi delitve prihodkov investicijskega sklada v obliki obresti | fund distributions in the form of interest |
| 8 | Nadomestila, diskonti, bonusi, premije, ki se obdavčujejo kot obresti | compensation, discounts, bonuses, premiums |
| 9 | Dohodek iz dodatnega pokojninskega zavarovanja … in dohodek iz prostovoljnega pokojninskega zavarovanja | pension insurance |
| 11 | Nadomestilo, ki ga upravljavec premoženja zagotovi … | asset-manager guarantee payment |
| 12 | Obresti, dosežene z odstopom ali poplačilom terjatve, prevzete od upnika ali prevzemnika | assigned/repaid claims |

Which code for which IBKR item:

| Item | Code | Confidence |
|---|---|---|
| Bond coupons | 2 | INFERRED (direct match of wording) |
| Money-market fund distributions | 7 | CONFIRMED (S1 Q18: taxed as »obresti, dosežene na podlagi delitve prihodkov investicijskega sklada v obliki obresti«) |
| Broker cash-balance interest | FURS does not name a code. **4** matches the statutory wording "druge podobne finančne terjatve do dolžnikov"; **3** would require the payer to be a bank (IBIE is an investment firm, and Irish — an EU state). jamsix/ib-edavki writes **2**, which describes debt securities and does not fit | UNCLEAR (recommendation 4 is an inference) |
| T-bill / zero-coupon discount | 2 (interest on a debt security) or 8 ("diskonti"). FURS does not say | UNCLEAR |
| Securities-lending income, if treated as interest | 4 or 8 | UNCLEAR |

The code does not change the tax (all are taxed at 25 % under art. 132).

Currency conversion — CONFIRMED (S14): »Pridobljeni dohodek v tuji valuti se preračuna v eure po tečaju, ki ga objavlja Banka Slovenije in velja na dan pridobitve dohodka.« and »Znesek tujega davka v tuji valuti se preračuna v eure po tečaju, ki ga objavlja Banka Slovenije in velja na dan pridobitve obresti.« Statute: art. 16(6).

## 8. Fees, negative interest, netting

| Question | Rule | Confidence |
|---|---|---|
| Is debit interest (margin loan interest) deductible from interest income? | No. The base is the interest received (art. 83); chapter III.6.1 contains no cost deduction; the form requires each amount to be > 0 and gross (»bruto znesek«) | INFERRED from statute and form; FURS does not address margin interest explicitly |
| Borrow fees, broker fees | Same — no deduction on Doh-Obr | INFERRED |
| Negative rows | Not allowed (`Decimal12_2Type` has no sign; »večji od nič«) | CONFIRMED |
| May credit and debit interest be netted? | No basis for netting positive interest with interest paid. Note: jamsix/ib-edavki pulls both "Broker Interest Received" and "Broker Fees" cash transactions into the interest set and sums everything booked on one day, which nets same-day fees against interest; no source supports that | INFERRED / SECONDARY |
| May several positive interest payments be merged? | No legal rule. Portal constraint: same identification number on the same date twice → critical error (S17). Merging per payer per day (sum of value and tax) satisfies it. Payments in different currencies on the same day should each be converted at that day's rate and then summed (INFERRED) | CONFIRMED (constraint) / INFERRED (handling) |
| Correction of a prior interest payment by the broker | No rule found; same reasoning as for dividends (section 4) | UNCLEAR |

## 9. Rate, credit, deadline, workflow, import

| Topic | Rule | Source | Confidence |
|---|---|---|---|
| Rate | 25 % final tax (27.5 % for 2020–2021) | S21 art. 132(1); S1 §2.5 | CONFIRMED |
| Foreign-tax credit | Same articles 136–140 as for dividends; treaty cap per art. 137(2); FURS: »se rezidentom prizna odbitek tujega davka po stopnji, določeni v mednarodni pogodbi« | S21; S4 §2.3 | CONFIRMED |
| Proof | »… ustrezna dokazila glede davčne obveznosti izven Republike Slovenije, zlasti o znesku davka, plačanega v tujini, o osnovi za plačilo davka in o tem, da je znesek davka, plačan v tujini, dokončen in dejansko plačan.« | S14 | CONFIRMED |
| Treaty interest rates | See last column of 3.4. Ireland 5 % (art. 11(2), MP 25/02); Hungary 5 % (MP 16/05); USA 5 % (MP 10/01); UK 5 % (MP 12/08) | S4, treaty texts | CONFIRMED |
| Irish withholding on IBIE cash interest | IBKR states that IBIE must withhold Irish tax of 20 % on credit interest paid to natural persons unless a treaty exemption/reduction was obtained (Form 8-3-6), with reclaim via Irish Revenue Form IC7; SYEP interest and bond coupons are outside that withholding. For a Slovenian resident only 5 % is creditable in Slovenia; the excess must be reclaimed in Ireland | IBKR FAQ (section 10 links) + art. 137(2) | SECONDARY (IBKR) + CONFIRMED (cap) |
| Deadline | 28 February of the following year; for 2026 income Monday **1 March 2027** by inference (28 Feb 2027 is a Sunday). Decision by 30 April | S1 §2.6; S14; S20 | CONFIRMED / INFERRED |
| Mandatory e-filing | More than five interest payments in the year | S14: »… vloži v elektronski obliki preko portala eDavki, če je v davčnem letu prejel več kot pet izplačil iz naslova obresti« | CONFIRMED |
| Workflow | `Doh_Obr/DocumentWorkflowID`: `O` original, `P` popravek (S15). Paper statuses 1/2/3 as for Doh-Div (S13, S14) | S15, S16 | CONFIRMED |
| Import | *Dokumenti → Uvoz*, same procedure as Doh-Div (S15 §4) | S15 | CONFIRMED |
| Wrong form | Deposit interest from SI/EU banks belongs on the separate deposits return, »in ne na tem obrazcu« | S14 §1 | CONFIRMED |
| Typo in FURS instructions | S14 says the extra table for assigned claims is for code "11", the heading of the code list gives that income as code 12 | S14 | CONFIRMED (inconsistency; irrelevant for broker data) |

## 10. Interactive Brokers entities

### 10.1 Which entity pays the interest

- The payer of cash-balance interest is the IB entity that carries the client's account. FURS itself names »Interactive Broker Central Europe Zrt.« (Hungary) and »Interactive Brokers Ireland Limited« (Ireland) as such payers (S1 Q24) — CONFIRMED that these are treated as the payers.
- IBKR: »Interactive Brokers Ireland Limited (IBIE) and Interactive Brokers Central Europe Zrt. (IBCE) merged into a single Irish-licensed entity on 1 August 2024. All formerly IBCE clients are automatically IBIE clients as of this date.« — https://www.interactivebrokers.com/support/faq/content/interactive-brokers-group-inc-has-1409391886 — SECONDARY (company statement, read directly).
  Consequence: for tax year 2026 a Slovenian retail client's payer is IBIE (payer country and source country `IE`) unless the account is still carried by another entity. Interest credited up to 31 July 2024 on an IBCE account had payer IBCE (`HU`).
- jamsix/ib-edavki reads the entity from the Flex report (`ibEntity`) and maps codes `IB-UK`, `IB-CE`, `IB-IE`, `IB-LUX`, `IBLLC-US` — SECONDARY.

### 10.2 Entity data

| Entity | Registration / identifiers | Address | Source and confidence |
|---|---|---|---|
| Interactive Brokers Ireland Limited (IBIE) | Companies Registration Office (CRO) no. **657406**; Central Bank of Ireland ref. C423427 | North Dock One, 91/92 North Wall Quay, Dublin 1 D01 H7V7, Ireland | IBKR website legal footer, https://www.interactivebrokers.ie/en/home.php (read 2026-12-08) — SECONDARY (company's own statement of official register data). jamsix/ib-edavki's `ib-affiliates.xml` still has the former address "10 Earlsfort Terrace, Dublin 2 D02 T380" — outdated |
| Interactive Brokers Central Europe Zrt. (IBCE) — merged into IBIE 1 Aug 2024 | Hungarian company register no. (cégjegyzékszám) **01-10-141029** | 1075 Budapest, Madách Imre út 13-14., A. épület V. emelet | Magyar Nemzeti Bank decision as returned by web search (document https://alk.mnb.hu/data/cms2611969/keksz_36905221.pdf not opened by me) — SECONDARY. Do not confuse with "Interactive Brokers Hungary Kft." (01-09-869905) |
| Interactive Brokers (U.K.) Limited | Companies House no. **03958476**; FCA register no. 208159 | 20 Fenchurch Street, Floor 12, London EC3M 3BY | IBKR website legal footer — SECONDARY. Repo has the former address "Level 20 Heron Tower, 110 Bishopsgate, London EC2N 4AY" |
| Interactive Brokers LLC | Repo value `133863700` (US EIN 13-3863700) — not verified against an official register | One Pickwick Plaza, Greenwich, CT 06830 USA | Address: IBKR legal footer — SECONDARY; EIN: repo only — SECONDARY/unverified |
| Interactive Brokers Luxembourg SARL | Repo value `B229091` (RCS Luxembourg) — not verified | 4 rue Robert Stumper, L-2557 Luxembourg (repo) | SECONDARY/unverified |

Not found: the Irish, Hungarian, UK or Luxembourg **tax** identification numbers of these entities. The numbers above are company-register numbers. FURS asks for »številka, ki se uporablja za davčne namene … (davčna številka ali druga identifikacijska številka)« and says the field is not mandatory on the paper form (S14), so a register number is acceptable as "other identification number" only by inference.

IBKR pages on Irish interest withholding (SECONDARY): https://www.interactivebrokers.com/support/faq/content/faqs-irish-withholding-tax-1146111704 , https://www.interactivebrokers.com/support/faq/content/information-irish-interest-withholding-1146112100 , https://www.interactivebrokers.com/support/faq/content/irish-tax-withholding-reclaim-process-1146113108 (content taken from search-result extracts; the pages themselves render through JavaScript and were not read in full).

---

## 11. Open questions / ambiguities

Ordered by impact on the specification.

1. **Payment in lieu of dividends.** No FURS guidance. Dividend (Doh-Div), other income (art. 105, different return and progressive taxation), or something else? jamsix/ib-edavki treats it as a type-1 dividend. Also unresolved: whether tax withheld on PIL is creditable as dividend tax.
2. **Securities-lending income (SYEP).** No FURS guidance. Interest (Doh-Obr; which code) or other income?
3. **`ReliefStatement` content.** Three FURS texts disagree: paper/CSV instructions want "številka odstavka in člena" (≤ 100 chars), the XML instruction says "DA/NE". In addition the column is worded as claiming *exemption* (»oprostitev plačila dohodnine«), whereas ordinary portfolio dividends get a *credit* via the foreign-tax column; FURS does not say whether the treaty reference must be filled for the credit to be granted. Whether the MP number (e.g. "10/01") belongs in the text is not specified by FURS — the form asks only for paragraph and article; jamsix/ib-edavki writes e.g. "10/01, 2b odstavek 10. člena".
4. **Foreign tax above the treaty rate.** Should `ForeignTax` carry the amount actually withheld (FURS caps it) or the treaty-capped amount? The instructions say "znesek plačanega tujega davka"; art. 137(2) caps the credit. Not stated which the portal expects.
5. **Type code for broker cash interest** (2 in jamsix/ib-edavki, 4 by statutory wording, 3 if the payer were a bank). FURS names the form but not the code.
6. **Bond ETF / bond fund distributions:** interest (Doh-Obr 7) or dividend (Doh-Div 4)? FURS gives no criterion beyond the money-market example. Same question for which ETFs/ETNs/ETCs count as "investicijski sklad" (type 4) versus ordinary shares (type 1).
7. **Stock dividends / scrip** — dividend in kind at market value (art. 90(3)) or zero-basis shares from a capital increase (art. 98(4))? And **return-of-capital** labels in broker reports — dividend, or reduction of capital (KDVP)?
8. **Accrued interest on coupon-bond trades** — taxable when received on a sale? Any relief for accrued interest paid on purchase? No FURS text.
9. **Discount securities** — exact method for long-dated zero-coupon bonds (constant yield vs. the straight-line day count in the FURS example); type code (2 or 8); the user must supply issue price/date, which IBKR does not report.
10. **Source country for ADRs/GDRs** — ISIN prefix (FURS hint) or residence of the issuer (treaty logic)?
11. **Duplicate rule details** — is the critical error keyed on (date, identification number) only, or also on type/source country? What happens with an empty identification number on several same-day rows? Is the foreign identification number mandatory (XML instruction) or optional (paper instruction)?
12. **`PayerIdentificationNumber` length** — the XSD has no limit for Doh-Div (30 for Doh-Obr). jamsix/ib-edavki truncates to 12 characters; the reason (presumably a portal validation) is undocumented.
13. **`SelfReport`, `WfTypeU`, `SubseqSubmiss*`** — mapping to paper statuses 1/2 is undocumented; the workflow letter `I` used by jamsix/ib-edavki's test mode is undocumented.
14. **Later-year corrections** — reversals of a prior-year dividend/interest, foreign-tax refunds received later (art. 139 obligation exists, procedure not described), additional foreign tax charged later.
15. **Exchange rate on non-publication days** — FURS says "rate valid on the day of receipt"; the fallback for weekends/holidays is not specified.
16. **Short-position dividend payments, ADR fees, margin interest** — no deduction on Doh-Div/Doh-Obr by the wording of arts. 83 and 91; FURS has no explicit statement, and any effect on other returns (KDVP/IFI) was outside this research.
17. **Deadline for 2026 income** — 1 March 2027 is inferred; confirm when FURS publishes the public call (expected early February 2027).
18. **Treaty article/paragraph for DE, CH, JP, IT, SE** — inferred from the FURS rate table, treaty texts not opened. Special treaty rules (REIT/RIC dividends, pension funds) not analysed.
19. **ZDavP-2 text** not retrieved; articles 325, 326, 329.b, 394 are cited only through FURS documents.
20. **IB entity tax numbers** — only company-register numbers were found; IBCE data and the IBKR Irish-withholding details come from search extracts, not from the registers themselves.
