# ib-edavki

Pretvori poročila Interactive Brokers (IBKR Activity Flex) v XML datoteke za uvoz v eDavke:

* **Doh-KDVP** – dobiček od odsvojitve vrednostnih papirjev in investicijskih kuponov (delnice, ETF, skladi; dolge in kratke pozicije),
* **D-IFI** – dobiček od odsvojitve izvedenih finančnih instrumentov (opcije, terminske pogodbe, CFD, certifikati),
* **Doh-Div** – dividende,
* **Doh-Obr** – obresti (obresti IBKR, posojanje vrednostnih papirjev – SYEP, kuponi obveznic, zakladne menice).

Zneski se preračunajo v EUR po referenčnem tečaju Banke Slovenije na dan posla. Vsaka vrstica napovedi je pojasnjena v
poročilu `porocilo.csv` / `porocilo.html` (cena v izvirni valuti, tečaj in njegov datum, vrednost v EUR, izvorne
transakcije IBKR, uporabljeno pravilo), kar olajša odgovor na morebitno vprašanje FURS.

> **Izjava o omejitvi odgovornosti.** Davki so resna stvar. Orodje uporabljamo za lastne napovedi in je preizkušeno, a
> napak ne moremo izključiti. Za pravilnost napovedi ste odgovorni sami. Kjer predpisi niso jasni, orodje uporabi
> razlago, opisano v [docs/spec/08-open-questions.md](docs/spec/08-open-questions.md), in na to opozori.

## Namestitev

