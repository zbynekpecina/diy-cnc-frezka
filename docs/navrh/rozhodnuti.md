# Rozhodnutí

Záznam rozhodnutí o návrhu stroje s datem a důvodem. Nová rozhodnutí se přidávají na konec tabulky.

| Datum | Rozhodnutí | Důvod |
|---|---|---|
| 15. 11. 2026 | Napájení stroje jen **1F 230 V**, bez třífázového přívodu. | Dílna má jen 1F přívod. Měnič si 3F napětí pro vřeteno vytvoří sám. |
| 15. 11. 2026 | Kolečka (V-slot) a ruční posuv jsou slepá ulička. Volba: **lineární vedení + motorizace**. | Zkušenost s prototypem v1, potvrzeno rešerší. |
| 15. 11. 2026 | **Stůl a spodní konstrukce (včetně desky) už existují** a do nákladů se nepočítají. „Nejnutnější náklady“ = portál, vedení, mechanika osy Z, vřeteno s měničem; bez motorů, elektroniky a displeje. | Zadání. V kusovnících na webu jsou skupiny a přepínač Nejnutnější / Co nám chybí / Vše. |
| 15. 11. 2026 | **Obrobek 800 × 1800 mm, portál s vnitřní světlostí cca 1000 mm** (přesah, aby fréza dojela za kraj desky). | Zadání. Z toho kolejnice X 1200 mm, Y cca 2200 mm, rám cca 1300 × 2400 mm (viz [koncept v2](koncept-v2.md)). |
| 15. 11. 2026 | Koupena srovnávací fréza Ø39 mm se stopkou 8 mm, proto **vřeteno musí mít kleštinu ER16 nebo ER20**. | ER11 upne stopku nejvýše 7 mm. |
| 27. 11. 2026 | Stroj je **primárně na měkké i tvrdé dřevo**, hliník jen občas a lehce, ocel ne. | Tuhost portálu (jekly 25×25, plexi, SBR20, řemeny) a vzduchem chlazené vřeteno bez momentu v nízkých otáčkách. |
| 27. 11. 2026 | Osy X a Y: **řemen HTD 5M 15 mm PU s ocelovým kordem**, pohon omega, řemenice 20 zubů. Ne GT2, ne šroub. | GT2 na ose Y pruží ~3× víc; kuličkový šroub na 1800 mm je pomalý (SFU1605 ~2,4 m/min). Viz [převody](../dily/prevody/katalog.md). |
| 27. 11. 2026 | Pohony: **sada HLTNC 4× NEMA23 2,2 Nm + DM556 + zdroj 36 V + karta DB25**, řízení FluidNC na vlastním ESP32. | S řemenem 100 mm/ot stačí 2,2 Nm s rezervou 2–4×; sada je nejlevnější cesta (~3,9 tis. Kč). Viz [motory](../dily/motory/katalog.md). |
| 29. 11. 2026 | Řízení: **deska 6x CNC Controller (FluidNC)** s moduly 0–10 V, relé a pendant místo ESP32 DevKit, převodníku 74HCT125 a karty DB25. Programy běží z karty SD. | Hotová deska pro externí drivery (výstupy 5 V, E-stop, vstupy), méně ručního zapojení; program nezávisí na WiFi ani displeji. |
| 29. 11. 2026 | **Displej 7" ESP32-P4 je ovládací panel** (linka UART k FluidNC: ruční ovládání, průvodce srovnáním desky, výběr programu) a po RS485 měnič **jen čte**. Měnič řídí deska svorkami 0–10 V a relé. Viz [Obsluha z displeje](obsluha-displej.md). | Jednoduchá obsluha bez počítače; na sběrnici měniče je jediný master; výpadek displeje neovlivní chod. |
| 29. 11. 2026 | Drivery s RS485 ani pohyb po Modbusu ne; motory řízené **STEP/DIR**. Uzavřená smyčka (HBS57, CL57T) je volitelná náhrada. | Koordinovaný pohyb po Modbusu FluidNC neumí; drivery s Modbusem jsou drahé nebo mají pomalý pulzní vstup; MKS SERVO57D jen 12–24 V. |

> **Aktuální stav (15. 11. 2026):** Rozměry z konceptu v2 nahradil [návrh Custom1](nas-navrh.md): portál ze svařených jeklů 25×25 na stávající spodní konstrukci (Al profily 40×40, deska 1800 × 750 mm), osa Y SBR20 2× 1800 mm, osa X SBR20 2× 1000 mm, pracovní plocha cca 1550 × 680 mm. Objednáno vřeteno HLTNC 2,2 kW ER20 (vzduchem chlazené) s měničem EV210 a RS485. Motorizace se odkládá, nejdříve se staví mechanika.
