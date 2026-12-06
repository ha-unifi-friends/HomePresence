# Konzept – HomePresence

> Schlanke Neuentwicklung nach dem Vorbild von [Bifrost](https://github.com/magi1982/bifrost): gleiche Grundidee
> (lokal, erklärbar, Sicherheit vor Bequemlichkeit), aber auf drei Fragen reduziert und als HA-Integration gebaut.

## 1 · Ziel

Drei Fragen, jede als normale Home-Assistant-Entität:

| Frage | Antwort |
|---|---|
| **Wo ist wer?** | pro Person: *Raum* · `home` · `arriving` · `leaving` · `away` (oder unbekannt) – mit **Wahrscheinlichkeit in %** |
| **Wer ist sonst noch da?** | Gäste im Haus (Anzahl, mit Namen, wenn bekannt) · Fremde draussen |
| **Ist jemand daheim?** | Haus belegt / leer / unbekannt · pro Bereich belegt mit den Personen darin |

**Nicht** Ziel: eine Alarmanlage steuern. Die Integration gibt kein «scharf schalten»-Signal und schaltet nie etwas
unscharf. Wer Alarmo anbinden will, nutzt eine Automation mit Bestätigung (siehe §9).

## 2 · Was gegenüber Bifrost anders ist

| Bifrost | HomePresence | Warum |
|---|---|---|
| App (Add-on) mit eigener Oberfläche, 12 Tabs | **HA-Integration** (HACS), Einrichtung im Config Flow, Anzeige in normalen Dashboards | läuft auf jeder HA-Installation; echte Entitäten mit `unique_id` |
| Entitäten per `POST /api/states` – bleiben nach Absturz stehen | Entitäten gehören der Integration; schlägt eine Auswertung fehl oder wird entladen, sind **alle `unavailable`** | kein veralteter Wert, den niemand mehr prüft |
| Eigener WebSocket-Client, eigene Ereignis-Datenbank | Event-Bus, Registries und Recorder von HA | weniger eigener Code an heiklen Stellen |
| Eigene Personenliste | **HA-Personen** (die ihre Tracker schon kennen) + Extras pro Person | nichts doppelt pflegen |
| Muster-Engine mit verschachteltem UND/ODER/NICHT, Kalenderwörter, Grundriss | feste, nachvollziehbare Reihenfolge der Belege, Prozente nach Bayes, 4 Lern-Muster | testbar, erklärbar; ~2'300 statt ~8'300 Zeilen |
| Ziel: Signal an die Alarmanlage nach 30 Tagen Freigabe | Ziel: Präsenz für Komfort-Automationen | der riskante Teil fällt weg |

**Abgrenzung zu [Advanced Presence Detection](https://github.com/Vicingtosh/Advanced-Presence-Detection):** jene
Integration hält *einen Raum* belegt, solange jemand still sitzt (Bewegung + Controls wie Tür zu, TV läuft). Sie kennt
keine Personen. Ihr Sensor (`occupancy`) wird hier automatisch als stetige Präsenz genutzt – die beiden ergänzen sich.

**Name:** HomePresence, Domain `homepresence`. Die Domain `home_presence` benutzen schon zwei andere
Repos (UniFi/Omada- und nmap-Präsenz) – darum ohne Unterstrich, damit beide nebeneinander installiert werden können.

Was bleibt: lokal, keine Cloud, keine Fremdbibliotheken, jeder Wert mit **Gründen** (`reasons`) und **Quellen**
(`sources`), Kinder ohne Handy sind nie «weg», sondern «unbekannt», Lernen nur aus Fakten und nur als Vorschlag.

## 3 · Aufbau

```
 HA-Zustände ──▶ discovery.py ──▶ core/ (reines Python, ohne HA) ──▶ Entitäten
 Registries      Signale + Setup     persons · areas · patterns        sensor · binary_sensor · switch
 Frigate-MQTT ──▶ core/frigate.py      probability (Prozente)
                                      learning (Auto-Muster)
```

- **`core/`** kennt Home Assistant nicht. Ein Aufruf `Engine.evaluate(signale, jetzt)` liefert das ganze Ergebnis.
  Dadurch lässt sich jede Situation als kurzer Test schreiben (`tests/core/`).
- **`discovery.py`** übersetzt HA → Kern: welche Entität welche Art Signal ist (nur HA-Standards: Domain,
  `device_class`, `source_type`, Plattform), in welchem Bereich sie liegt (Entität, sonst Gerät).
- **`coordinator.py`** rechnet bei jeder relevanten Zustandsänderung (1 s entprellt), alle 20 s und bei jedem
  Frigate-Ereignis neu. Fehler → `UpdateFailed` → alle Entitäten `unavailable`.

## 4 · Signale (automatisch erkannt)

| Art | Woran erkannt | Wofür |
|---|---|---|
| GPS | `device_tracker`, `source_type: gps` (Companion App) | home / Zone / Entfernung → *arriving* |
| WLAN | `device_tracker`, `source_type: router` (UniFi …) | daheim (Raum unbekannt) |
| Bluetooth | `device_tracker`, `source_type: bluetooth_le` | daheim |
| Raum | Bermuda `sensor.*_area` (automatisch, wenn auf demselben Gerät wie ein Tracker der Person) | Raum |
| Bewegung | `binary_sensor`, `device_class: motion` | Bereich belegt (mit Nachlaufzeit) |
| Präsenz | `binary_sensor`, `occupancy`/`presence` (mmWave) | Bereich belegt, **Gästezählung** |
| Tür | `binary_sensor`, `door`/`garage_door`/`opening` | Eintritt bestätigt, *leaving* |
| Schloss | `lock` mit `changed_by` | Eintritt einer bestimmten Person |
| Schloss | Nuki über MQTT: `nuki/+/lockActionEvent` mit Code-ID (Code oder Fingerabdruck am Keypad) | Eintritt einer bestimmten Person |
| Kamera | Frigate `sensor.*_person_count`, `binary_sensor.*_person_occupancy` (Kamera oder Zone) | Personen pro Bereich |
| Kamera | UniFi Protect `binary_sensor.*_person_detected` (erkannt am `translation_key`, nicht an der Entity-ID) | mindestens 1 Person im Bereich der Kamera, 60 s Haltezeit |
| Kennzeichen | UniFi Protect `event.*_vehicle` (`license_plate`, OCR-Alternativen) | eigenes Auto → *arriving* |
| Gesicht | Frigate-MQTT → erkanntes Gesicht mit Score | Person im Raum / draussen |
| Kennzeichen | Frigate-MQTT → erkanntes Kennzeichen am Auto | eigenes Auto in der Einfahrt → *arriving* |
| Gäste-WLAN | konfigurierte Zähler-Sensoren | Gästezahl |

Eigene Entitäten werden nie zurückgelesen.

## 5 · Personen: die Reihenfolge der Belege

Der erste passende Beleg gewinnt:

1. **Raum** – Gesicht auf einer Innenkamera (≤ 2 min; eine Frigate-Zone, die wie ein Bereich heisst, geht vor) oder
   Bermuda-Raumsensor → *dieser Bereich*. Ohne Raumsensor: der Bereich des Bluetooth-Scanners, der das Handy am
   besten hört (nur wenn der Tracker in den letzten 2 min gemeldet hat; siehe «Bluetooth-Raum»).
2. **Geht** – war drinnen, danach ging eine Eingangstür auf, seither nichts mehr im Raum, GPS schon weg, aber WLAN /
   Bluetooth hängen noch nach → `leaving` (höchstens 10 min, mit nachhängendem WLAN bis 30 min).
3. **Drinnen** – WLAN oder Bluetooth daheim, oder mit eigenem Code aufgeschlossen → `home`.
4. **Nur GPS daheim** – kam von *weg*: `arriving`, bis eine Eingangstür aufgeht (oder WLAN/Raum es bestätigt) oder
   10 min vergangen sind; sonst `home` (niedrige Sicherheit).
5. **Eingetreten** – war `arriving` (Gesicht draussen, eigenes Auto, GPS) und danach ging eine Eingangstür auf →
   `home`. Das hält 10 min auch ohne weitere Quelle; ein GPS-Fix, der *älter* ist als der Eintritt, hebt es nicht auf.
6. **Annäherung** – GPS < 1 km und mindestens 50 m näher als beim letzten Fix, Gesicht auf einer Aussenkamera oder
   eigenes Kennzeichen erkannt → `arriving`. Hält, solange die Person nicht wieder wegfährt.
7. **Erinnert** – eine Person *ohne Tracker* (Kind ohne Handy), die zuletzt durch einen Fakt daheim war (Gesicht,
   Eintritt, eigener Code), bleibt bis zu 2 h `home`; die Wahrscheinlichkeit sinkt dabei gegen 50 %.
8. Sonst `away` (mit GPS-Zone als Attribut, z. B. «Arbeit») – oder **unbekannt**, wenn es keine Quelle gibt.

**Ankunfts-Kulanz (Arrival Grace):** Beim Heimkommen hört Bluetooth das Handy oft schon durch die Wand – 2–3 min,
bevor die Person drin ist, und der Raum springt dabei zwischen Innenräumen. Darum gilt für Haushaltsmitglieder:
- **Beginn:** Wechsel von `away` auf daheim/`arriving` *zur Laufzeit*. Ein nach dem Neustart wiederhergestelltes
  «daheim» startet sie nie. Solange die Person ohnehin `arriving` ist (GPS, Kennzeichen …), zählt die Frist ab dem
  letzten solchen Moment.
- **Ende:** eine Eingangstür ging nach dem Beginn **auf und wieder zu** (dann ist sie drin), oder eigener Code am
  Schloss bzw. Gesicht auf einer Innenkamera, oder die Frist (Option `arrival_grace_minutes`, Vorgabe 5, 0 = aus) ist
  um – was zuerst kommt.
- **Während:** Zustand `arriving`, nicht der Raum. Den Raum, den der Tracker meldet, zeigt nur das Attribut
  `candidate_area`; er wird weder `area_id` noch `last_area` und belegt keinen Bereich. `arrival_grace_until` sagt, bis
  wann. Die Person darf eine Person auf einer Aussenkamera sein (siehe «Fremde draussen»).
- Eingangstüren = Option «Eingangstüren» (leer = jede Tür drinnen).

Jede Person bekommt `probability`, `home_probability` (siehe §6), `confidence` (high ≥ 90 %, medium ≥ 70 %, sonst
low), `sources`, `evidence` (jede Quelle mit ihrem Gewicht), `reasons`, `since`, `last_area`, `distance_m` – und
einen eigenen Sensor `sensor.homepresence_<person>_at_home_probability` in %.

## 6 · Wahrscheinlichkeit in %

Die Wahrscheinlichkeit wird **getrennt von der Entscheidung** gerechnet – so widerspricht sie ihr sichtbar, wenn die
Quellen sich uneinig sind (Beispiel: WLAN sagt daheim, GPS sagt 3 km weg → `home`, aber nur ~60 %).

**Verfahren:** Jede Quelle hat ein *Likelihood-Verhältnis* (LR): wie viel wahrscheinlicher ihre aktuelle Meldung ist,
wenn die Person daheim ist, als wenn sie weg ist. Start bei 50 % (Odds 1), alle LR werden multipliziert, das Ergebnis
wird auf 1–99 % begrenzt – nie «sicher».

| Quelle | meldet daheim | meldet weg |
|---|---|---|
| WLAN (router) | × 20 | × 0.25 – Handys verlieren das WLAN im Schlaf |
| Bluetooth | × 10 | × 0.5 |
| GPS | × 8, ungenau (> 100 m) × 3 | × 0.07, weiter als 5 km × 0.02 |
| Raumsensor (Bermuda) | × 25 | × 0.6 |
| Gesicht auf Innenkamera | × (1 + 60 · Score) | – |
| eigener Code am Schloss | × 15 | – |
| Gesicht / eigenes Auto draussen | × 2 (auf dem Grundstück, noch nicht drin) | – |
| Eintritt nach Ankunft | × 15, danach × 4 während 10 min | – |

**Pro Zustand:**
- `home_probability` = Wahrscheinlichkeit «daheim» (Haus oder Grundstück) aus allen Quellen.
- `probability` = Wahrscheinlichkeit, dass **der angezeigte Zustand** stimmt:
  Raum = daheim × Raum-Sicherheit (Gesicht 0.95 × Score, Bermuda 0.8) · `home` = daheim · `away` = 1 − daheim ·
  `arriving` = 75 % bei GPS daheim / Score des Gesichts bzw. Kennzeichens / 60–90 % je nach Entfernung ·
  `leaving` = 70 % · unbekannt = keine Zahl.

**Alter und Doppelte:** Jeder Tracker zählt nach dem Alter seiner letzten Meldung: bis 6 h voll, dann abnehmend
(24 h → halb, 72 h → ein Fünftel, danach ein Zehntel). Mehrere Tracker derselben Art (z. B. drei Companion-App-
Geräte einer Person) sagen fast dasselbe – nur der frischeste zählt voll, jeder weitere einen Viertel. Ein GPS-Tracker
ohne Meldung seit 12 h entscheidet nicht mehr mit (ein eingefrorenes MacBook hält niemanden «daheim»).

**Gelernt, nicht nur geschätzt:** Die Tabelle ist der Start. Jede Quelle bekommt mit der Zeit ihr **eigenes**
Verhältnis (§9, «Zuverlässigkeit»): ein iPhone, das nachts ständig das WLAN verliert, zählt mit «weg» bald fast
nichts mehr; ein zuverlässiger Bluetooth-Tracker zählt mehr. So werden die Prozente pro Haushalt ehrlich.

### Bluetooth-Raum

| Baustein | liefert | Einrichtung |
|---|---|---|
| **Private BLE Device** (HA, mit IRK des iPhones) | Bluetooth-Tracker: verlässlich «daheim», auch ohne WLAN | IRK eintragen, Tracker unter *Quellen einer Person* zuordnen |
| **Bermuda** (Marketplace) | `sensor.…_area` = Raum | nichts: Bermuda übernimmt Private-BLE-Geräte selbst und legt ein **eigenes Gerät mit derselben Kennung** (`private_ble_device`, IRK) an – HomePresence findet den Raumsensor über diese gemeinsame Kennung |
| **ohne Bermuda** | Bereich des stärksten Scanners (`source` des Trackers → Bluetooth-Scanner → Gerät → Bereich) | Scanner (Shelly, ESPHome, Pi-Adapter) brauchen einen Bereich |

Regeln: Bermuda geht vor (meldet Bermuda «kein Raum», wird der Scanner nicht ersatzweise genommen). Der Scanner zählt
nur, wenn der Tracker in den letzten **120 s** gemeldet hat, und mit Raum-Sicherheit **0.6** statt 0.8 – Home Assistant
wechselt erst bei deutlich stärkerem Signal den Scanner; beobachtet: ein iPhone blieb über 8 min am alten Scanner
hängen, obwohl es längst im anderen Raum lag. Ein veralteter Raum ist schlimmer als keiner. Bermudas eigener Tracker
für dasselbe Handy ist kein zweiter Zeuge (zählt einen Viertel) und wird nie als «gehört zu» vorgeschlagen.

**Hysterese:** Ein neuer Bluetooth-Raum ersetzt den bisherigen erst, wenn er **60 s** am Stück gemeldet wird; bis dahin
steht er in `candidate_area`, und der Grund sagt «maybe moving to …». Springt der Raum zurück, wird er vergessen. Ein
Gesicht auf einer Innenkamera wechselt den Raum sofort.

**Fingerprint (Kalibrierung):** Im Kalibriermodus der Karte wird ein Gerät an eine Stelle gelegt und die Stelle im Plan
angetippt; 30 s lang wird jede Sekunde gelesen, wie stark jeder Scanner es hört (öffentliche API
`bluetooth.async_scanner_devices_by_address`, die rotierende Adresse kommt aus Bermudas `current_mac` bzw. Private BLE
`current_address`). Die Probe speichert pro Scanner den Median und die Anzahl; Scanner mit weniger als 5 Werten fallen
weg. Live: Vektor über alle Scanner (fehlend = −100 dBm), euklidischer Abstand zu jeder Probe, die 3 nächsten stimmen
mit Gewicht 1/d ab; Sicherheit = Anteil des Gewinners. Der Raum wechselt erst nach **2 gleichen Ergebnissen** hintereinander
(Option) oder sofort ab 90 % Sicherheit – deshalb gilt Bermudas 60-s-Hysterese hier nicht. Unter 50 % oder wenn Bermuda
einen Bereich **ohne Proben** meldet, entscheidet Bermuda (kNN kennt nur kalibrierte Räume). Raum-Sicherheit **0.85**.
Am Personensensor: `room_source`, `room_confidence`, `fingerprint` (nächste Proben).

## 7 · Frigate

Frigate ist die stärkste Quelle für *wer* und *wie viele* – und die einzige für Menschen ohne Handy.

**Zwei Wege, beide optional:**
1. **Entitäten der Frigate-Integration** (ohne Einrichtung): `sensor.<kamera|zone>_person_count` und
   `binary_sensor.<kamera|zone>_person_occupancy` → Personen pro Bereich. Der Bereich kommt vom Gerät der Kamera;
   hat ein Zonen-Zähler keinen Bereich, wird der Zonenname einem Bereich zugeordnet («garten_person_count» → Garten).
2. **MQTT** (wenn die MQTT-Integration läuft): `frigate/events` (Objekte mit Kamera, Zonen, `sub_label`,
   `recognized_license_plate`) und `frigate/tracked_object_update` (Frigate 0.16+: Gesichts- und Kennzeichen-Ergebnisse
   mit Score, sobald sie da sind). Es wird Frigates Standard-Präfix `frigate` gelesen; ohne MQTT oder Frigate
   passiert einfach nichts – bei der Einrichtung muss man dazu nichts angeben.

**Was daraus wird:**

| Frigate liefert | wird zu |
|---|---|
| Gesicht einer Person auf Innenkamera | Raum der Person, Wahrscheinlichkeit aus dem Score; Fakt für das Lernen |
| Gesicht einer Person draussen | `arriving` (noch nicht drin); mit Eingangstür danach → `home` |
| eigenes Kennzeichen (oder Name eines bekannten Kennzeichens) | `arriving`; mit Eingangstür → `home` |
| Gesicht, das Frigate kennt, aber keiner Person hier gehört (Gotti, Nachbarin) | Gast **mit Namen** (`faces`) |
| Personen auf Innenkameras | Gäste = gesehene Personen − Haushalt, der drinnen sein könnte |
| Person draussen ohne bekanntes Gesicht (nach 10 s) | **Fremde** – mit Kameras, Zonen, Dauer (`longest_s`) |
| Zone, die wie ein Bereich heisst | geht vor dem Bereich der Kamera (eine Kamera sieht Küche *und* Essplatz) |
| Zone in «Aussen-Zonen» | aussen, auch auf einer Innenkamera (Fenster zur Strasse) |

**Grenzen, bewusst:** Ein erkanntes Gesicht öffnet nichts und schaltet nichts unscharf – es ist ein starker *Hinweis*
(× 1 + 60 · Score), kein Schlüssel (Foto vor die Kamera, Geschwister). Gesichter und Bilder bleiben in Frigate; die
Integration sieht nur Name, Score, Kamera und Zonen, und nur im Arbeitsspeicher.

## 7b · UniFi Protect

Ohne Einrichtung, über die Protect-Integration von Home Assistant. Erkannt wird nach Plattform `unifiprotect` und
`translation_key` – die Entity-IDs sind je nach Sprache und Umbenennung verschieden (`…_person_erkannt`).

| Protect liefert | wird zu |
|---|---|
| «Person erkannt» (`person_detected`) | Kamera-Signal: mindestens 1 Person im Bereich der Kamera (Bereich des Geräts) |
| Bewegung der Kamera | Bewegung im Bereich (wie ein PIR) |
| Klingel-Sensor (`doorbell`, device_class occupancy) | **nichts** – ein Klingeln ist keine Präsenz |
| Fahrzeug-Event (`event.*_vehicle`) mit `license_plate` | eigenes Kennzeichen → `arriving` (5 min ab Event-Zeit); mit Eingangstür → `home` |

**Haltezeit:** «Person erkannt» ist nur an, solange Protect sein Event offen hat (oft 10–70 s), und die ganze
Integration fällt beim Wiederverbinden für ein paar Sekunden aus. Beides würde einen Bereich freigeben, obwohl noch
jemand da ist. Darum bleibt das Signal nach dem Ende oder Ausfall **60 s** an – aber nur, wenn es vorher *an* gesehen
wurde: ein «aus» nach einem Neustart zählt nie.

**Kennzeichen:** Zeit = Zeitstempel des Events (der Zustand), nicht `last_changed` – nach einem Neustart wäre das
sonst «gerade eben». Verglichen werden `license_plate`, `attributes.matchedName` und OCR-Alternativen aus
`attributes.topKCandidate` mit mindestens 85 % Konfidenz; O/Q gelten als 0, I als 1. Das gelesene Kennzeichen selbst
darf um **ein** Zeichen abweichen (eines mehr, weniger oder anders – ab 6 Zeichen), die Alternativen müssen genau
passen. Dasselbe Auto auf zwei Kameras kurz nacheinander ist einfach zweimal derselbe Hinweis. Wahrscheinlichkeit von
`arriving` = `confidence` des Events. Das Kennzeichen erscheint in keinem Grund, Log oder in der Diagnose.

**Grenzen:** Protect zählt keine Personen (nur ja/nein) – Gäste und Fremde sind damit «mindestens 1 pro Kamera».
Gesichtsnamen gibt Protect nicht an Home Assistant weiter; *wer* jemand ist, sagen weiterhin Handys (WLAN,
Bluetooth) und das eigene Kennzeichen. Eine Kamera ohne Bereich wird nicht benutzt und erscheint als Hinweis.

## 7c · Nuki-Keypad (Code oder Fingerabdruck)

Über die eigene MQTT-Schnittstelle der Nuki-Schlösser (wenn die MQTT-Integration läuft, ohne Einrichtung). Das Schloss
in Home Assistant hat **kein** `changed_by`; wer geöffnet hat, kommt nur live (nicht retained) auf
`nuki/<schloss-id>/lockActionEvent` als `<aktion>,<auslöser>,<auth-id>,<code-id>,<art>`:

| Meldung | wird zu |
|---|---|
| Öffnen (Aktion 1, 3 oder 5) mit Code-ID ≠ 0 | Schloss-Signal mit `changed_by = <schloss-id>:<code-id>` → «mit eigenem Code aufgeschlossen» (× 15, `home`, Fakt fürs Lernen) während `lock_ttl` (3 min) |
| Finger ohne Zuordnung (Code-ID 0) | nichts – wer es war, sagen Handy, Kennzeichen oder Kamera |
| Knopf am Schloss, Auto-Lock, Abschliessen | nichts |

**Zuordnung pro Person** unter *Schloss-Benutzer*: `7` (Code-ID 7 an jedem Schloss) oder `3A1B:7` (nur an diesem
Schloss – Code-IDs gelten je Schloss). `<auth-id>` ist das Keypad, nicht die Person. Code-IDs bleiben im Arbeitsspeicher
und in den Optionen; in der Diagnose erscheinen sie nicht. Im Grund steht das Schloss mit Art, z. B.
«lock.haustuer (fingerprint)».

**Türsensor:** Nukis `binary_sensor.<schloss>_door_sensor` kommt ohne Geräteklasse und wird darum nicht als Tür
erkannt. In Home Assistant «Anzeigen als → Tür» wählen – dann zählt er als Eingangstür (Eintreten, Verlassen).

## 8 · Muster

Alle Zahlen sind **Untergrenzen** («mindestens N»), nie eine Schätzung nach oben. Jedes Muster nennt seine Gründe.

### Gäste im Haus (`sensor.…_guests`)
Ein Gast wird nur aus **belastbaren** Hinweisen gemeldet. Der Zustand (und `binary_sensor.…_guests_present`) ist das
Maximum der **sicheren** Methoden:
1. **Bekannter Besuch** – HA-Personen, die als «regelmässiger Besuch» eingetragen und daheim sind (mit Namen).
2. **Kameras** – Personen auf Innenkameras minus Haushaltsmitglieder, die drinnen sein könnten; Gesichter, die
   Frigate kennt, die aber keiner Person hier gehören (`faces`).
3. **Gäste-WLAN** – Geräte im Gäste-WLAN.
4. **Aktivität, während alle sicher weg sind** – alle im Haushalt `away` *per Tracker* (GPS/WLAN/Bluetooth, nicht
   bloss «kein Raumsensor sieht sie»), niemand `arriving`, und drinnen Bewegung, Präsenz oder eine Tür – mindestens 1.
5. **Gästemodus** – Schalter, mindestens 1.

**Möglich** (nur Attribut `possible` mit `possible_reasons`, *nicht* im Zustand): **Räume ohne Erklärung**.
- Zone = **HA-Stockwerk** des Bereichs; ein Bereich ohne Stockwerk (oder ein Haus ohne Stockwerke) gehört zur Zone
  «ganzes Haus».
- Ein Bereich zählt nur, wenn dort **stetige** Präsenz (mmWave, Kamera) **≥ 5 min am Stück** besteht – PIR zählt nie
  (eine Person, die durchs Haus läuft, löst mehrere PIR aus),
- in derselben Zone **kein Haushaltsmitglied geortet ist oder in den letzten 10 min geortet war** (der Bluetooth-Raum
  ist verzögert und ungenau: Bermuda meldet «Gästezimmer», man sitzt aber im Büro daneben),
- und nach Abzug der Haushaltsmitglieder, die daheim sind, aber keinen Raum haben (jedes kann eine Zone erklären).

`possible_reasons` nennt pro Zone, warum gezählt wurde oder nicht, z. B. «OG: presence in Gang OG – SS located in
Gästezimmer 2 min ago, no guest». Beobachtet am 28.11.2026: Genau dieser Fall ergab vorher «1 Gast».

### Fremde draussen (`sensor.…_strangers`)
**unbekannt draussen = Personen draussen − bekannte Personen, die draussen sein können** (nie negativ).
- *Personen draussen:* Frigate-Objekte auf Aussenkameras bzw. in Aussen-Zonen (ohne bekanntes Gesicht erst nach 10 s
  – die Gesichtserkennung braucht einen Moment) oder die Personenzähler / «Person erkannt» der Aussenkameras – der
  grössere Wert.
- *Bekannte, die draussen sein können* – jede erklärt eine Person: `arriving` (auch in der Ankunfts-Kulanz),
  `leaving`, in einem Aussenbereich geortet, mit Gesicht draussen erkannt, oder gerade durch die Eingangstür
  hereingekommen (Haltezeit der Kamera + 10 s – die Aussenkamera hält ihre Erkennung noch).
- Der Grund nennt beides, z. B. «1 person(s) outside, 1 matched to known people who may be there: Anna (arriving)».
  Attribute: Kameras, Zonen, seit wann.

### Haus (`sensor.…_house`, `binary_sensor.…_house_occupied`)
*Belegt*, sobald jemand vom Haushalt daheim ist, Gäste da sind oder drinnen etwas los ist. *Leer* nur, wenn **alle**
im Haushalt `away` sind (niemand unbekannt) und drinnen nichts ist. Sonst *unbekannt*.

### Bereiche (`binary_sensor.…_<bereich>_occupied`)
Pro HA-Bereich: belegt durch Bewegung (5 min Nachlauf), Präsenz, Kamera oder eine geortete Person. Attribute: wer
dort ist, wie viele die Kamera sieht, welche Sensoren. Jeder Sensor wird beim Anlegen **einmal** seinem HA-Bereich zugeordnet – so
findet ihn `area_entities()` und eine Automation wie «alle Lichter aus, ausser wo jemand ist» kommt ohne Umweg über das
Attribut `area_id` aus. Verschiebt oder entfernt man ihn danach, bleibt das so.

### Licht aus, wo niemand ist (`homepresence.lights_off_unoccupied`, Button)

Konservativ: Licht geht nur in Bereichen aus, die sicher leer sind – ein funktionierender Sensor meldet dort (`known`),
niemand ist dort geortet, keine Bewegung in den letzten 5 min (`last_motion`). Bereiche ohne Sensor, mit Label
`presence_keep_on`, ausgenommene und Aussenbereiche (ausser auf Wunsch) behalten ihr Licht; Lichter ohne Bereich
werden nie geschaltet. Der Dienst rechnet vorher neu und gibt zurück, was aus ging und warum der Rest an blieb.

## 9 · Auto-Muster (Lernen)

Gelernt wird nur aus Fakten – nie aus den eigenen Schlüssen – und nur als **Vorschlag**
(`sensor.…_suggestions`, übernehmen/ablehnen per Dienst `homepresence.accept_suggestion` / `dismiss_suggestion`):

| Muster | Wann | Vorschlag |
|---|---|---|
| **Lauter Sensor** | Bewegung/Präsenz löst ≥ 3× aus, während das Haus seit ≥ 30 min nachweislich leer ist (alle weg, kein Besuch, keine Tür) | «Katze / Saugroboter / Durchzug – ignorieren?» Ignoriert zählt der Sensor nicht mehr für Haus und Gäste, der Bereich zeigt ihn weiter. |
| **Gerät gehört zu …** | ein niemandem zugeordneter WLAN-/Bluetooth-Tracker kommt und geht ≥ 5× zusammen mit einer Person (≥ 80 % innerhalb 5 min) | «gehört zu Anna?» → wird Tracker der Person |
| **Stationäres Gerät** | Tracker ist seit ≥ 14 Tagen ununterbrochen daheim | «kein Mensch (TV, Lautsprecher) – ignorieren?» |
| **Zuverlässigkeit** | sobald ein *Fakt* zeigt, wo eine Person ist (Gesicht drinnen, eigener Code, Eintritt – oder GPS > 2 km weg), wird jede *andere* Quelle der Person geprüft: hat sie dasselbe gemeldet? (höchstens 1× pro 5 min und Quelle) | kein Vorschlag – ab 10 Fakten auf jeder Seite ersetzt das gelernte Verhältnis den Startwert der Prozent-Rechnung |

**Einrichtungs-Hinweise** erscheinen in derselben Liste und lassen sich ebenso ablehnen:

| Hinweis | Wann |
|---|---|
| `no_area` | Bewegungs-, Präsenz- oder Türsensor oder Kamera (Protect «Person erkannt», Personenzähler) ohne Bereich – wird nicht genutzt |
| `no_local_tracker` | Haushaltsmitglied nur mit GPS – WLAN-Tracker oder Private BLE Device (IRK) ergänzen |
| `stale_tracker` | Tracker einer Person seit über 24 h ohne Meldung – zählt kaum noch; entfernen, wenn nicht dabei |

Gespeichert wird wenig: Zähler, vier Zahlen pro Quelle und die letzten 30 Wechsel pro Gerät/Person
(`.storage/homepresence.*`).

## 9b · Transparenz – warum?

- **`reason`** an jeder Entität: ein Satz mit den Quellen und ihrem Alter («Bewegung vor 2 min: … – hält noch 3 min»).
  Personen zusätzlich `evidence` (jede Quelle mit Gewicht und Alter), Bereiche `details` und `until`.
- **Logbuch:** jede Änderung mit Grund (Ereignis `homepresence_change`, beschrieben in `logbook.py`).
- **Dienst `homepresence.explain`:** die ganze Herleitung einer Entität (Quellen, Regel, Räume der letzten Stunde).
- **Dashboard-Karte** zum Kopieren: `docs/dashboard.md` (Markdown-Karte, keine Zusatzkarte nötig).

## 10 · Robustheit und Datenschutz

- **Kein stehengebliebener Wert:** Auswertung fehlgeschlagen oder Integration entladen → alle Entitäten `unavailable`
  (Test: `test_entities_unavailable_when_evaluation_fails`).
- **Kinder ohne Handy** sind nie `away`, sondern unbekannt. Damit ist das Haus nie «leer», solange sie nicht
  sichtbar sind, und sie können Aktivität erklären (keine falschen Gäste).
- **Gesichter** bleiben in Frigate; die Integration sieht nur den Namen und die Kamera.
- Keine Cloud, keine Telemetrie, keine Abhängigkeiten ausser Home Assistant.

## 11 · Weitere Vorschläge (Roadmap)

**0.2 – besser bedienbar**
- **Repairs statt Diagnose-Sensor:** jeder Vorschlag als HA-Reparatur mit «Übernehmen / Ablehnen»-Knopf.
- **«Stimmt nicht»** als Dienst pro Person (z. B. per Knopf im Dashboard) – stärkstes Lern-Signal, macht Fehler sichtbar.
- **Diagnose-Download** (mit maskierten Daten) für Fehlermeldungen.
- **Blueprints:** *Willkommen heim* (`arriving` → Licht/Heizung), *Licht folgt Person*, *Fremder an der Tür nachts →
  Aussenlicht + Push mit Frigate-Snapshot*, *Gäste da → Gäste-Szene, Durchsagen leiser*,
  *Alle weg → Push «Alarmo scharf schalten?»* (nur mit Bestätigung, nie unscharf).
- **Dashboard-Karte «Wer ist wo»** (optional, eigene Lovelace-Karte; Grundriss erst später).

**0.3 – genauer**
- **Nachbarräume lernen** (welcher Raum folgt auf welchen, mit Gehzeit) → Bermuda-Flackern dämpfen, unmögliche
  Sprünge verwerfen.
- **Ankunfts-Abläufe lernen** (Garagentor → Garderobe → WLAN) → `arriving` früher und auch für Personen ohne Handy.
- **Fremde in Stufen:** Strasse (vorbeigehen) · Grundstück · an der Tür > 30 s (verweilen), nachts strenger.
- **Zähllinie an der Haustür** mit Frigate-Zonen (Reihenfolge *Weg → Haustür* = rein, umgekehrt = raus) für eine
  genaue Zahl, wie viele Menschen im Haus sind.
- **Frigate-Kamera offline** erkennen (Kamera-FPS 0 / nicht verfügbar) und die Prozente der betroffenen Bereiche
  senken statt «niemand da» zu melden.
- **Kennzeichen von Besuch** (Grosseltern) → «Oma kommt» schon in der Einfahrt.
- **Kalibrierung sichtbar machen:** pro Prozent-Stufe zählen, wie oft der Zustand danach durch einen Fakt bestätigt
  wurde («von allen 80 %-Aussagen stimmten 83 %»).

**Ideen mit Family Quest**
- **Anmeldung am Family-Quest-Tablet** als Quelle: «Mia hat sich im Wohnzimmer angemeldet» → Mia daheim, im Raum.
  Das löst das Kind-ohne-Handy-Problem ohne zusätzliche Hardware.
- **Stundenplan / Familienkalender** aus Family Quest: «Schule bis 15:30» → Mia sicher nicht daheim.
- Family Quest liest umgekehrt `sensor.homepresence_<person>` für Begrüssung am Kiosk, Ämtli beim Heimkommen,
  Spiel-Einladungen nur an Anwesende.

**Bewusst weggelassen**
Eigene Oberfläche mit Tabs, Grundriss-Editor, verschachtelte Ablauf-Logik, Kalenderwort-Lernen, Freigabe-Prozess
für ein Alarm-Signal. Kommt etwas davon zurück, dann nur, wenn echte Daten zeigen, dass es die Antworten verbessert.

## 12 · Hardware – was es braucht

| Stufe | Was | Ergebnis |
|---|---|---|
| **Minimum** | Companion App (GPS) pro Person, WLAN-Tracker (UniFi), Tür- und Bewegungssensoren | daheim / kommt / geht / weg, Haus belegt |
| **Gut** | + mmWave-Präsenzmelder in den Haupträumen | Gästezählung über Räume, verlässliche Belegung |
| **Sehr gut** | + Bluetooth-Proxys (Shelly Gen2+/ESP32) mit Bermuda, Frigate mit Gesichts- und Kennzeichenerkennung | Raum pro Person, Kinder ohne Handy, Gäste mit Namen, Fremde draussen, eigenes Auto in der Einfahrt |
