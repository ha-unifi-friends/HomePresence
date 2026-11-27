# Konzept – Advanced Presence

> Schlanke Neuentwicklung nach dem Vorbild von [Bifrost](https://github.com/magi1982/bifrost): gleiche Grundidee
> (lokal, erklärbar, Sicherheit vor Bequemlichkeit), aber auf drei Fragen reduziert und als HA-Integration gebaut.

## 1 · Ziel

Drei Fragen, jede als normale Home-Assistant-Entität:

| Frage | Antwort |
|---|---|
| **Wo ist wer?** | pro Person: *Raum* · `home` · `arriving` · `leaving` · `away` (oder unbekannt) |
| **Wer ist sonst noch da?** | Gäste im Haus (Anzahl, mit Namen, wenn bekannt) · Fremde draussen |
| **Ist jemand daheim?** | Haus belegt / leer / unbekannt · pro Bereich belegt mit den Personen darin |

**Nicht** Ziel: eine Alarmanlage steuern. Die Integration gibt kein «scharf schalten»-Signal und schaltet nie etwas
unscharf. Wer Alarmo anbinden will, nutzt eine Automation mit Bestätigung (siehe §9).

## 2 · Was gegenüber Bifrost anders ist

| Bifrost | Advanced Presence | Warum |
|---|---|---|
| App (Add-on) mit eigener Oberfläche, 12 Tabs | **HA-Integration** (HACS), Einrichtung im Config Flow, Anzeige in normalen Dashboards | läuft auf jeder HA-Installation; echte Entitäten mit `unique_id` |
| Entitäten per `POST /api/states` – bleiben nach Absturz stehen | Entitäten gehören der Integration; schlägt eine Auswertung fehl oder wird entladen, sind **alle `unavailable`** | kein veralteter Wert, den niemand mehr prüft |
| Eigener WebSocket-Client, eigene Ereignis-Datenbank | Event-Bus, Registries und Recorder von HA | weniger eigener Code an heiklen Stellen |
| Eigene Personenliste | **HA-Personen** (die ihre Tracker schon kennen) + Extras pro Person | nichts doppelt pflegen |
| Muster-Engine mit verschachteltem UND/ODER/NICHT, Kalenderwörter, Grundriss | feste, nachvollziehbare Reihenfolge der Belege + 3 Lern-Muster | testbar, erklärbar; ~1'900 statt ~8'300 Zeilen |
| Ziel: Signal an die Alarmanlage nach 30 Tagen Freigabe | Ziel: Präsenz für Komfort-Automationen | der riskante Teil fällt weg |

Was bleibt: lokal, keine Cloud, keine Fremdbibliotheken, jeder Wert mit **Gründen** (`reasons`) und **Quellen**
(`sources`), Kinder ohne Handy sind nie «weg», sondern «unbekannt», Lernen nur aus Fakten und nur als Vorschlag.

## 3 · Aufbau

```
 HA-Zustände ──▶ discovery.py ──▶ core/ (reines Python, ohne HA) ──▶ Entitäten
 Registries      Signale + Setup     persons · areas · patterns        sensor · binary_sensor · switch
 Frigate-MQTT ──▶ core/frigate.py      learning (Auto-Muster)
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
| Kamera | Frigate `sensor.*_person_count`, `binary_sensor.*_person_occupancy` | Personen pro Bereich |
| Gesicht | Frigate-MQTT `frigate/events` → `sub_label` | Person im Raum / draussen |
| Gäste-WLAN | konfigurierte Zähler-Sensoren | Gästezahl |

Eigene Entitäten werden nie zurückgelesen.

## 5 · Personen: die Reihenfolge der Belege

Der erste passende Beleg gewinnt:

1. **Raum** – Gesicht auf einer Innenkamera (≤ 2 min) oder Bermuda-Raumsensor → *dieser Bereich*.
2. **Geht** – war drinnen, danach ging eine Eingangstür auf, seither nichts mehr im Raum, GPS schon weg, aber WLAN /
   Bluetooth hängen noch nach → `leaving` (höchstens 10 min, mit nachhängendem WLAN bis 30 min).
3. **Drinnen** – WLAN oder Bluetooth daheim, oder mit eigenem Code aufgeschlossen → `home`.
4. **Nur GPS daheim** – kam von *weg*: `arriving`, bis eine Eingangstür aufgeht (oder WLAN/Raum es bestätigt) oder
   10 min vergangen sind; sonst `home` (niedrige Sicherheit).
5. **Annäherung** – GPS < 1 km und mindestens 50 m näher als beim letzten Fix, oder Gesicht auf einer Aussenkamera →
   `arriving`. Hält, solange die Person nicht wieder wegfährt.
6. Sonst `away` (mit GPS-Zone als Attribut, z. B. «Arbeit») – oder **unbekannt**, wenn es keine Quelle gibt.

Jede Person bekommt `confidence` (high/medium/low), `sources`, `reasons`, `since`, `last_area`, `distance_m`.

## 6 · Muster

Alle Zahlen sind **Untergrenzen** («mindestens N»), nie eine Schätzung nach oben. Jedes Muster nennt seine Gründe.

### Gäste im Haus (`sensor.…_guests`)
Das Maximum aus:
1. **Bekannter Besuch** – HA-Personen, die als «regelmässiger Besuch» eingetragen und daheim sind (mit Namen).
2. **Räume ohne Erklärung** – Bereiche mit *stetiger* Präsenz (mmWave seit ≥ 30 s, Kamera), in denen keine Person
   des Haushalts geortet ist, minus Haushaltsmitglieder ohne Raum (sie könnten dort sein). PIR-Bewegung zählt
   hier **nicht** – eine Person, die durchs Haus läuft, löst mehrere PIR aus.
3. **Kameras** – Personen auf Innenkameras minus Haushaltsmitglieder, die drinnen sein könnten.
4. **Gäste-WLAN** – Geräte im Gäste-WLAN.
5. **Aktivität, während alle weg sind** – mindestens 1.
6. **Gästemodus** – Schalter, mindestens 1.

### Fremde draussen (`sensor.…_strangers`)
Personen auf Aussenkameras bzw. in Aussen-Zonen von Frigate **ohne bekanntes Gesicht**, nach 10 s Gnadenfrist
(Gesichtserkennung braucht einen Moment), minus Personen, die gerade `arriving` sind (könnten sie sein). Ohne MQTT:
Personenzähler der Aussenkameras minus geortete Personen draussen. Attribute: Kameras, seit wann.

### Haus (`sensor.…_house`, `binary_sensor.…_house_occupied`)
*Belegt*, sobald jemand vom Haushalt daheim ist, Gäste da sind oder drinnen etwas los ist. *Leer* nur, wenn **alle**
im Haushalt `away` sind (niemand unbekannt) und drinnen nichts ist. Sonst *unbekannt*.

### Bereiche (`binary_sensor.…_<bereich>_occupied`)
Pro HA-Bereich: belegt durch Bewegung (5 min Nachlauf), Präsenz, Kamera oder eine geortete Person. Attribute: wer
dort ist, wie viele die Kamera sieht, welche Sensoren.

## 7 · Auto-Muster (Lernen)

Gelernt wird nur aus Fakten – nie aus den eigenen Schlüssen – und nur als **Vorschlag**
(`sensor.…_suggestions`, übernehmen/ablehnen per Dienst `advanced_presence.accept_suggestion` / `dismiss_suggestion`):

| Muster | Wann | Vorschlag |
|---|---|---|
| **Lauter Sensor** | Bewegung/Präsenz löst ≥ 3× aus, während das Haus seit ≥ 30 min nachweislich leer ist (alle weg, kein Besuch, keine Tür) | «Katze / Saugroboter / Durchzug – ignorieren?» Ignoriert zählt der Sensor nicht mehr für Haus und Gäste, der Bereich zeigt ihn weiter. |
| **Gerät gehört zu …** | ein niemandem zugeordneter WLAN-/Bluetooth-Tracker kommt und geht ≥ 5× zusammen mit einer Person (≥ 80 % innerhalb 5 min) | «gehört zu Anna?» → wird Tracker der Person |
| **Stationäres Gerät** | Tracker ist seit ≥ 14 Tagen ununterbrochen daheim | «kein Mensch (TV, Lautsprecher) – ignorieren?» |

Gespeichert wird wenig: Zähler und die letzten 30 Wechsel pro Gerät/Person (`.storage/advanced_presence.*`).

## 8 · Robustheit und Datenschutz

- **Kein stehengebliebener Wert:** Auswertung fehlgeschlagen oder Integration entladen → alle Entitäten `unavailable`
  (Test: `test_entities_unavailable_when_evaluation_fails`).
- **Kinder ohne Handy** sind nie `away`, sondern unbekannt. Damit ist das Haus nie «leer», solange sie nicht
  sichtbar sind, und sie können Aktivität erklären (keine falschen Gäste).
- **Gesichter** bleiben in Frigate; die Integration sieht nur den Namen und die Kamera.
- Keine Cloud, keine Telemetrie, keine Abhängigkeiten ausser Home Assistant.

## 9 · Weitere Vorschläge (Roadmap)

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
- **Zähllinie an der Haustür** mit Frigate-Zonen (*betreten* → *drinnen*) für eine genauere Gästezahl.

**Ideen mit Family Quest**
- **Anmeldung am Family-Quest-Tablet** als Quelle: «Mia hat sich im Wohnzimmer angemeldet» → Mia daheim, im Raum.
  Das löst das Kind-ohne-Handy-Problem ohne zusätzliche Hardware.
- **Stundenplan / Familienkalender** aus Family Quest: «Schule bis 15:30» → Mia sicher nicht daheim.
- Family Quest liest umgekehrt `sensor.advanced_presence_<person>` für Begrüssung am Kiosk, Ämtli beim Heimkommen,
  Spiel-Einladungen nur an Anwesende.

**Bewusst weggelassen**
Eigene Oberfläche mit Tabs, Grundriss-Editor, verschachtelte Ablauf-Logik, Kalenderwort-Lernen, Freigabe-Prozess
für ein Alarm-Signal. Kommt etwas davon zurück, dann nur, wenn echte Daten zeigen, dass es die Antworten verbessert.

## 10 · Hardware – was es braucht

| Stufe | Was | Ergebnis |
|---|---|---|
| **Minimum** | Companion App (GPS) pro Person, WLAN-Tracker (UniFi), Tür- und Bewegungssensoren | daheim / kommt / geht / weg, Haus belegt |
| **Gut** | + mmWave-Präsenzmelder in den Haupträumen | Gästezählung über Räume, verlässliche Belegung |
| **Sehr gut** | + Bluetooth-Proxys (Shelly Gen2+/ESP32) mit Bermuda, Frigate mit Gesichtserkennung | Raum pro Person, Gäste per Kamera, Fremde draussen |
