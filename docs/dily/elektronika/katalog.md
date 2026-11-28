# Řízení a elektronika

Stav firmwaru FluidNC, srovnání řídicích desek, alternativa grblHAL, 7" displej jako pendant, externí drivery, bezpečnostní prvky a doporučená sestava. Rešerše z 15. 11. 2026.

> **Aktuální stav (29. 11. 2026):** Řízení **deska 6x CNC Controller s FluidNC** a moduly 0–10 V, relé a pendant; karta DB25 ze sady motorů zůstává jako záloha. 7" displej ESP32-P4 je **ovládací panel** (UART k FluidNC) a po RS485 měnič jen čte. Měnič se řídí svorkami: otáčky 0–10 V, start relé na X1, chyba TA/TC na vstup desky. Zadání obsluhy: [Obsluha z displeje](../../navrh/obsluha-displej.md).

## FluidNC: stav k 15. 11. 2026

Ověřeno na GitHubu ([releases](https://github.com/bdring/FluidNC/releases)). FluidNC **4.0.0 (3. 1. 2026)** přineslo oficiální podporu ESP32-S3. Aktuální stabilní verze je **4.1.1 (25. 9. 2026)**. Od verze 4.0.4 je podporován i RP2040/RP2350.

| Verze | Datum | Změny |
|---|---|---|
| 4.0.0 | 3. 1. 2026 | ESP32-S3, asynchronní webserver, WebDAV |
| 4.0.3 | 20. 4. 2026 | nativní USB na S3, USB host pro displeje a pendanty |
| 4.0.4 | 5. 8. 2026 | pendanty ESP-NOW, Ethernet, RP2040 – ⚠️ označeno „BAD – DO NOT USE“, nepoužívat |
| **4.1.0 / 4.1.1** | 12. 9. / 25. 9. 2026 | ESP-NOW v `wifi_s3`, vylepšení VFD, PSRAM |

**Omezení ESP32-S3:** chybí Bluetooth serial; otevřená chyba [#1931](https://github.com/bdring/FluidNC/issues/1931) (pád při nahrání ~1 MB G-kódu na větvi main). **Klasické ESP32 (WROOM-32) je stále nejlépe odladěné.** Max. krokovací frekvence ~250 kHz.

**Funkce:** konfigurace v YAML bez kompilace, WebUI přes WiFi, SD karta, až 6 os, 2 motory na osu s auto-squaringem, VFD přes RS485, PWM, 0–10 V, relé, sondy, makra, pendanty (UART / WebSocket / ESP-NOW).

## Řídicí desky pro FluidNC

| Deska | MCU | Drivery | Vstupy | Vřeteno | Cena | Hodnocení |
|---|---|---|---|---|---|---|
| **6x CNC Controller** (Bart Dring) | ESP32-WROOM-32E | **6× externí STEP/DIR/EN, signály 5 V** | 8 izolovaných, HW E-stop, NPN senzory | RS485, 0–10 V, PWM, relé (moduly) | [~49 USD Elecrow / 64 USD Tindie](https://www.cnx-software.com/2025/01/30/fluidnc-compatible-cnc-controller-supports-6-stepper-drivers-web-based-configuration/) | ✅ **nejlepší pro DM542/DM556** |
| 6-Pack External Driver | ESP32 DevKitC | 6× externí | 6 opto | moduly | 55 USD, [vyprodáno](https://www.tindie.com/products/33366583/6-pack-external-driver-cnc-controller/) | předchůdce 6x |
| PiBot V5.77 Carrier | **ESP32-S3** | jen externí | 10 | – | [47,99 USD](https://www.tindie.com/products/pibot/pibot-v577-carrier-esp32-s3-62-axis-cnc/) | S3 + USB host, menší komunita |
| PiBot V4.9 Plus B | ESP32 | – | – | RS485 | [54,99 USD](https://www.elecrow.com/pibot-fluidnc-grbl-cnc-controller-v4-9.html) | |
| Jackpot3 (V1E) | ESP32 | jen vestavěné TMC2209, 9–24 V | 7 | – | [~76 USD](https://www.v1e.com/products/jackpot3-cnc-controller) | ❌ pro externí drivery a 48 V |
| BTT Rodent | ESP32 | vestavěné TMC2160 3 A | – | PWM, RS485 | [69 €](https://eu.biqu.equipment/products/bigtreetech-rodent) | NEMA23 do 3 A bez externích driverů |
| MKS DLC32 V2.1 | ESP32 | patice + slot | – | PWM | ~35–45 USD | spíše pro laser |

## Alternativa: grblHAL

- ESP32 / S3: driver [grblHAL/ESP32](https://github.com/grblHAL/ESP32); I2S na S3 „not yet extensively tested“, přes RMT max. 4 motory.
- **Teensy 4.1:** nejvýkonnější, Ethernet: [T41U5XBB](https://www.tindie.com/products/philba/grblhal-bob-unkit-for-teensy-41-t41u5xbb), Expatria Flexi-HAL.
- RP2040 (PicoBOB), STM32 (BTT SKR, Sienci SLB EXT): [seznam desek](https://github.com/grblhal/controllers).
- Výhody: [Web Builder](https://github.com/grblHAL/drivers), ioSender/gSender, Ethernet. Nevýhody: bez WiFi WebUI, pendant pro 7" displej by bylo nutné napsat.

## 7" ESP32 displej jako pendant (HMI)

| Projekt | HW | Spojení | Stav |
|---|---|---|---|
| **[FluidTouch](https://jeyeager65.github.io/FluidTouch/)** ([GitHub](https://github.com/jeyeager65/FluidTouch)) | **Elecrow CrowPanel 7" Basic/Advance (ESP32-S3, 800×480)**, doporučená verze Advance | WiFi (WebSocket), **ESP-NOW** (FluidNC ≥ 4.1.0), UART, USB CDC | **v1.1.0 z 10. 10. 2026**; jogging, sondy, makra, soubory. Na FluidNC 4.x port 80 místo 81 |
| [FluidDial](https://djos1475.github.io/FluidDial-CYD/) | M5Dial, CYD 2,8" | UART 1 Mbaud / WebSocket | v1.5.2 |
| [CYD pendant s tlačítky](https://www.tindie.com/products/cyberneticsys/fluidnc-fluiddial-cyd-pendant-w-buttons-mount) | CYD | UART | hotový produkt |
| [PiBot CNC Pendant V4.0](https://www.cnx-software.com/2026/02/17/pibot-cnc-pendant-v4-0-a-handheld-bluetooth-and-rj12-controller-for-fluidnc-based-cnc-machines/) | ESP32 | UART | firmware pre-alpha |
| [Fluid-controller](https://github.com/gjkrediet/Fluid-controller) | ESP32 | WiFi/BT | komunitní |

### Možnosti podle typu displeje

- **Elecrow CrowPanel 7" (ESP32-S3):** FluidTouch se nahraje přes web installer (pozor na variantu Basic/Advance). Advance ~30–50 € ([exp-tech](https://exp-tech.de/en/products/dis02170a)).
- **Sunton ESP32-8048S070 (S3 N16R8, GT911):** FluidTouch oficiálně nepodporuje, port je reálný (stejný čip, LVGL). Volných GPIO je málo (IO17/IO18, UART0 IO43/44) → nejjednodušší je **WiFi/WebSocket nebo ESP-NOW**. [pinout](https://esp3d.io/esp3d-tft/version_1x/hardware/esp32-s3/sunton-70-8048/)
- **Waveshare ESP32-S3-Touch-LCD-7:** má RS485 i CAN ([Waveshare](https://waveshare.com/ESP32-S3-Touch-LCD-7.htm)), nutný vlastní port.
- **Vlastní pendant:** textový protokol Grbl (`?` → `<Idle|MPos:...>`, `$J=G91 X1 F500`, realtime `!`, `~`, `0x18`) přes UART nebo WebSocket.

> **Aktuální stav:** Používáme 7" displej s ESP32-P4, který FluidTouch nepodporuje. Displej má vlastní firmware a přes svůj port RS485 je Modbus masterem k měniči.

## Externí drivery (DM542T / DM556T)

- DM542T: [~23 € eBay.de](https://www.ebay.de/itm/204393996963), [17,88 USD StepperOnline](https://www.omc-stepperonline.com/stepper-motor-driver/dm542s.html).
- Optické vstupy vyžadují ~7–16 mA, přímé 3,3 V z ESP32 je na hranici → deska s výstupy 5 V (6x) nebo buffer **74HCT125**.
- FluidNC: `pulse_us: 4–5`, `dir_delay_us: 5`, PUL/DIR často invertovat (`:low`), ENA = disable (invertovat). [wiki](https://github-wiki-see.page/m/Longus/FluidNC/wiki/External-Stepper-Motor-Drivers)

> **Pozor:** Nemíchat externí drivery s logikou 5 V a drivery Trinamic na stejné logice 5 V.

## Koncové spínače, homing, sonda, E-stop, napájení

| Oblast | Doporučení |
|---|---|
| Koncové spínače | mikrospínače **NC** + stíněný kabel, nebo indukční NPN (NJK-5002C, 6–36 V) na izolované vstupy |
| Homing | nejdříve Z nahoru, potom X a Y. Etapa 1: jen Z s jedním spínačem |
| Dvojitá osa Y | `motor0` + `motor1`, **každý s vlastním spínačem**, osu se squaringem dát do **samostatného homing cyklu** ([#19](https://github.com/bdring/FluidNC/issues/19), [#564](https://github.com/bdring/FluidNC/issues/564)) |
| Sonda Z | destička na vstup probe + krokosvorka na frézu, `G38.2 Z-20 F100`; později tool length setter |
| **E-stop** | hřibové tlačítko se **2 NC kontakty**: (1) hardwarově odpojí stykač 48 V driverů a zastaví vřeteno (svorka STOP měniče nebo odpojení napájení); (2) vstup řídicí desky. Samotný softwarový E-stop nestačí |
| Napájení motorů | **Mean Well LRS-350-48** (7,3 A, ~900–1 100 Kč přes TME/GM/RS); pro 4× NEMA23 3 A spíše **LRS-600-48**. Výstup snížit na ~46 V (rezerva pro DM542, max. 50 V) |
| Napájení logiky | samostatný Mean Well LRS-50-24 (deska, relé, senzory), galvanicky oddělený |
| Ovládání vřetena | VFD přes RS485 (nejlepší) nebo 0–10 V + relé na FWD; čerpadlo vodního chlazení přes `coolant: flood_pin` + průtokový spínač |

> **Aktuální stav:** Vřeteno je vzduchem chlazené (čerpadlo odpadá). FluidNC řídí měnič variantou 0–10 V + relé (start na X1), RS485 obsluhuje displej ESP32-P4.

## Propojovací karta DB25 ze sady motorů

Pětiosá karta pro paralelní port (Mach3/LPT) je pasivní: jen oddělovače a optočleny, žádný procesor. Proto ji jde řídit přímo z ESP32 s FluidNC. USB karta Mach3 by nešla (vlastní procesor a protokol).

| Část karty | Co umí | Použití u nás |
|---|---|---|
| Výstupy os X, Y, Z, A, B | konektor +5V / P (step) / D (dir) / EN, logika 5 V, společná anoda i katoda | X → X, Y1 → Y, **Y2 → A** (samostatný STEP/DIR pro auto-squaring), Z → Z, B rezerva |
| Vstupy P10, P11, P12, P13, P15 | s optočleny, spínání proti GND, napájení karty 12–24 V | P12 X, P13 Y1, P11 Y2, P15 Z, P10 E-stop |
| Výstup 0–10 V | oddělený optočlenem, řízený PWM na pinu P1 | otáčky vřetena → AI + GND měniče EV210 |
| Relé (spindle switch) | 10 A / 250 V | start vřetena → X1–COM měniče; ovládací pin karty ověřit měřením |
| Napájení | 12–24 V (s ochranou proti přepólování), logika 5 V z PC5V | 24 V ze snižovacího měniče z 36 V; 5 V společně s ESP32 |

**Zapojení:**
- ESP32 (3,3 V) → **74HCT125** napájený z 5 V → piny DB25 (nebo svorky P2–P17). Karta čeká logiku 5 V, přímé 3,3 V je na hranici.
- Driver DM556: PUL+, DIR+, ENA+ na +5V karty, PUL−, DIR−, ENA− na P, D, EN (společná anoda).
- Koncové spínače X, Y1, Y2 mikrospínače s kladkou zapojené jako NC, Z indukční čidlo NPN 24 V. Sonda pro nulování Z jde přímo na vstup ESP32 (karta má jen 5 vstupů).
- Ve FluidNC: `pulse_us: 4–5`, `dir_delay_us: 5`, Y jako dva motory (`motor0` Y1, `motor1` Y2 na pinech osy A) s vlastními spínači.

## Doporučená sestava (varianta A: FluidNC na klasickém ESP32)

| Etapa | Komponenta | Orientační cena |
|---|---|---|
| Z | **6x CNC Controller** + FluidNC 4.1.1 | ~1 250–1 600 Kč |
| Z | izolovaný modul RS485 (pro VFD) | ~15–25 USD [neověřeno] |
| Z | DM542T/DM556T + NEMA23 3 Nm + SFU1605 | ~1 500–2 500 Kč |
| Z | LRS-600-48 + LRS-50-24 | ~1 500–2 000 Kč |
| Z | E-stop, stykač, spínače, touch plate, stíněné kabely, EMI filtr | ~1 500–2 500 Kč |
| XY | +3× driver + 3× NEMA23 (X, Y1, Y2), spínače | ~4–6 tis. Kč |
| HMI | 7" displej ESP32-P4 s vlastním firmwarem (původně ESP32-S3 + FluidTouch) | už máme |

Rozšíření ze Z na XYZ znamená jen změnu YAML a zapojení dalších driverů.

**Varianta B:** PiBot V5.77 (ESP32-S3) + FluidNC 4.1.1: nativní USB, ale mladší větev. **Varianta C:** grblHAL na Teensy 4.1: pro serva a Ethernet, bez WiFi.

## Rešerše 28. 11. 2026: drivery s RS485 a komunikace

**Řízení pohybu zůstává STEP/DIR.** Koordinovaný pohyb tří os po Modbusu FluidNC ani grblHAL neumí a odezva Modbus RTU (milisekundy na dotaz) na interpolaci nestačí. RS485 má smysl pro vřeteno, diagnostiku a displej.

### Drivery

| Varianta | RS485 | Napájení | Cena za osu | Hodnocení |
|---|---|---|---|---|
| DM556 + 57HS82 2,2 Nm (otevřená smyčka, sada HLTNC) | ne | do 50 V | ~970 Kč vč. zdroje a karty | levné; ztrátu kroku nepozná |
| **HBS57 + 57HSE2.2N 2,2 Nm se snímačem** (uzavřená smyčka) | ne | 24–50 V | [42–52 USD](https://www.aliexpress.us/item/3256805689056136.html) | ✅ **nejlepší poměr**: ztrátu kroku dorovná, při přetížení dá alarm |
| StepperOnline CL57T V4.1 + motor se snímačem | ne | 24–48 V, vstupy 5/24 V, 500 kHz | driver [36 USD](https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41), sada 4 os 3 Nm [310–405 USD](https://www.ebay.com/itm/335330692489) | značková varianta s EU skladem |
| MKS SERVO57D | Modbus RTU, CAN | **jen 12–24 V** ([manuál](https://github.com/makerbase-motor/MKS-SERVO42D-57D)) | ~30 USD bez motoru | ❌ na NEMA23 u frézky málo napětí, chybí zkušenosti z frézek |
| Leadshine/StepperOnline CL2C-RS57, CL57RS | Modbus RTU | 24–48 V | ~90–103 USD | ❌ určené pro polohování po sběrnici, pulzní vstup pomalý (10 kHz) |
| iCL57-RS23 (integrovaný, 2,3 Nm) | Modbus RTU | 20–50 V | [~95 USD](https://www.omc-stepperonline.com/icl-series-nema-23-integrated-rs485-closed-loop-stepper-motor-2-3nm-325-71oz-in-20-50vdc-w-14-bit-encoder-icl57-rs23) | drahé, STEP/DIR spolu s Modbusem neověřeno |

- U osy Y se dvěma motory je uzavřená smyčka nejcennější: ztráta kroků na jednom motoru by portál zkřivila.
- Alarmové výstupy driverů (NC) zapojit do série na `fault_pin` FluidNC (okamžité zastavení, kritický alarm). Výstupy bývají 5–24 V, na vstup ESP32 jen přes optočlen nebo izolovaný vstup desky.

### Řídicí deska místo DB25 karty

[6x CNC Controller](https://www.elecrow.com/6x-cnc-controller-for-fluidnc.html) (49 USD, Elecrow) má 6 výstupů STEP/DIR/EN s úrovní 5 V (bez převodníku 74HCT125), 8 vstupů (podle [CNX](https://www.cnx-software.com/2025/01/30/fluidnc-compatible-cnc-controller-supports-6-stepper-drivers-web-based-configuration/) izolované, Elecrow to neuvádí), vstup E-stop, 2× MOSFET 3 A a patici na moduly: **izolovaný RS485** (15 USD), 0–10 V (11 USD), relé (8 USD), RJ12 pro pendant/displej (8 USD). Napájení **12–30 V**, ze zdroje 36 V tedy přes snižovací měnič na 24 V.

### Vřeteno po RS485 z FluidNC

Obecný typ `ModbusVFD` (od FluidNC 4.0.2) bere příkazy jako šablony. Příkazy EV210 (0x2000: 1 vpřed, 6 stop; 0x1000: 0–10000 = 0–100 % max. frekvence) jsou stejné jako u typu H2A ([H2A.cpp](https://raw.githubusercontent.com/bdring/FluidNC/main/FluidNC/src/Spindles/VFD/H2A.cpp)). Klíče ověřené ve zdrojovém kódu ([ModbusVFD.h](https://raw.githubusercontent.com/bdring/FluidNC/main/FluidNC/src/Spindles/VFD/ModbusVFD.h), [VFDSpindle.cpp](https://raw.githubusercontent.com/bdring/FluidNC/main/FluidNC/src/Spindles/VFDSpindle.cpp)):

```yaml
ModbusVFD:
  uart_num: 2
  modbus_id: 1
  model: EV210
  min_RPM: 8000
  max_RPM: 24000
  cw_cmd: "06 20 00 00 01 > echo"
  off_cmd: "06 20 00 00 06 > echo"
  set_rpm_cmd: "06 10 00 rpm%*100 > echo"
  spinup_ms: 10000
  spindown_ms: 10000
```

Škálování `rpm%*100` je převzaté z H2A, na stroji ověřit (čtení 0x101D „communication setting value“). Měnič: P0-02 = 2, P0-03 = 9, Pd-00 = 5, Pd-01 = 3 (9 600 Bd 8-N-1, ověřeno na kusu). Pd-04 (timeout) nastavit, aby se vřeteno při ztrátě spojení zastavilo.

### Displej ESP32-P4

- Na jedné sběrnici smí být jen jeden Modbus master. Buď FluidNC řídí měnič po RS485 (otáčky z G-kódu M3 S…), nebo displej, a měnič se pak řídí svorkami 0–10 V a relé.
- Displej jako pendant: samostatná linka `uart_channel` (bod–bod, textový protokol Grbl jako FluidDial: stav `<Run|MPos:…>`, jog `$J=…`, realtime `!` `~`), přes RS485 převodníky na obou koncích nebo přes RJ12 modul desky; záloha WiFi/WebSocket. FluidTouch ESP32-P4 nepodporuje.

## Doporučení pro náš stroj

- Řídicí deska: **6x CNC Controller** s FluidNC 4.1.1 a moduly 0–10 V, relé a RJ12 pendant; napájení samostatným zdrojem 24 V. Karta DB25 ze sady jako záloha. Verzi 4.0.4 nepoužívat.
- Drivery: 4× DM556 (X, Y1, Y2, Z), osa Y se dvěma motory a auto-squaringem. Uzavřená smyčka (HBS57 / CL57T) jako volitelná náhrada.
- Vřeteno: řízení svorkami (modul 0–10 V desky, start modulem relé na X1, chyba TA/TC na vstup desky).
- HMI: 7" ESP32-P4 s vlastním firmwarem: ovládací panel přes UART k FluidNC, měnič EV210 po RS485 jen čte.
- E-stop hardwarově přes stykač, ne jen softwarově.
