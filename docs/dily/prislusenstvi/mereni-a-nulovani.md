# Měření výšky, nulování a mapování povrchu

Tipy a DIY řešení z komunitních projektů: nulování osy Z, měřič délky nástroje, laser pro nulování XY, laserové snímače vzdálenosti a mapování nerovných desek. Řízení FluidNC na klasickém ESP32. Rešerše z 27. 11. 2026.

> **Aktuální stav:** Plán: srovnaná obětní deska, dotyková destička se svorkou na nástroji, pevný měřič délky nástroje a křížový laser pro nulování XY. Laserový snímač vzdálenosti a mapování povrchu zatím ne.

## Hlavní závěry

- **FluidNC výškovou mapu neumí.** Mapu změří a do G-kódu promítne až program, který G-kód posílá (sender).
- **Dřevo nevede proud.** Dotyková destička (obvod se uzavře dotykem nástroje) se na MDF ani masivu nedá použít k mapování povrchu, jen k nulování na destičce. K mapování dřeva je potřeba sonda se spínačem.
- **Povrch je lepší srovnat než mapovat.** Obětní desku srovnat frézou, aby byla rovnoběžná s pojezdem; slab podložit klínky a srovnat frézou Ø40–60 mm. Mapování má smysl jen pro gravírování s přesností na desetiny.

## Nulování Z: dotyková destička a měřič délky nástroje

