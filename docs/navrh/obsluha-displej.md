# Obsluha stroje z displeje

Zadání ovládání frézky pro obsluhu bez technických znalostí. Hlavní práce je **srovnávání desek a fošen**, složitější programy se připravují na počítači. Plán z 29. 11. 2026.

> **Stav:** zadání. Firmware displeje zatím jen čte měnič vřetena; ovládání stroje se doplní podle tohoto zadání.

## Architektura

```
Web app (PC, mobil) ──WiFi──► řídicí deska 6x CNC Controller (FluidNC)
                                │  karta SD s programy
                                │  STEP/DIR ──► 4× driver DM556 ──► motory X, Y1, Y2, Z
                                │  modul 0–10 V + relé ──► měnič EV210 (otáčky, start)
                                │  modul relé ──► vysavač
                                │  UART (pendant) ◄──────────────┐
Displej 7" ESP32-P4 ────────────────────────────────────────────┘
        └── RS485 (jen čtení) ──► měnič EV210: proud, poruchy
Kamera ──WiFi──► web app
```

| Část | Úloha | Proč takto |
|---|---|---|
| Řídicí deska (FluidNC) | pohyb, vřeteno, vysavač, programy z karty SD | program běží z karty, výpadek WiFi nebo displeje ho nepřeruší |
| Displej | ruční ovládání, průvodce srovnáním, výběr programu, stav vřetena | samostatná linka UART, funguje bez sítě a bez počítače |
| Měnič | řízený svorkami z desky, displej ho jen čte | na sběrnici RS485 je jediný master (displej) a nic nezapisuje |
| Web app | nahrání programu na kartu, stav stroje, kamera | FluidNC má webové rozhraní pro nahrávání souborů a WebSocket se stavem |
| Přístup zvenku | přes vlastní server (proxy), ne přímo na ESP32 | řídicí deska nemá být vystavená do internetu |

**Displej ↔ deska:** konektor UART displeje na modul pendant (RJ12) desky, `uart_channel` ve FluidNC, textový protokol Grbl (stav `?` → `<Idle|MPos:…|FS:…>`, pohyb `$J=G91 X10 F3000`, realtime `!` pauza, `~` pokračovat, `0x18` reset, přepisy posuvu a otáček). Kabel stíněný, při delším vedení převodníky RS485 na obou koncích. Záloha: WiFi koprocesor ESP32-C6 displeje a WebSocket FluidNC.

### K ověření před zapojením linky displej ↔ deska

- **Volný UART displeje:** podle schématu desky V1.0 je konektor UART J5 (TX1/RX1) přes odpory 0 Ω spojený s převodníkem RS485 (GPIO26/27), takže souběžně s RS485 použít nejde. Zbývá konektor CN2 = UART0 (1 VIN – napájecí vstup, 2 TX0/BOOT, 3 RX0, 4 GND).
- **UART0 je bootovací:** ROM po resetu vypisuje na TX0. Ověřit, že výpis nevadí FluidNC (přijde jako neplatný příkaz) a že připojená deska nedrží pin BOOT ve stavu, který brání startu. Případně oddělit linku převodníkem nebo zapnout výpis až po startu.
- **Konektory:** přiřazení J5 a CN2 k fyzickým konektorům a zapojení RJ12 modulu pendant ověřit měřením.
- **Nahrávání programů:** web app nahrává soubory přes WiFi do FluidNC; přes UART se soubory nepřenášejí (textový protokol Grbl to neřeší). Náhled velkých souborů z karty přes UART bude pomalý – stačí zjednodušený náhled nebo jen rozměry dráhy.
- **Plynulé pojíždění:** posílat krátké úseky `$J=…` a při puštění tlačítka zrušit pohyb (`0x85` jog cancel); při ztrátě linky tak stroj nedojede celý cíl.
- **WiFi displeje (záloha):** koprocesor ESP32-C6 je teď v resetu; záloha přes WiFi znamená doplnit do firmwaru ESP-Hosted.

## Obrazovky displeje

| Obrazovka | Obsah |
|---|---|
| **Domů** | poloha X/Y/Z, stav (stojí, běží, pauza, alarm), tlačítka *Najet do výchozí polohy*, *Ruční ovládání*, *Srovnat desku*, *Programy*; velký **STOP** |
| **Ruční ovládání** | šipky X, Y, Z; krok 0,1 / 1 / 10 mm nebo plynule; rychlost posuvu (posuvník); vřeteno zap/vyp a otáčky; *Nastavit nulu* |
| **Srovnání desky** | průvodce (níže); náhled dráhy, odhad času, start, pauza, přerušení |
| **Programy** | seznam souborů na kartě SD, náhled dráhy, start; za chodu pauza a přepis posuvu 25–150 % a otáček |
| **Vřeteno** | stávající obrazovky: otáčky, proud, graf, poruchy, parametry měniče |
| **Kalibrace** | vyrovnání portálu (homing obou motorů Y), test spínačů, test destičky, měření délky nástroje |

Ovládání velkými tlačítky (min. 15 mm), čeština, žádné G-kódy na obrazovce. Pokročilé volby schované za dlouhým stiskem.

## Průvodce srovnáním desky

1. **Výchozí poloha:** pokud stroj od zapnutí nenajel do výchozí polohy, nejdřív homing.
2. **Rozsah:** najet frézou nad dva protilehlé rohy desky a potvrdit, nebo zadat délku a šířku od rohu.
3. **Povrch:** položit dotykovou destičku na nejvyšší místo desky, připnout svorku na frézu, *Najít povrch* (G38.2, odečet tloušťky destičky). Destička funguje i na dřevě, obvod se uzavře přes frézu a destičku.
4. **Úběr:** celkem (mm) a na průchod (výchozí 1 mm, max. 3 mm pro frézu Ø39); otáčky (výchozí 18 000) a posuv (výchozí 3 000 mm/min).
5. **Náhled a čas**, pak *Start*. Vysavač a vřeteno se spustí samy.

Program na srovnání sestaví displej:

- dráha cik-cak podél delší strany desky, krok 70 % průměru frézy (Ø39 → 27 mm), přesah 10 mm za okraj;
- průchody po hloubkách až do celkového úběru; nájezd do materiálu šikmo (rampa), ne kolmo;
- na konci zvednutí Z do bezpečné výšky a návrat k rohu;
- kontrola před startem: rozsah uvnitř pracovního prostoru, hloubka na průchod nepřekročí limit.

Program se odešle na kartu SD a spustí z ní (`$SD/Run`), aby běh nezávisel na lince k displeji.

## Bezpečnost

- **Hardwarový STOP** přes stykač a vstup E-stop desky; displej není bezpečnostní prvek.
- **Softwarové limity** (`soft_limits`) a homing při každém zapnutí; průvodce nepustí dráhu mimo pracovní prostor.
- Pauza a STOP na displeji vždy viditelné; při ztrátě linky displej hlásí *Bez spojení*, program běží dál a zastaví se tlačítkem STOP.
- Spuštění programu vyžaduje potvrzení a stav *Idle* po homingu.

## Navazující práce

1. Řídicí deska a FluidNC: konfigurace (motory, dvojice Y s vyrovnáním, spínače, vřeteno 0–10 V, relé vysavače, `uart_channel`, destička).
2. Firmware displeje: linka UART k FluidNC, obrazovky výše, generátor programu na srovnání.
3. Web app: nahrávání programů na kartu SD, stav přes WebSocket, kamera.
4. Zkouška na stole: deska, displej a jeden motor před montáží na stroj.