Potrebujete [Python 3.12 ali novejši](https://www.python.org/downloads/).

```
python3 -m venv ~/ib-edavki-venv
~/ib-edavki-venv/bin/pip install git+https://github.com/nikegp/ib-edavki.git
~/ib-edavki-venv/bin/ib-edavki --version
```

## Nastavitev poročila v IBKR (Flex Query)

V meniju **Performance & Reports → Flex Queries** ustvarite novo *Activity Flex Query* (format XML) z razdelki:

| Razdelek | Kaj izbrati |
|---|---|
| Account Information | Account ID, IB Entity |
| Trades | Options: **Executions** in **Closed Lots**; vsi stolpci (Select All) |
| Option Exercises, Assignments and Expirations | vsi stolpci |
| Corporate Actions | vsi stolpci |
| Transfers | vsi stolpci |
| Cash Transactions | Dividends, Payment in Lieu of Dividends, Withholding Tax, Broker Interest Received, Broker Interest Paid, Broker Fees, **Bond Interest Received**, **Bond Interest Paid**, Other Fees; vsi stolpci |
| Financial Instrument Information | vsi stolpci |

Ostale nastavitve pustite privzete (oblika datuma `yyyyMMdd`, čas `HHmmss`, ločilo `;`). Pri izbiri računov izberite
**vse** račune, tudi zaprte in migrirane (IBKR je slovenske stranke selil iz IB UK na IB Central Europe in nato na IB
Ireland; vsak je dobil novo številko računa).

Poročilo zaženite za vsako koledarsko leto posebej, od leta prvega nakupa naprej, **in tudi za leto po davčnem letu**
(npr. za napoved 2026 še poročilo za januar–februar 2027): IBKR naknadno knjiži popravke tujega davka na dividende.

## Uporaba

```
ib-edavki init                      # ustvari ib-edavki.toml; vanj vpišite svoje podatke
ib-edavki check porocila/           # pokaže, kaj poročila vsebujejo (računi, obdobja, manjkajoči razdelki)
ib-edavki generate --year 2026 porocila/
```

Rezultati so v mapi `edavki-2026/`:

* `Doh-KDVP.xml`, `D-IFI.xml`, `Doh-Div.xml`, `Doh-Obr.xml` – le obrazci, za katere so podatki,
* `porocilo.csv`, `porocilo.html` – razlaga vsake vrstice,
* `opozorila.txt` – sporočila: `NEPOPOLNO` (podatek manjka, tega dela ni v napovedi), `OPOZORILO` (preverite),
  `NAPAKA` (vhodni podatki niso uporabni).

Koda izhoda: 0 – uspešno, 1 – nekaj je nepopolno (glejte `opozorila.txt`), 2 – napaka v vhodnih podatkih ali nastavitvah,
3 – tečajev ni bilo mogoče prenesti.

### Informativni izračun za tekoče leto

eDavki sprejemajo napovedi le za preteklo leto. Z `--preview` orodje pripravi informativne datoteke za tekoče leto z
datumi, premaknjenimi v preteklo leto (tečaji ostanejo pravi), v mapi `informativno/`. **Teh datotek ne oddajte.**

```
ib-edavki generate --year 2026 --preview porocila/
```

### Nastavitve (`ib-edavki.toml`)

Poleg podatkov o zavezancu lahko dodate:

* `[[lot]]` – pridobitve, ki jih v poročilih IBKR ni (prenos od drugega borznega posrednika, darilo, dediščina),
* `[[company]]` – podatke o izplačevalcu dividend, ki jih ni v priloženih podatkih (orodje jih našteje v opozorilih),
* `[[instrument]]` – ročna razvrstitev (npr. ETN/ETC kot izvedeni instrument, sklad denarnega trga),
* `[accounts]` – entiteto IB za račune brez razdelka Account Information,
* `[options]` – druge razlage odprtih vprašanj (glejte predlogo, ki jo ustvari `init`).

Podatke o podjetjih, mednarodnih pogodbah in entitetah IB posodobite z `ib-edavki data update`.

## Uvoz v eDavke

1. **Dokumenti → Uvoz**, izberite datoteko (npr. `Doh-KDVP.xml`) in jo prenesite.
2. Preverite podatke, priložite dokazila (letna izpiska IBKR), pri Doh-KDVP in D-IFI odprite popisne liste in kliknite
   **Izračun**.
3. Oddajte. Rok za leto 2026 je predvidoma **1. 3. 2027** (28. 2. 2027 je nedelja).

## Kaj orodje naredi in česa ne

* FIFO teče za zavezanca kot celoto prek vseh računov (103. člen ZDoh-2), ne po računih kot pri IBKR; razlike z IBKR
  so navedene v opozorilih.
* Delitve in združitve delnic, spremembe ISIN, odcepitve (spin-off), dividende v delnicah, prevzemi za denar ali delnice,
  pravice, potek/izvršitev/dodelitev opcij in denarna poravnava, zakladne menice.
* Odsvojitve po 15 letih imetništva niso v napovedi (so oproščene). Pravilo 30 dni (navidezna odsvojitev) je preverjeno
  in navedeno v opozorilih; FURS ga upošteva pri odmeri.
* Davka ne izračuna – to naredi FURS; `porocilo` vsebuje le podatke za preverjanje.
* Česar ni mogoče samodejno pravilno obravnavati, je označeno z `NEPOPOLNO` in **ni** v napovedi.

## Za razvijalce

Specifikacija je v [docs/spec](docs/spec/README.md), raziskava predpisov z viri v [docs/research](docs/research/).

```
python3 -m venv .venv && .venv/bin/pip install -e '.[test]' lxml
.venv/bin/python -m pytest
```

Preizkusi s simulatorjem računa IBKR ustvarijo poročila Flex, zaženejo orodje in preverijo vsako polje obrazcev ter
skladnost s shemami XSD eDavkov. Vsi zneski v preizkusih so izmišljeni.

## Izvor

Orodje je nastalo po zgledu [jamsix/ib-edavki](https://github.com/jamsix/ib-edavki), a je v celoti na novo napisano:
nova zasnova, odpravljene znane napake izvirnega orodja in podpora za več finančnih instrumentov in dogodkov (obveznice
in zakladne menice, odcepitve, dividende v delnicah, prevzemi, terminske pogodbe, posojanje vrednostnih papirjev).
Podatki o podjetjih (`companies.xml`) izhajajo iz podatkov skupnosti izvirnega projekta (licenca MIT, glejte
[LICENSE](LICENSE)).