**FluidNC (ověřeno ve zdrojovém kódu [`Probe.cpp`](https://raw.githubusercontent.com/bdring/FluidNC/main/FluidNC/src/Probe.cpp)):**
- Sekce `probe:` má klíče `pin`, `toolsetter_pin`, `check_mode_start`, `hard_stop`, `probe_hard_limit`.
- Destička a měřič délky jsou spojené jako **logické NEBO** – G38 nepozná, který sepnul. Měřič, který zůstane sepnutý, zablokuje i měření destičkou.
- `check_mode_start` se týká jen režimu kontroly programu (`$C`). Kontrolu „sonda už je sepnutá“ firmware dělá vždy.
- `hard_stop: true` zastaví pohyb okamžitě při dotyku (bez dojezdu); vhodné jen pro pomalé měření.
- `probe_hard_limit: true` udělá ze sondy koncový spínač i pro běžné pohyby – ochrana pevného měřiče a 3D sondy.
- Odfiltrování zákmitů (debounce) v kódu sondy není.

**Postup s destičkou (G38.2):**
- Měřit dvakrát: rychle (F300), odjet 1–2 mm, pomalu (F25). Předtím ručně ověřit, že stav stroje ukazuje sepnutí sondy („P“) ([návod](https://petervanderwalt.github.io/grblhal_docs/Guides/probing)).
- Tloušťku destičky zadat `G10 L20 P1 Z<tloušťka>` hned po G38.2.
- FluidNC od verze 3.7.6 má i G38.6–G38.9 (vždy mm, vždy přírůstkově) – vhodné do maker ([release](https://newreleases.io/project/github/bdring/FluidNC/release/v3.7.6)).
- **Svorka na nástroji, ne uzemněné vřeteno:** vřeteno napájené měničem má na kostře rušení. U optovstupů 12–24 V (karta DB25) se obvod přes kostru uzavře, jen když je záporný pól 24 V spojený s PE ([diskuse](https://www.mycncuk.com/archive/index.php/t-14232.html)).
- **Falešná sepnutí:** RC filtr na vstupu (100 nF, případně 100 Ω + 10 nF), stíněný kabel k destičce, žádné zemní smyčky ([Inventables](https://community.inventables.com/t/probe-noise/54081), [LinuxCNC](https://forum.linuxcnc.org/38-general-linuxcnc-questions/46020-problems-with-touch-system-for-x-y-z-probe-tripped-during-non-probe-move)).

**Pevný měřič délky nástroje a ruční výměna (FluidNC [`atc_manual`](https://raw.githubusercontent.com/bdring/FluidNC/main/FluidNC/src/ToolChangers/atc_manual.cpp)):**
- Při M6: odjezd do bezpečné výšky, změření nástroje na měřiči, odjezd na místo výměny, čekání, změření nového nástroje a korekce `G43.1`, návrat.
- Klíče: `safe_z_mpos_mm`, `probe_seek_rate_mm_per_min`, `probe_feed_rate_mm_per_min`, `change_mpos_mm`, `ets_mpos_mm`, `ets_rapid_z_mpos_mm`.
- Praxe: povrch obrobku se vynuluje jednou destičkou, další nástroje se měří jen na pevném měřiči. Funguje i po srovnání, kdy původní povrch zmizí ([V1E](https://forum.v1e.com/t/tool-length-setter/48801)).
- Měřič typu **NO**, přejezdový kontakt měřiče zapojit do E-stopu. U měřičů s vlastní elektronikou ověřit napájení 5–24 V a typ výstupu.
- Ceny: značkové sady 115–129 USD ([Sienci](https://sienci.com/product/tool-length-sensor-kit/)), čínské moduly orientačně 10–25 € (neověřeno).

## Laser

**Křížový laser vedle vřetena pro nulování XY:**
- Modul s křížem 5 V, ~12 mm, ~15 USD. Posun laseru proti ose vřetena se změří jednou: V-frézou udělat důlek, najet na něj křížem, rozdíl souřadnic zapsat do makra (`G91 G0 X.. Y..` a `G10 L20 P1 X0 Y0`) ([Carbide3D](https://community.carbide3d.com/t/laser-xy-zeroing/23752)).
- Přesnost asi ±0,5 mm – na desky a slaby stačí. Laser musí svítit rovnoběžně s osou Z, jinak se posun mění s výškou ([Sienci](https://forum.sienci.com/t/cross-hair-laser-module-for-zeroing/12901), [Avid](https://forum.avidcnc.com/t/laser-cross-hair-installation/4560)).
- Čárový laser navíc rychle ukáže nejvyšší místo zkrouceného slabu ([IDC Woodcraft](https://idcwoodcraft.com/blogs/news/how-to-surface-cnc-projects-and-flatten-slabs-before-you-carve)).

**Laserové snímače vzdálenosti:**

| Snímač | Rozsah, přesnost | Výstup | Cena | Hodnocení |
|---|---|---|---|---|
| ToF VL53L0X / VL53L1X | chyba v jednotkách mm, závisí na materiálu | I²C | 5–15 € | na měření výšky nepoužitelný ([Pololu](https://forum.pololu.com/t/vl53l1x-3d-mapping-application/20071)) |
| Triangulace Lanbao PDA-CR50 | 50 ± 15 mm, opakovatelnost 20 µm, linearita ±0,09 mm (údaj výrobce) | RS485 Modbus, 4–20 mA | ~243 USD | [odkaz](https://lanbaosensor.en.made-in-china.com/product/znkUrcJPuRhM/) |
| Panasonic HG-C1100 / C1050 / C1030 | 100 ± 35 mm / 50 / 30 mm, opakovatelnost 70 / 30 / 10 µm | analog, spínací | ~200–400 € (neověřeno) | [odkaz](https://industry.panasonic.com/global/en/products/fasys/sensor/photoelectric/hg-c) |

- Na dřevě se laserová stopa rozlévá podél vláken, takže chyba triangulace závisí na směru vláken; velikost v mm nebyla nalezena ([studie](https://jwoodscience.springeropen.com/track/pdf/10.1186/s10086-020-01922-y)). Prach na čočce je další zdroj chyb.
- Hotový projekt mapování povrchu levným triangulačním snímačem na CNC nebyl nalezen.
- Snímač s RS485 by mohl číst přímo 7" displej (Modbus master) – rychlá kontrola rovinnosti bez senderu.

## Mapování výšky (autolevel)

| Sender | Mapování | S FluidNC |
|---|---|---|
| **bCNC** | AutoLevel ([wiki](https://github.com/vlachoudis/bCNC/wiki/AutoLevel)) | připojení po síti, nejčastěji doporučovaný |
| **UGS** | plugin AutoLeveler, mapa `.xyz` | oficiálně podporovaný (USB i WiFi) ([seznam](https://www.github.com/winder/Universal-G-Code-Sender/wiki/Supported-controllers)) |
| FigUI | heightmap plugin | přidává Z do G0 bez Z – rozbije makra výměny nástroje |
| Candle | heightmap | s FluidNC nepotvrzeno, hlášené chyby |
| CNCjs | rozšíření kt-ext / cncjsAL | s FluidNC nepotvrzeno |
| gSender | – | jen částečně, ESP32 se při připojení může restartovat ([fórum](https://forum.sienci.com/t/compatibility-with-fluidnc/6391)) |

Na dřevě je k mapování potřeba sonda se spínačem (níže), destička nestačí.

## Další DIY

- **3D dotyková sonda (kinematická, 3 kolíky na 6 kuličkách, rozpínací kontakt):** materiál ~10–20 € (odhad), funguje i na dřevě – hledání hran a středů, mapování slabu. Kontakty časem oxidují. Projekty: [Instructables](https://instructables.com/CNC-Manual-Touch-Probe), [MostlyPrintedProbe](https://github.com/Stutchbury/MostlyPrintedProbe), [tri-axial-probe](https://github.com/phil-barrett/tri-axial-probe).
- **Destička XYZ na roh obrobku:** posun = tloušťka stěny + ½ průměru nástroje; místo frézy raději broušený kolík (fréza má házivost). Kontrola: sundat destičku a najet na nulu ([Avid](https://forum.avidcnc.com/t/touch-probe-corner-finding-issue/6440)).
- **Tloušťka obrobku:** změřit měřičem nebo destičkou na obětní desce a pak na obrobku, rozdíl je tloušťka.
- **7" displej ESP32-P4:** hotové ovladače (FluidTouch jen ESP32-S3, FluidDial jen malé displeje) na něm neběží; ovládání měření (G38, G10) půjde do vlastního firmwaru přes WebSocket FluidNC.

## Doporučení pro náš stroj

1. **Srovnat obětní desku** srovnávací frézou Ø39 (už je) – ušetří víc než mapování.
2. **Dotyková destička se svorkou na nástroji** (~5–15 €), stíněný kabel, RC filtr, `hard_stop: true`.
3. **Pevný měřič délky nástroje** (~10–25 €, NO, přejezd do E-stopu) a `atc_manual` – nutný při srovnávání a výměně nástrojů. Nesmí zůstat sepnutý (logické NEBO s destičkou).
4. **Křížový laser 5 V** (~5–15 €) s makrem posunu pro nulování XY na slabu.
5. **Kinematická 3D sonda** (DIY ~15 €), až bude potřeba hledat hrany nebo mapovat dřevo.
6. **Měření na 7" displeji**, až bude jeho firmware.

Nedoporučeno: ToF snímače VL53L0X/L1X (chyby v mm), mapování destičkou na dřevě (nevede), triangulační laser za 250–400 € jen kvůli srovnání slabu (fréza povrch srovná stejně).
