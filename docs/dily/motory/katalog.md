# Motory a drivery

Srovnání krokových motorů a serv pro osy X, Y a Z, driverů a napájení včetně kompatibility s FluidNC. Rešerše z 15. 11. 2026.

> **Aktuální stav (27. 11. 2026):** Zvolena sada 4 os HLTNC: 4× NEMA23 57HS82 2,2 Nm / 3 A s hřídelí 8 mm, 4× DM556, zdroj 36 V 350 W a propojovací karta DB25. Osy X a Y pohání řemen HTD 5M 15 mm s ocelovým kordem (viz [převody](../prevody/katalog.md)), osa Z kuličkový šroub modulu. Stroj je určen primárně na měkké i tvrdé dřevo, hliník jen občas. Řízení: FluidNC na klasickém ESP32.

## Zvolená sestava pohonů

**Sada:** [HLTNC 4 Axis Kit, AliExpress](https://www.aliexpress.com/item/4000297136529.html), varianta **DM556 Driver** a **karta DB25 (LPT)**. Cena 3 552 Kč + doprava 324 Kč z Polska (nabídka 26. 11. 2026). USB karta Mach3 z jiné varianty s FluidNC nefunguje (má vlastní procesor), proto DB25.

| Díl | Parametry |
|---|---|
| Motor 57HS82 (4×) | NEMA23, 1,8°, 2 fáze, **2,2 Nm**, **3,0 A**, 1,4 Ω, 5 mH, tělo 82 mm, 1,19 kg, 4 vodiče (A+ černý, A− zelený, B+ červený, B− modrý), vývody 500 mm |
| Hřídel | **Ø8 mm**, délka 25 mm, ploška 20 mm (v nabídce volitelně 6,35 mm – při objednávce uvést 8 mm) |
| Příruba | 57 × 57 mm, osazení Ø38,1 × 1,6 mm, 4 díry Ø5,1 na čtverci 47,14 mm |
| Driver DM556 (4×) | 20–50 V DC, špička 1,4–5,6 A, pulzy do 200 kHz, vstupy s optočleny 5–24 V |
| Zdroj S-350-36 | 36 V, 9,7 A, 350 W, výstup nastavitelný 32–40 V, vstup 115/230 V (přepínač) |

### Proč 2,2 Nm stačí

Řemenice HTD 5M s 20 zuby má roztečný průměr 31,8 mm (poloměr 15,9 mm) a na otáčku ujede 100 mm. Motor 2,2 Nm tedy táhne řemen silou až **~140 N**, osa Y se dvěma motory ~280 N. Řezná síla frézy Ø6 mm v tvrdém dřevě je řádově 20–60 N, rozjezd portálu (~25 kg, 0,5 m/s²) asi 15 N → rezerva 2–4×. Motory se točí pomalu (posuv 3 m/min = 30 ot/min, rychloposuv 5 m/min = 50 ot/min), kde mají téměř plný moment. Osa Z se šroubem stoupání 5 mm potřebuje jen ~0,2 Nm. Motory 3 Nm (tělo 112 mm) by byly těžší a dražší bez přínosu pro dřevo.

### Nastavení DM556

| Přepínač | Nastavení | Poznámka |
|---|---|---|
| SW1–SW3 | špička **3,8 A** (≈ 2,7 A efektivně) | motor 3 A, méně se hřeje; při ztrátě kroků 4,3 A |
| SW4 | poloviční proud v klidu | |
| SW5–SW8 | **3200 pulzů/ot** | 3200 / 100 mm = **32 kroků/mm** (0,031 mm/krok) |

Pro osu Z (šroub stoupání 5 mm) vychází při 3200 pulzech/ot **640 kroků/mm**. Rychloposuv XY 5 m/min = 2,7 kHz, s rezervou pod možnostmi ESP32 i driveru.

### Osa Z: vytlačí řezná síla vřeteno nahoru?

Kuličkový šroub není samosvorný – osová síla ho roztočí zpět (zpětná účinnost ~0,8). Moment, který se tím přenese na motor: `T = F · stoupání · 0,8 / 2π`. Předpoklady: šroub stoupání 5 mm (pravděpodobně SFU1605), pohyblivá hmota vřeteno 4,25 kg + ocelový plech s bočnicemi ~1,1 kg + vozík ~0,5 kg ≈ **6 kg (59 N)**.

| Stav | Osová síla | Moment na motoru | Motor drží |
|---|---|---|---|
| Váha vřetena (tlačí dolů) | 59 N | 0,04 Nm | – |
| Běžný zánor frézy Ø6 do tvrdého dřeva (tlačí nahoru) | 50–150 N | do 0,1 Nm | – |
| Agresivní zánor velkou frézou | ~300 N | 0,15 Nm | – |
| Motor pod proudem, 3,8 A špička (~2 Nm) | | | **~3 100 N** |
| Motor v klidu na polovičním proudu (~1 Nm) | | | ~1 600 N |
| Motor bez proudu (detent 0,07 Nm) | | | ~110 N (+ tření) |

Motor pod proudem drží osu Z s rezervou ~20× a pod zatížením se pootočí jen o tisíciny mm (posun krokového motoru roste s poměrem zatížení k přídržnému momentu, ±1 celý krok = 0,025 mm až při plném momentu). **Motor s brzdou kvůli řezným silám není potřeba.**

Na co si dát pozor:
- **Motory nevypínat v klidu:** ve FluidNC `stepping: idle_ms: 255` (motory stále pod proudem). Jinak drží jen detent a vibrace mohou vřeteno pomalu spustit.
- **Vůle modulu:** ložiska konců šroubu a matice mají u levných modulů vůli 0,02–0,05 mm. Váha vřetena (59 N) drží vůli trvale na jedné straně; jen když řezná síla nahoru váhu překročí (zánor, fréza se spirálou dolů), osa poskočí o vůli. Před montáží změřit úchylkoměrem, případně dotáhnout matici na konci šroubu. V CAM používat **šikmý nebo šroubovicový zánor** místo kolmého.
- **Spojka motor – šroub:** pružná spojka se sevřením (clamp), ne se stavěcími šrouby; čep šroubu změřit.
- **Výpadek napájení:** motor bez proudu drží asi 110 N proti 59 N váhy, vřeteno by mělo zůstat nebo klesat pomalu. Před vypnutím stroje zvednout Z nahoru (makro). Kdyby přesto klesalo, lze motor Z později vyměnit za variantu s brzdou 24 V, např. [StepperOnline 23HS30-5004D-B280](https://www.omc-stepperonline.com/nema-23-stepper-motor-2-0nm-283-22oz-in-with-24v-4-5w-electromagnetic-brake-23hs30-5004d-b280) (2 Nm, brzda 24 V, hřídel 8 mm, ~41 USD).
- **Boční tuhost modulu** (2 kulaté tyče s pouzdry) je slabší místo než osová síla – řezné síly v X a Y ohýbají tyče a vybírají vůli pouzder. Modul je udáván na svislé zatížení ~10 kg, vřeteno s plechem má ~6 kg.



Všechny uvedené pohony se řídí signály **STEP/DIR**, fungují tedy s ESP32 a FluidNC přes desku s výstupy pro externí drivery.

## Srovnání pohonů

| Typ | Příklad | Napájení | Výhody | Nevýhody | Cena |
|---|---|---|---|---|---|
| **Krokový motor NEMA23 3 Nm (open-loop)** | StepperOnline 23HS45-4204S 4,2 A + driver DM556T | 24–48 V DC | levný, jednoduchý, dobře drží osu Z | řízení o ztrátě kroků neví; moment klesá nad ~800 ot/min | sada motor + DM556T **37 USD** ([StepperOnline](https://www.omc-stepperonline.com/1-axis-stepper-cnc-kit-3-0nm-425oz-in-4-2a-nema-23-stepper-motor-and-driver-dm556t.html)); motor 28,70 USD ([motor](https://www.omc-stepperonline.com/nema-23-bipolar-3nm-425oz-in-4-2a-57x57x114mm-4-wires-stepper-motor-cnc.html)); AliExpress sada od 636–872 Kč ([hledání](https://www.aliexpress.com/w/wholesale-nema23-3nm-dm556-kit.html)) |
| **Krokový motor closed-loop** | StepperOnline CL57T + 23HS45 s enkodérem; JMC iHSS57; Lichuan LCDA357H | 24–48 V DC | neztrácí kroky, tišší, hlásí chybu (ALM) | dražší | sada CL57T 3 Nm od 73 USD ([StepperOnline](https://www.omc-stepperonline.com/ts-series-3-0-nm-424-92oz-in-1-axis-closed-loop-stepper-cnc-kit-nema-23-motor-driver-w-2m-cable-1-cl57t-s30a)); AliExpress HLTNC od 925 Kč, JMC od 1 820 Kč ([hledání](https://www.aliexpress.com/w/wholesale-nema23-closed-loop-stepper-3nm-kit.html)) |
| Integrované DC servo | JMC iHSV57-30-18-36 (180 W, 0,6 Nm) | 24–50 V DC | servo a driver v jednom | malý moment v nízkých otáčkách | Welectron 129 € ([odkaz](https://welectron.com/JMC-iHSV57-30-18-36-Integrated-Servo-Motor)); AliExpress ~2 600 Kč ([hledání](https://www.aliexpress.com/w/wholesale-jmc-ihsv57.html)) |
| AC servo 400 W 1,27 Nm (příruba 60 mm, hřídel 14 mm) | StepperOnline T6/A6, Lichuan A4, Leadshine | 230 V AC | nejvyšší dynamika, moment do 3 000 ot/min | jiná příruba a spojka; pro osu Z verze s brzdou | T6 175 USD ([T6](https://www.omc-stepperonline.com/t6-series-400w-ac-servo-motor-kit-3000rpm-1-27nm-17-bit-encoder-ip65-t6-rs400h2a3-m17s)); AliExpress od 1 116–3 430 Kč ([hledání](https://www.aliexpress.com/w/wholesale-400w-ac-servo-motor-kit-pulse-1.27nm.html)); Lichuan s brzdou ~215 USD ([odkaz](https://bestsuppliers.com/products/zfcnfs9hykvi/lichuan-servo-motor-400w-with-brake-60stm01330-servo-driver-kit-cnc-servos-system-braking-for-z-axis)) |

## České obchody

| Obchod | Sortiment a ceny | URL |
|---|---|---|
| linearnatechnika.cz | NEMA23 1,85/3 Nm od 1 082 Kč, DM542 384 Kč, DM556 435 Kč, DM556D 1 129 Kč, DM860A 1 655 Kč | [kategorie](https://linearnatechnika.cz/obchod/krokove-motory) |
| dratek.cz | NEMA23 57HD6013-03 849 Kč | [odkaz](https://dratek.cz/880-cnc/) |
| primadilna.cz | elektro a CNC komponenty | [odkaz](https://www.primadilna.cz/Elektro-a-CNC-komponenty-c35_0_1.htm) |
| cncshop.cz | servo-krokové motory Leadshine CS-M | [odkaz](https://cncshop.cz/cs-motory_c) |

## Drivery

| Driver | Parametry | Hodnocení |
|---|---|---|
| DM542 | do 4,2 A / 50 V | pro motor 4,2 A na hranici |
| **DM556T** | 5,6 A, 20–50 V DC | doporučený pro NEMA23 3 Nm ✅ |
| DM860 | do 80 V | pro NEMA34, pro NEMA23 zbytečný |

## Napájení

- Zdroj 48 V DC, pro 3–4 osy 400–600 W (Mean Well LRS-600-48 nebo levnější).
- Při 48 V mají krokové motory ve vyšších otáčkách výrazně větší moment než při 24 nebo 36 V.
- 4 motory po ~3 A ≈ 8 A; zdroj 350 W (7,3 A) nestačí.

## Kompatibilita s ESP32 a FluidNC

- ESP32 má výstupy **3,3 V**, optočleny driverů obvykle vyžadují **5 V** → deska s převodníky úrovní, např. **6-Pack External Driver** (Bart Dring, autor FluidNC): [V1E fórum](https://forum.v1e.com/t/using-6-pack-for-external-drivers-jackpot-board/43551) · [Tindie](https://www.tindie.com/products/26985). Alternativy: PiBot ([Tindie](https://www.tindie.com/products/pibot/pibot-fluidnc-esp32-6-axis-cnc-controller-v47b/)), Corgi ([Elecrow](https://www.elecrow.com/corgi-esp32-6-axis-cnc-controller-for-fluidnc.html)).
- U serva nastavit elektronickou převodovku na **1 000–2 500 pulzů/ot**, jinak ESP32 nestíhá.
- Rozlišení: šroub 1605 + mikrokrok 1/8 = 320 kroků/mm (0,003 mm/krok).

## Příprava na motorizaci

1. Šrouby kupovat rovnou s obrobenými konci pro BK12. Zpočátku točit klikou přes stejnou spojku, motor se později jen nasadí.
2. Držáky motorů navrhnout pro NEMA23 (rozteč 47,14 mm, osazení 38,1 mm) a nechat místo pro přírubu 60 mm (servo: rozteč 70 mm, osazení 50 mm, hřídel 14 mm). Případně použít vyměnitelný mezikus HM12-57.
3. Zdroj 48 V + DM556T/CL57T zvládnou open-loop i closed-loop. AC serva potřebují 230 V a vlastní jištění; počítat s nimi v rozvaděči.
4. **Osa Y se dvěma motory**, každý s vlastním koncovým spínačem (FluidNC: ganged axis + auto-squaring).
5. Řídicí deska se **4–6 výstupy** pro externí drivery (X, Y1, Y2, Z + rezerva).

## Doporučení pro náš stroj

- 4× NEMA23 2,2 Nm (57HS82, hřídel 8 mm) + DM556 (X, Y1, Y2, Z) ze sady HLTNC, zdroj 36 V 350 W ze sady. Pro dřevo s řemenovým převodem stačí; 3 Nm a zdroj 48 V by se vyplatily až při šroubovém převodu nebo vyšších rychlostech.
- Rozpočet pohonů a elektroniky ~5,5–6 tis. Kč (sada + řemen, řemenice, čidla, držáky).
- Osa Z: modul s ručním kolem a šroubem Ø16; držák motoru NEMA23 připravit podle bodu 2 výše.
