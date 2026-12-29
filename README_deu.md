<!-- =============================================================================
URTC-TESTER
Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
============================================================================= -->

<p align="center">
  <img src="/images/URTC_TESTER_BANNER.svg" alt="URTC Tester Logo" width="100%">
</p>

# URTC Tester (Windows / Linux)

<p align="center">
  <a href="README.md">🇺🇸 English</a> |
  <a href="README_spa.md">🇪🇸 Español</a> |
  <a href="README_fra.md">🇫🇷 Français</a> |
  <a href="README_ita.md">🇮🇹 Italiano</a> |
  🇩🇪 <b>Deutsch</b> |
  <a href="README_zho.md">🇨🇳 简体中文</a> |
  <a href="README_jpn.md">🇯🇵 日本語</a> |
  <a href="README_por.md">🇵🇹 Português</a>
</p>

### Ein Live-CAN-Bus-Prüfer für die URTC-Platine: Er zeigt nur die Bedienelemente und die Telemetrie des angesteckten Werkzeugkopfs

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Sprache-Python-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/UI-Qt%20Quick-38d4e6.svg" alt="Qt Quick">
  <img src="https://img.shields.io/badge/Tests-1489-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Protokoll-CAN-yellow.svg" alt="CAN">
</p>

---

**Ehrlicher Zwischenstand: Was heute wirklich funktioniert:** die CAN-Nutzlast-Encoder für die auf Qt Quick migrierten Steuerungsfamilien (`advanced_protocol.py`) sind real und durch die Tests in `tests/` abgedeckt (`python -m pytest -q`). Die eigene CI dieses Repos (`.github/workflows/ci.yml`) führt sie ebenfalls aus, zusammen mit `ruff check`, `python -m mypy`, `tools/ci_validate.py`, einer Syntaxkompilierung jeder `.py`-Datei und den vier `verify_qt_*.py`-Skripten, sodass eine Regression dort den Build fehlschlagen lässt. Die vier `verify_qt_*.py`-Skripte im Repo-Root (`verify_qt_custom_frame.py`, `verify_qt_telemetry_watch.py`, `verify_qt_utility_panels.py`, `verify_qt_selftest.py`) sind echte, bewusst außerhalb von `tests/` gehaltene End-to-End-Prüfungen gegen einen simulierten Transport mit echter Cross-Thread-Signal-Zustellung - alle vier bestehen mit `QT_QPA_PLATFORM=offscreen python verify_qt_*.py`, was die CI ebenfalls ausführt. Das ist die ehrliche Obergrenze dessen, was automatisch verifiziert wird: die Transportschicht, die CAN-ID-/Byte-Layout-Verarbeitung und die Qt-Quick-Brückenlogik sind real und werden gegen simulierte Frames geprüft, nicht gegen echte Hardware - wie die „Bekannten Grenzen“ weiter unten bereits sagen, wurde dies ohne USB-Zugriff gebaut, sodass hier noch nichts gegen eine echte Platine geprüft wurde. `qt_tester.py` und `assets/qml/TesterDeck.qml` sind die reale, umfangreiche Implementierung (zusammen tausende Zeilen), geprüft durch die Tests mit simulierten Platinen und die Verify-Skripte, nie durch eine echte Platine.

---

> **Stand von Sicherheit (Safety) und Security:** Dieses Ökosystem ist kein zertifiziertes Sicherheitssystem, und es existiert noch keine bestückte URTC-Platine. Der Haupt-Bootloader prüft Firmware-Images mit CRC32 und einem Ed25519-Eintrag gegen eine Tabelle öffentlicher Schlüssel und speichert kein Geheimnis; offizielle Releases sind mit dem Image-Signaturschlüssel der Releases signiert, Bench-Builds vertrauen dagegen einem öffentlichen Entwicklungsschlüssel (`signing_key_kind: dev`), sodass jeder ein von einem Bench-Bootloader akzeptiertes Image erzeugen kann; an eine echte Platine wurde noch nichts gesendet. Lesen Sie die [Sicherheitsbasis](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/SECURITY_BASELINE.md) und das [Bedrohungsmodell](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/THREAT_MODEL.md), bevor Sie sich bei der Sicherheit einer Person auf eine Aussage in diesem Repository verlassen.

## 📋 Auf einen Blick

| | |
|---|---|
| Version | `0.6.7` |
| Reifegrad | Funktionsfähig |
| Tests | 1489 (`python -m pytest -q`) |
| Technik | Python / PySide6 / Qt Quick / live CAN bus diagnostics |
| Ziel | Der PC der Person, die es benutzt |
| Auf echter Hardware | Nur simuliert: gegen Emulatoren, Attrappen oder Simulatoren getestet; für diese Version ist kein Lauf auf echter Hardware vermerkt |

**Weiter zu:** [Überblick](#-überblick) · [Architektur](#-architektur) · [Funktionen](#-funktionen) · [Sicherheit](#-sicherheit-und-schutz) · [Schnittstellen](#-schnittstellen) · [Schnellstart](#-schnellstart) · [Tests](#-tests) · [Struktur](#-struktur-des-repositorys) · [Verwandte](#-verwandte-projekte)

<!-- urtc-section:status_tester -->
## 🚦 Projektstatus

🟢 fertig und überprüft · 🟡 funktioniert, mit bekannten Grenzen · 🟠 halb fertig oder nicht überprüft · 🔴 nicht gemacht oder funktioniert nicht. Nichts ist grün, wenn es nie auf echter Hardware lief.

| Teil | Status | Was das Repository belegen kann |
| --- | :---: | --- |
| Software | 🟡 | Läuft am PC und gegen den Simulator; nie an einer echten Platine ausgeführt. |
| Oberfläche | 🟡 | Das Fenster läuft und wird gegen eine simulierte Platine geprüft; nicht mit einem echten Adapter probiert. |
| Tests | 🟢 | Die Testsuite besteht bei jedem Push in der CI. |
| Echte Hardware | 🟠 | Noch kein Lauf an einer echten Platine: der Bankversuch steht noch aus. |
| Sprachen und Barrierefreiheit | 🟡 | Oberfläche und Hilfe gibt es in acht Sprachen; die Bedienung per Tastatur und Screenreader wurde nicht getestet |
| Dokumentation | 🟡 | README in acht Sprachen und Referenzdokumente; die Übersetzungen wurden nicht von Muttersprachlern geprüft. |

<!-- /urtc-section:status_tester -->

## 🎯 Überblick

Ein Live-CAN-Bus-Testwerkzeug für die URTC-Platine. Es verbindet sich
über denselben USB-CAN-Adapter, den auch der Flasher verwendet, fragt
die Platine, für welches ihrer 25 Werkzeugprofile sie aktuell per Jumper
konfiguriert ist, und zeigt nur die eigenen Steuerelemente und die
Telemetrie dieses Werkzeugs - nicht ein einziges Fenster, das versucht,
alle 25 gleichzeitig darzustellen. Alles, was es tut, ist ein
Laufzeitbefehl oder ein Telemetrie-Lesevorgang gegen die laufende
Anwendung; es berührt niemals die Flash, sodass es hier nichts gibt, das
die Platine weniger funktionsfähig zurücklassen könnte, als sie
begonnen hat.

### Beziehung zum Flasher

Der Tester und [URTC Flasher](https://github.com/JuanenRac/URTC-FLASHER) teilen sich denselben
Transport-Layer (die SLCAN- und SocketCAN-Klassen sind identisch), da
beide letztlich nur CAN-Frames auf denselben Adaptertyp bringen und von
ihm holen müssen, aber sie erledigen grundlegend unterschiedliche
Aufgaben:

| | Flasher | Tester |
|---|---|---|
| Berührt die Flash | Ja (das ist der ganze Sinn) | Nie |
| Spricht mit | Hauptsächlich dem Bootloader | Der laufenden Anwendung |
| Zweck | Firmware aktualisieren | Die tatsächliche Hardware eines Werkzeugkopfs testen/verifizieren |

Wenn Sie nicht sicher sind, welches Sie brauchen: wenn die Platine
bereits Firmware ausführt und Sie prüfen wollen, ob ein Werkzeug
tatsächlich funktioniert (die Heizung heizt, der Motor dreht sich, die
LED leuchtet), wollen Sie dieses.

## 🧩 Rolle in URTC

URTC-TESTER ist das Programm, das prüft, was ein URTC-Werkzeugkopf tatsächlich tut, während er seine Anwendung ausführt: Es verbindet sich über denselben USB-CAN-Adapter wie URTC-FLASHER, fragt die Platine, für welches ihrer 25 Werkzeugprofile sie gebrückt ist, und zeigt nur die Bedienelemente und die Telemetrie dieses Werkzeugs, nie ein Fenster, das alle 25 darstellen will. Alles, was es tut, ist ein Befehl zur Laufzeit oder ein Telemetrie-Lesezugriff; es berührt nie den Flash und kann eine Platine daher nicht schlechter zurücklassen, als es sie vorgefunden hat. Das Protokoll ist das von URTC-COMMON, und URTC-WEB-STUDIO bietet dieselben Abläufe im Browser.

## 🏛️ Architektur

<p align="center">
  <img src="images/architecture.svg" alt="Architektur von URTC-TESTER: wer es nutzt, was es enthält und wovon es abhängt" width="100%">
</p>

Wie die Teile dieses Repositorys zusammenpassen: wer es nutzt, was es enthält und wovon es abhängt. Das Bild wird aus `docs/architecture.json` gezeichnet und gegen den Code geprüft.

<!-- urtc-section:updates -->
### So wird aktualisiert

Dieses Programm kann nach einer neueren Version seiner selbst suchen: Die Schaltfläche „Nach Updates suchen“ fragt GitHub einmal und bietet ein signiertes Paket nur an, wenn es für Ihr System ist und neuer. Nichts wird von selbst geprüft oder installiert, solange Sie die Prüfung nicht einschalten, und ein Update braucht Ihre Bestätigung. Das Paket muss zu seinem SHA-256 und zur Signatur des im Programm angehefteten Release-Schlüssels passen; die vorherige Version bleibt erhalten und wird von selbst wiederhergestellt, wenn die neue nicht startet. `urtc-updater --cli package list|check|install|rollback` macht dasselbe auf der Kommandozeile für Flasher und Tester, und `install --file` funktioniert ohne Netzwerk.
<!-- /urtc-section:updates -->

<!-- urtc-section:screenshots -->
## 🖼️ Screenshots

Aufgenommen auf einem Prüfstand mit erfundenen Beispieldaten und ohne eine echte Anlage dahinter.

<p align="center">
  <img src="images/screenshots/deck.png" alt="Hauptfenster" width="100%">
</p>

<p align="center"><em>Das Fenster beim Öffnen: das Transport-Tor, der Sicherheitsmodus „nur lauschen“, die Werkzeugprofile und die Kontrollpunkte für Identität und Zustand.</em></p>

<p align="center">
  <img src="images/screenshots/heads.png" alt="Werkzeugköpfe am Bus" width="100%">
</p>

<p align="center"><em>Werkzeugköpfe am Bus: ein modellierter Bus mit sechs Köpfen, jeder in einem anderen möglichen Zustand (gewählt, Adresskonflikt, Fehler gehalten, im Bootloader, verloren und bereit).</em></p>

<p align="center">
  <img src="images/screenshots/history.png" alt="Verlauf" width="100%">
</p>

<p align="center"><em>Das Verlaufsfenster: alle Protokolle, die die Programme zu jeder Platine geschrieben haben, das neueste zuerst, jedes für sich geprüft, mit einer Spalte Signatur, die sagt, ob es signiert ist, mit welchem Ihrer Schlüssel, oder ob es ungültig ist.</em></p>

<p align="center">
  <img src="images/screenshots/updates.png" alt="Nach Updates suchen" width="100%">
</p>

<p align="center"><em>Das Update-Fenster: ein neueres signiertes Paket wird erst nach Ihrer Bestätigung installiert.</em></p>
<!-- /urtc-section:screenshots -->

## ✨ Funktionen

**Fehlerrekorder, optionale Funktionen, Rack-Prüfstand und Wärmebild (neu, nur mit Attrappen geprüft):** Das Steuerpult liest die Blackbox der Platine (`0x1A8` / `0x1A9`) und speichert sie als CSV und JSON, bei eingeschalteter Option automatisch einmal für jeden gemeldeten Fehler; es liest die Register, die der letzte HardFault hinterlassen hat (`0x1BC` / `0x1BD`, nur von einer Firmware mit eingeschalteter Absturzerfassung), und speichert sie als JSON; es schaltet die optionalen Firmware-Funktionen (`0x1AE` / `0x1AF`, standardmäßig aus, wirksam nach dem nächsten Einschalten; ein zweiter Schalter, `ALLOW_UPDATE_ACTIVE_ACTUATOR`, nimmt das Ende einer Aktualisierung einer Slave-Platine bei aktivem Werkzeug an: standardmäßig aus, mit Bestätigung und Eintrag im Protokoll); es hat ein simuliertes Werkzeug-Rack mit dem seriellen Protokoll von URTC-SMART-RACK, der Identität jedes Kopfes (Typ und Seriennummer) und dem Export einer Statusseite; und es zeigt das Wärmebild der thermischen Inspektion in Falschfarben (ein simuliertes Bild sagt das). Die Werkzeugnamen und -arten stammen jetzt aus den gemeinsamen Werkzeugprofilen von URTC-COMMON. Nichts davon wurde mit einer echten Platine benutzt.

**Heizer-PID (neu, nur mit Attrappen geprüft):** das Steuerpult liest den Zustand des Heizer-PID der Firmware (`0x1B9` / `0x1BA`: die geltenden Verstärkungen, den Zustand und den Ausgang des letzten Regelzyklus), speichert Verstärkungen (0 bis 600) und startet den Relais-Autotune oder bricht ihn ab, der die Spitze um den aktuellen Sollwert des Lötkolbens (100 bis 445 C) heizt und die gefundenen Verstärkungen speichert. Verstärkungen speichern und den Autotune starten verlangen die übliche Bestätigung, das Abbrechen nicht. Der simulierte Kopf der Kommandozeile (`--transport simulate`) beantwortet diese Frames ebenfalls. Die Funktion muss vorher bei den optionalen Funktionen eingeschaltet werden; nichts davon wurde mit einer echten Platine benutzt.

### Wie es funktioniert

Das Fenster ist in drei Spalten angeordnet: Links und in der Mitte stehen die immer sichtbaren Abschnitte (1-4, dann 6), rechts steht das Panel pro Werkzeug aus Abschnitt 5, der einzige Teil des Fensters, der sich je nach erkanntem Werkzeug ändert. Die immer sichtbaren Abschnitte auf zwei Spalten zu verteilen, statt sie alle in einer zu stapeln, verhindert, dass das Fenster so hoch wird, dass es nicht mehr auf einen normalen Bildschirm passt, obwohl mit der Zeit weitere Abschnitte hinzugekommen sind. Das eigene Panel des 3D-Druckers (das höchste der 25) geht aus demselben Grund noch einen Schritt weiter und teilt seine Steuerelemente intern in zwei Unterspalten. Siehe [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) für den Architekturleitfaden auf Modulebene, den dieser Abschnitt zusammenfasst.

**Verbinden** (Abschnitt 1, identisch mit dem Flasher): Wählen Sie Seriell/SLCAN oder SocketCAN und den Port bzw. die Schnittstelle, lassen Sie optional die Busgeschwindigkeit automatisch erkennen und klicken Sie dann auf Verbinden.

**Die Erkennung erfolgt automatisch beim Verbinden** (oder klicken Sie auf **Erkennen**, um sie zu wiederholen): Der Tester sendet `0x110` (aktives Werkzeug abfragen) und `0x7F8` (Version abfragen) und verwendet die Antwort, um
- zu zeigen, welches der 25 Werkzeugprofile aktiv ist, und den Gesamtstatus der Platine (jeder gemeldete Fehler, CAN-Busfehler, noch im Startbildschirm);
- die gemeldete HardwareID und Firmware-Version anzuzeigen und eine Abweichung zu kennzeichnen, falls sie nicht mit der eigenen `THIS_HARDWARE_ID` dieses Projekts übereinstimmt;
- das Panel **Werkzeugsteuerung** rechts für genau dieses Werkzeug zu erstellen - und nur für dieses. Wenn Sie per Jumper ein anderes Werkzeug wählen und erneut erkennen, wird das alte Panel abgebaut und das neue von Grund auf neu erstellt.

**Globale Steuerung** (Abschnitt 2, immer sichtbar, unabhängig vom aktiven Werkzeug): die Übersteuerung der Farbe der Status-LED, die Farbe des LED-Rings samt Ein/Aus und der OLED-Anzeigemodus (`0x100`) - sie gelten für jedes Werkzeug und wandern deshalb nicht in das dynamische Panel. Speziell im AOI-Inspektionsmodus wird das Ein/Aus des Rings hier zugunsten der eigenen Stroboskopsteuerung dieses Werkzeugs ignoriert (gemäß [docs/CANBUS.md](docs/CANBUS.md)); die Farbe gilt trotzdem.

**Erweiterungsplatine** (Abschnitt 3, immer sichtbar): der eigene generische SPI-Bus und die DIAG0-Leitung von `CONN_EXPANSION` - der rohe Durchgang, den sich alle Erweiterungsplatinen-Varianten mit Treiber teilen. Der ADS1115, die MLX9064x-Sensoren und der eigene Treiber des Crimp-Aktuators werden nicht von hier aus gesteuert, sondern im Panel des jeweiligen Werkzeugs (Flying Probe, Thermische Inspektion, Crimp-Aktuator - siehe Abschnitt 4 unten), denn welcher davon zutrifft, hängt vom per Jumper eingestellten Werkzeugprofil ab.

**Persistenz-F-RAM** (Abschnitt 4, ebenfalls immer sichtbar, aber absichtlich getrennt von der Erweiterungsplatine oben): Der FM24CL64B teilt sich den hardwareseitigen I2C2-Bus mit dem OLED - er ist eine Kernkomponente der Platine und nicht an `CONN_EXPANSION` angeschlossen. Beide zusammenzufassen würde eine Verbindung zwischen ihnen suggerieren, die es nicht gibt - der Erweiterungssteckverbinder selbst hat kein F-RAM, kein EEPROM, nichts Nichtflüchtiges.
- **SPI-Durchleitung**: Geben Sie durch Leerzeichen getrennte Hex-Bytes ein (1-7 davon, z. B. `01 02 03`), drücken Sie auf Senden und sehen Sie genau, was während derselben Übertragung auf MISO zurückkam (`0x180`/`0x181`) - ein reiner Byte-Transport, der die TMC5160-Register nicht kennt, ganz im Sinne der Firmware. Nützlich, um den Bus selbst zu testen, bevor sich der Bau eines eigenen Panels für das Registerprotokoll einer bestimmten Erweiterungsplatine lohnt.
- **DIAG0-Pegel**: **DIAG0 abfragen** liest den aktuellen Zustand der Stall-/Fehler-Diagnoseleitung eines TMC5160 (`0x182`/`0x183`) - HIGH (inaktiv) oder LOW (ausgelöst). Eine einfache Abfrage, kein laufend gesendeter Wert - drücken Sie die Schaltfläche erneut, um ihn zu aktualisieren.
- **Persistenz-F-RAM**: **Zustand abfragen** liest zurück, was die Platine zuletzt vor einem Stromausfall gespeichert hat (`0x190`/`0x191`) - welches Werkzeug es war, welcher Sollwert galt und ob zu diesem Zeitpunkt ein kritischer Fehler aktiv war. **F-RAM löschen...** löscht es (`0x192`, zuerst mit einem Bestätigungsdialog - das lässt sich nicht rückgängig machen).
- **Erweiterungsplatinentyp**: **Abfragen** zeigt, welche der 7 möglichen `CONN_EXPANSION`-Konfigurationen aktuell eingestellt ist (`0x1A1` - siehe `EXPANSION.TXT`). Hier schreibgeschützt - stellen Sie sie stattdessen im CAN-OTA-Abschnitt von `URTC Flasher` ein, denn das ist ein einmaliger Konfigurationsschritt der Hardware und nichts, was ein Live-Diagnosewerkzeug nebenbei ändern sollte.
- **MLX9064x-Sensorvariante**: **Abfragen** zeigt, welcher der 3
  Wärmesensoren der MLX9064x-Familie (oder keiner) aktuell konfiguriert
  ist (`0x1A7` - siehe `CANBUS.md`) - nur relevant, wenn der obige
  Erweiterungsplatinentyp eine Advanced-Variante oder Basic+MLX9064x
  ist. Hier schreibgeschützt, gleiche Begründung wie beim
  Erweiterungsplatinentyp oben.
- **Freie Werkzeugkonfiguration**: **Abfragen** zeigt die rohe Ablesung der ID-Jumper (0-31) neben dem, was das `free_tool_selection`-Register des F-RAM aktuell enthält (`0x1A3` - siehe `EEPROM.TXT` Abschnitt 5); es wird tatsächlich nur von einer Platine ausgewertet, deren Jumper 0x1F/11111b lesen. Hier ebenfalls schreibgeschützt, mit derselben Begründung wie beim Erweiterungsplatinentyp oben - `URTC Flasher` ist das einzige Programm, das es schreibt.
- **Peripherietyp und Seriennummer**: **Abfragen** zeigt den festen Peripherietyp (immer URTC/0x03) neben der aktuell eingestellten Geräteseriennummer (`0x1A5` - siehe `EEPROM.TXT` Abschnitt 6), eine vom Host vergebene Kennung, um mehrere sonst identische Platinen am selben CAN-Bus zu unterscheiden. Hier ebenfalls schreibgeschützt - `URTC Flasher` schreibt die Seriennummer, der Tester liest sie nur zurück.

**Benutzerdefinierter CAN-Frame** (Abschnitt 6, ebenfalls immer sichtbar): eine rohe ID-Eingabe + Hex-Bytes mit einmaligem und periodischem Senden - für einen Befehl, der hier noch keine eigene Steuerung hat, oder um etwas zu testen, das nicht (oder noch nicht) in `docs/CANBUS.md` dokumentiert ist. Es gibt keine Validierung über den ID-Bereich und DLC≤8 hinaus; was hier gesendet wird, geht genau so auf den Bus. Derselbe Abschnitt öffnet auch den **Rohen Bus-Monitor** (siehe unten).

**Selbsttest ausführen** (neben Erkennen): führt einen kleinen Satz sicherer, ruhender Kommunikationsprüfungen für das aktuell erkannte Werkzeug aus - er bestätigt, dass sowohl die Abfrage des aktiven Werkzeugs als auch die Versionsabfrage antworten, und sendet dann (bei Werkzeugen mit Telemetrie) einen sicheren Sollwert, eine sichere Geschwindigkeit oder Leistung von 0 und prüft, ob die erwartete Telemetrie ankommt. Er sendet absichtlich nie etwas, das tatsächlich mit nennenswerter Leistung heizen, feuern oder drehen würde - er prüft, dass die Kommunikation in beide Richtungen funktioniert, nicht, dass ein Aktuator körperlich reagiert, denn das kann ohnehin nur ein Mensch vor Ort beurteilen.
Vor dem Senden fragt er nach einer Bestätigung. Jede Prüfung endet mit bestanden, fehlgeschlagen oder unbestimmt: Bestanden gibt es nur für eine lesbare Antwort, die sagt, was ein gesundes Werkzeug im Ruhezustand sagt (richtiges Werkzeug, Anwendung läuft, kein Fehlerflag, jedes Feld im zulässigen Bereich, eine Temperatur unter ihrem Grenzwert und kalt, wenn die Heizung abgeschaltet wurde, ein stehender Bohrer); keine oder eine falsche Antwort ist fehlgeschlagen; eine nicht lesbare Antwort, eine noch warme Heizung, ein noch drehender Bohrer sowie Werkzeuge ohne Telemetrie (einfache Bewegung) oder rein ereignisgesteuerte (Scan-Sonde) sind unbestimmt, nie bestanden. Der ganze Lauf nimmt das schlechteste Ergebnis (fehlgeschlagen, dann unbestimmt, dann bestanden); die Grenzwerte stehen in config.json unter selftest_limits. **Die Abdeckung ist
unvollständig**: nur 7 der 25 Werkzeuge haben einen definierten
Selbsttest-Schritt (Lötkolben, Bohrer, Laser, 3D-Drucker, AOI, Vakuum,
Scan-Sonde) - die anderen 18 Werkzeuge führen bei Betätigung dieser
Schaltfläche keine Prüfung aus.

**Temperaturverläufe in Echtzeit**: Die Panels des Lötkolbens und der 3D-Drucker-Düse zeigen jeweils ein kleines mitlaufendes Liniendiagramm neben ihrer Temperaturmessung - eine einfache Qt-Quick-Canvas-Fläche ohne neue Abhängigkeit (matplotlib/pyqtgraph würden die Richtlinie des Testers brechen, außer pyserial keine Abhängigkeiten zu haben). Die Y-Achse hat eine feste Skala (0 bis zur eigenen Sollwertobergrenze des Werkzeugs) statt automatischer Skalierung, sodass sich der Trend auf einen Blick lesen lässt, ohne dass sich die Skala darunter ständig verschiebt.

**Roher Bus-Monitor** (geöffnet aus dem Abschnitt Benutzerdefinierter CAN-Frame): ein separates Fenster, das jeden gesehenen Frame mit seiner ID zeigt, unabhängig vom aktiven Werkzeugpanel - eine mitlaufende Tabelle (Zeit/ID/DLC/Daten/Δt), Pause/Löschen und eine Anzeige der ungefähren Busauslastung und Framerate (einmal pro Sekunde aktualisiert; die Auslastung berücksichtigt das Bit-Stuffing nicht, betrachten Sie sie also als groben Richtwert, nicht als zertifizierte Messung). **Exportieren .trc...**/**Exportieren .asc...** speichern die aktuell angezeigte Tabelle als vereinfachte Trace-Datei im Stil von PEAK PCAN-View bzw. Vector CANalyzer - nah genug, dass die meisten Programme, die diese Formate erwarten, sie lesen können, aber nicht garantiert byte-identisch mit dem, was die echten Anwendungen erzeugen. Wenn `urtc_custom_ids.json` neben diesem Skript existiert (optional, standardmäßig nicht enthalten - `{"0x199": "My Sensor"}`), zeigt die ID-Spalte diesen lesbaren Namen neben der rohen Hex-ID - nützlich für alle, die den eigenen Verkehr einer benutzerdefinierten Erweiterungsplatine testen, ohne den Quellcode des Testers ändern zu müssen.

### Werkzeugabdeckung

Jedes der 25 Profile hat sein eigenes Panel, direkt aus
`docs/CANBUS.md` aufgebaut:

| Werkzeug | Steuerelemente | Live-Telemetrie |
|---|---|---|
| Lötkolben | Solltemperatur, Ein/Aus; Lötzinnvorschub Richtung + Schrittzahl (Einmalbewegung); Abfrage und Zurücksetzen der Vorschubposition auf 0 | Ist-Temperatur; Vorschubposition (Schätzung im offenen Regelkreis) |
| Pasten-/Flüssigkeitsspender, Schraubendreher, beide Greifer, SMT Pick & Place, Vakuumgreifer (LG) | Richtung + Schrittzahl (Einmalbewegung) | keine (gemeinsames 0x120, keine Telemetrie für keines dieser 7 Werkzeuge) |
| Vakuum-Aufnahme | keine | Analogmessung, Teil erkannt |
| Bohrer | Geschwindigkeit + Richtung | Ist-Drehzahl, Endanschlag |
| AOI-Inspektion | Ringmodus (aus/Stroboskop/kontinuierlich) + Stroboskopperiode | Endanschlag |
| Lasergravierer | Leistung + Laser-Sperre scharf/sicher (ein Firmware-Ausgang, keine Hardware-Verriegelung) | Endanschlag |
| 3D-Drucker | Düsensollwert, Extruderrichtung/-schritte, Schichtlüfterleistung, Hotend-Lüfterleistung | Hotend-Temperatur, Schichtlüfter-Drehzahl, Hotend-Lüfter-Drehzahl |
| Scan-Sonde | keine | Anzahl Aufprallereignisse + Zeitstempel (`0x095` mit höchster Priorität) |
| Elektromagnet | Kontrollkästchen Spule erregen/lösen | keine |
| Punktschweißgerät | Impulsdauer + Auslösen | keine (löst nur aus, wenn der Kontaktsensor zuvor HIGH liest - siehe das eigene `0x1C0` in `docs/CANBUS.md`) |
| Konforme Beschichtung, Einpresswerkzeug | keine - rein informatives Panel | keine - beide Werkzeug-IDs haben keinen eigenen CAN-Handler, ihr eigener Aktuator und Sensor befinden sich auf der Hauptplatine des Roboters selbst, siehe `docs/TOOLS.TXT` |
| Flying Probe | Die Basismessung erfolgt automatisch; die erweiterte Messung benötigt ein rohes ADS1115-Konfigurationswort (hex) + Konvertierung Auslösen + Ergebnis Lesen | Basismessung integrierter ADC (automatisch, `0x243`) |
| UV-Härtung | Leistungsregler (0-255) + Senden/Aus | keine |
| Heißluft für Nacharbeit | Solltemperatur, Gebläseleistung, Ein/Aus | Live-Temperatur (teilt sich die eigene `0x135`-Telemetrie und das Live-Diagramm des Lötkolbens - derselbe physische Thermoregelkreis) |
| Crimp-Aktuator | Richtung + Schrittzahl (Einmalbewegung, gleiche Form wie die oben gemeinsam genutzten Bewegungswerkzeuge, erreicht aber den Treiber einer Erweiterungsplatine über `0x1F0` statt des integrierten `0x120`) | keine |
| Thermische Inspektion | Erfassung Auslösen, Status Prüfen, Wärmebild Lesen | 32x24-Pixel-Wärmebild-Leinwand (Blau-Rot-Verlauf), Block für Block über CAN auf Anfrage abgerufen - kein Live-Videofeed, siehe Abschnitt 6 unten |
| Lötpasten-Jetting | PWM-Kanal + Frequenz (Konfigurieren), dann Tastverhältnis + Dauer (Impuls Auslösen) | keine |
| Ultraschallschweißgerät | Impulsdauer + Auslösen | keine (gleiche Form wie Punktschweißgerät, aber ohne Kontaktsensor-Sperre) |

**Die Kommunikations-Watchdogs übernimmt das Programm für Sie.** Der Lötkolben, die Heißluft für Nacharbeit (teilt sich denselben Thermoregelkreis und Watchdog wie der Lötkolben), der Laser und die 3D-Drucker-Düse haben jeweils einen 250-ms-Watchdog in der Firmware; der Schichtlüfter hat einen 1000-ms-Watchdog. Das Markieren des entsprechenden „Aktiv“-Kästchens sendet den Befehl nicht nur einmal - es sendet ihn automatisch erneut (150 ms für die Werkzeuge mit 250-ms-Watchdog, 400 ms für den Schichtlüfter), solange das Kästchen markiert bleibt, genau wie es ein echter Master tun muss. Das Deaktivieren sendet einen einzelnen Null-/Aus-Frame und hört auf. Der Hotend-Lüfter hat keinen Watchdog (stattdessen einen Stillstandsdetektor - siehe `docs/CANBUS.md`) und wird deshalb nur einmal gesendet.

**Hinweise zur Bedienung (Software-Komfort, keine Sicherheitsfunktionen).**

- **ALLE AUSGÄNGE STOPPEN** (in beiden Fenstern, verfügbar bei bestehender Verbindung und scharfgeschalteten aktiven Prüfungen) sendet jeden bekannten Aus-Befehl - Heizungen, Laser, Bohrmaschine, UV-Lampe, Schichtlüfter, Freigabe des Elektromagneten, einfache Schrittmotoren und Crimper - egal welches Werkzeug eingebaut ist, und stoppt jede Auffrischung. Der Hotend-Lüfter bleibt absichtlich an, weil die Düse noch heiß sein kann. Das ist ein Software-Befehl über den CAN-Bus, kein Notaus: Er wirkt nicht, wenn Bus, Adapter, PC oder Platine ausfallen.
- Die einmaligen Schweißimpulse, der Pasteimpuls und das Crimpen verlangen auch im klassischen Fenster eine Bestätigung, wie es das Qt-Quick-Steuerpult immer tut.
- Die Bohrmaschine und die UV-Lampe werden wie der Laser und die Heizungen aufgefrischt. Solange die Heizung des 3D-Druckers gehalten wird, enthält ihre 150-ms-Auffrischung 0 Extruderschritte, die die Firmware als Stoppbefehl liest: Eine in diesem Zustand gestartete Extruderbewegung wird innerhalb von 150 ms abgebrochen. Den Extruder daher bei ausgeschalteter Heizung bewegen, bis die Firmware einen Modus bietet, der den Extruder in Ruhe lässt.
- Port und Busgeschwindigkeit werden für die nächste Sitzung gemerkt (`config.json`), und das Qt-Quick-Steuerpult hat eine eigene Auswahl der Busgeschwindigkeit. Die **automatische Erkennung** hört zuerst nur bei jeder Busgeschwindigkeit zu (auf einem aktiven Bus wird nichts gesendet) und fragt nur dann bei jeder Busgeschwindigkeit nach, wenn der Bus völlig still ist.
- Der Rohe Bus-Monitor lässt sich auf einige CAN-IDs (**ID-Filter**) und auf Frames mit geänderten Daten (**Nur Änderungen**) beschränken. An einem Bus mit mehreren Werkzeugköpfen (der Multinode-Erweiterung) trägt jede Zeile ihren Knoten (`N03`), `n3 n12` im Filter behält nur die Frames dieser Knoten, und eine Zusammenfassung unter der Tabelle nennt die Frames pro Sekunde und den Busanteil jedes Knotens.

#### 🔥 Prüfstandstest für thermisches Durchgehen (URTC-Firmware 0.3.2+ / 0.3.3+)

**Erkennen** zeigt jetzt, *warum* eine Platine einen Fehler verriegelt hat: Byte 4
von `0x111` (Schutz vor thermischem Durchgehen: MAXTEMP, HEATING_NO_RISE oder
DROPPED_AT_TARGET) erscheint im Platinenstatus, und ein vom
Hardware-Watchdog ausgelöster Reset (Byte 5 von `0x111`) wird protokolliert.
**Thermik-Zähler** (F-RAM-Bereich in beiden Oberflächen) liest
`0x1AA`/`0x1AB`: thermische Fehler insgesamt, gesamte Heizstunden und den
letzten Fehler. Antworten älterer Firmware (`0x111` mit 4 Bytes, kein
`0x1AB`) werden als „nicht gemeldet“ angezeigt, nie als null. Die
Schritt-für-Schritt-Anleitung zur Prüfung an einer echten Platine steht in
[`docs/THERMAL_RUNAWAY_BENCH_TEST.md`](docs/THERMAL_RUNAWAY_BENCH_TEST.md).

<!-- urtc-section:heads -->
### Mehrere Werkzeugköpfe an einem Bus

Die Firmware kann mehrere Werkzeugköpfe an einem CAN-Bus betreiben (die Multinode-Erweiterung). Sie ist **standardmäßig aus**, und ein Bus mit einem Kopf arbeitet genau wie bisher. Das Fenster **Köpfe** findet die Köpfe, listet jeden mit Adresse, Werkzeug und Seriennummer und zeigt seinen Zustand: bereit, ausgewählt, Adresskonflikt, Fehler gespeichert, im Bootloader oder verloren. Sie wählen einen aus, das Programm fragt nach einer Bestätigung und sendet erst danach etwas an diesen Kopf; solange mehrere Köpfe am Bus hängen, wird ein Befehl abgelehnt, bis einer ausgewählt ist und es bestätigt hat. Geht der ausgewählte Kopf verloren, wechseln alle Köpfe in ihren sicheren Zustand (ein Kontrollkästchen des Fensters schaltet das ab). Getestet wurde nur gegen ein Modell des Busses, nicht mit Platinen. Siehe `docs/MULTINODE.md` in URTC-COMMON.
<!-- /urtc-section:heads -->

<!-- urtc-section:bus_scenarios -->
### Fehler des simulierten Busses

Ein Plan oder eine Aktualisierung kann ohne Hardware gegen einen simulierten Bus laufen, der sich so schlecht benimmt wie ein echter. Ein Szenario ist eine JSON-Datei (`urtc-scenario/1`), die die Fehler aufzählt: Frames gehen verloren, werden wiederholt, vertauscht, verzögert, in Bursts verloren oder verkürzt, ein Knoten schweigt oder lehnt einen Befehl ab und nennt den Grund, und ein Kopf in freier Konfiguration (`0x1F`) antwortet auf `0x1A3` und `0x1A2` auf unterschiedliche Weise. Nichts ändert sich, wenn Sie es nicht verlangen: Die Option ist `--scenario DATEI` (mit dem simulierten Kopf des Testers oder dem Mock-Transport des Flashers); die Datei wird streng geprüft und abgelehnt, wenn etwas darin nicht verstanden wird, und ein echter Adapter nimmt nie eines an. Dasselbe Szenario mit demselben Seed ergibt dieselben Frames in derselben Reihenfolge, und `bus_scenario.py generate --seed N` schreibt Testszenarien, die die Fehler kombinieren. Der Lauf hinterlässt den üblichen Nachweis (`urtc-evidence/1`), der festhält, dass der Bus eine Simulation war und mit welchem Szenario und Seed. Ein Szenario kann Frames wegnehmen, wiederholen oder verschieben, aber es kann einen Knoten nicht sagen lassen, dass etwas funktioniert hat. Format und Regeln: [Bus-Szenarien](https://github.com/JuanenRac/URTC-COMMON/blob/main/docs/BUS_SCENARIOS.md).
<!-- /urtc-section:bus_scenarios -->

<!-- urtc-section:evidence_report -->
### Nachweisbericht

Die Nachweisdatensätze eines Ordners (`urtc-evidence/1`) lassen sich in einen Bericht verwandeln, den man einem Build oder einer Validierungsakte beilegen kann: `python urtc_tester.py --headless report --evidence-dir ORDNER --out DATEI [--format html|pdf] [--language NAME]` (ohne Angabe richtet sich das Format nach der Dateiendung) oder die Schaltfläche **Bericht** im Verlaufsfenster, die `evidence_report.html` und `evidence_report.pdf` in den Ordner schreibt. Der Bericht hat eine Zusammenfassung, eine Zeile und einen Abschnitt je Datensatz, das Prüfergebnis jedes Datensatzes und eine klare Markierung, ob er SIMULIERT ist, eine Wiedergabe eines Mitschnitts, von einem echten Adapter stammt oder dazu nichts sagt. Ein Datensatz, der seine Prüfung nicht besteht, erscheint als UNGÜLTIG mit dem Grund und wird nie weggelassen; der Exit-Status ist 1, wenn einer ungültig ist, der Bericht wird trotzdem geschrieben. Das HTML ist eine einzige Datei ohne Skript und ohne externe Ressource, jeder Text eines Datensatzes wird maskiert, und das PDF schreibt das Programm selbst (westlicher Text mit einer Standardschrift, Chinesisch und Japanisch mit einer eingebetteten Teilmenge von Noto Sans CJK unter der SIL Open Font License 1.1; das HTML behält alle Zeichen). Dieselben Datensätze ergeben dieselben Bytes. Eine passende Prüfsumme zeigt, dass ein Datensatz nach dem Schreiben nicht verändert wurde, nicht wer ihn geschrieben hat, und die Markierung echter Adapter heißt nur, dass keine Simulation angegeben ist: nichts davon lief auf einer echten Platine. Der Tester kann den Nachweisdatensatz, den er schreibt, außerdem mit einem Ed25519-Schlüssel des Benutzers signieren (standardmäßig aus: `"sign_evidence": true` in `config.json` oder `--sign-evidence` für einen Lauf); der Bericht zeigt dann für jeden Datensatz, ob die Signatur passt und, mit `--public-key`, ob sie vom Schlüssel stammt, dem Sie vertrauen. Eine Signatur zeigt, dass der Besitzer des Schlüssels den Datensatz geschrieben hat und dass er danach nicht verändert wurde; wer diese Person ist, sagt sie nicht. Der Schalter lässt sich auch im Steuerpult einschalten (ein Kontrollkästchen in dessen Menü), und die Schlüssel, denen Sie vertrauen, können in `trusted_keys` von `config.json` unter einem Alias aufgelistet werden (nur öffentliche Schlüssel): Verlauf, sein Fenster und Bericht sagen dann "Signiert von <alias>" oder "Gültige Signatur, unbekannter Schlüssel". Einzelheiten: [Nachweisdatensätze](https://github.com/JuanenRac/URTC-COMMON/blob/main/docs/EVIDENCE.md).
<!-- /urtc-section:evidence_report -->

## 🔒 Sicherheit und Schutz

| Risiko | Abwehr |
|---|---|
| Ein Befehl an eine Platine, die nicht das Werkzeug ist, das das Fenster zeigt | Das Panel eines Werkzeugs wird nur für das Werkzeug gezeigt, das die Platine selbst gemeldet hat, und jeder Befehl ist an eine Identitätsübereinstimmung gebunden |
| Unbeabsichtigtes Senden | Das Fenster startet im reinen Hörmodus: Es kann nicht senden, bis aktive Prüfungen bewusst scharf geschaltet werden, und jede Aktion, die auf die Platine wirkt, verlangt vorher eine Bestätigung im Fenster |
| Die Platine beschädigen | Der Tester berührt nie den Flash: Alles, was er tut, ist ein Befehl zur Laufzeit oder ein Telemetrie-Lesezugriff auf die laufende Anwendung |
| Ein Protokoll, das jemand verändern könnte | Der Sitzungsexport ist ein Zip mit dem Protokoll, einem Manifest, das es über seinen SHA-256 benennt, und den Diagnosedaten des Systems |

Nichts davon wurde an einer echten Platine erprobt, und nichts davon ist eine zertifizierte Sicherheitsfunktion; siehe die Einschränkungen unten.

## 🔌 Schnittstellen

Wie beim Flasher: Ein zeitgestempeltes Sitzungsprotokoll wird automatisch nach `logs/` geschrieben (kann gefahrlos gelöscht werden), und **Debug-Paket exportieren** speichert eine `.zip`-Datei mit dem aktuellen Bildschirmprotokoll plus grundlegender Systemdiagnose (Betriebssystem, Python-Version, aktueller Transport/Port/Busgeschwindigkeit, erkanntes Werkzeug) zur Weitergabe an die Person, die ein Problem am Werkzeugkopf untersucht.

### 🤖 Ohne Fenster: Prüfpläne

`python urtc_tester.py --headless BEFEHL` führt den Tester ohne Fenster aus, für eine Fertigungslinie, ein Prüfstandsskript oder einen CI-Job: `info` (wer antwortet: Werkzeug, Firmware, Schnellstatus), `selftest`, `run-plan DATEI` und `validate-plan DATEI`. Ein Plan ist eine kurze JSON-Datei mit Schritten in `plans/` (ein Werkzeug erwarten, keine Fehler, eine Mindest-Firmwareversion, der Selbsttest, ein Frame, dessen Wert in einem Bereich liegt, eine Wartezeit, eine Frage an die Person am Prüfplatz). Der Befehl schreibt ein Protokoll jedes Frames und einen Ergebnisdatensatz, der das Protokoll über seinen SHA-256 benennt, derselbe Datensatz wie im Steuerpult. Ein Plan sendet nur Abfragen, es sei denn, er sagt `"actuation": true` und die Bedienperson fügt `--allow-actuation` hinzu; die Frames für Update, Löschen und gespeicherte Einstellungen (`0x7F0`-`0x7FF`, die Slave-Verbindung, die `SET_`-Kennungen) werden nie gesendet (was die Platine sonst ändert, wird vorher erfragt, siehe unten), ein Befehl, den die Firmware ohne Auffrischung wieder fallen lässt (Heizer, Bohrer, Laser), kann während des Wartens des Plans wiederholt werden (`keepalive_ms`), und nach einem Plan, der etwas angesteuert hat, werden alle Ausgänge wieder abgeschaltet. `--transport simulate` spielt einen simulierten Werkzeugkopf ab und `--transport replay --port DATEI` einen aufgezeichneten `.trc`- oder `.asc`-Mitschnitt, sodass ein Plan ohne Platine erprobt werden kann. Exit-Status: 0 bestanden, 1 eine Prüfung ist fehlgeschlagen, 2 Plan oder Argumente sind falsch, 3 die Prüfung konnte nicht durchgeführt werden, 4 nichts ist fehlgeschlagen, aber die Belege reichen nicht für eine Entscheidung (unbestimmt). Die Ausgabe ist englisch, wie die Kommandozeile des Flashers. Einzelheiten in [`docs/HEADLESS.md`](docs/HEADLESS.md). Nichts davon ist gegen eine echte Platine gelaufen.

`image-info DATEI` (ebenfalls ohne Fenster) liest den Header, den ein Firmware-Image in sich trägt: die Hardware, für die es gebaut ist, seine Version, seine Länge und seine CRC-32. Es sagt, ob die Datei akzeptiert, mit Warnung akzeptiert (ein älteres Image ohne Header) oder abgelehnt wird (ein Header, der nicht stimmt, eine gestempelte `.urimg`-Datei, eine andere Platine mit `--hardware main|slave`); `--policy accept|warn|require` ist der Kompatibilitätsschalter für ein Image ohne Header. Es öffnet keinen Bus.

**Pläne im Fenster (neu, nur mit Tests und dem simulierten Kopf geprüft):** der Abschnitt TESTPLÄNE am Ende der rechten Spalte des Steuerpults listet die Pläne aus `plans/`, führt den gewählten mit demselben Motor gegen die verbundene Platine aus (nicht im Nur-Hören-Modus und nur, solange nichts anderes den Bus liest), zeigt jeden Schritt, sobald er endet, stellt die Fragen eines Bestätigungsschritts in einem Dialog und speichert das Protokoll und den Ergebnisdatensatz. Ein Plan, der Ausgänge ansteuert, fragt zuerst nach einer Bestätigung und am Ende werden alle Ausgänge abgeschaltet; Abbrechen stoppt ihn nach dem laufenden Schritt.

**Nach Updates suchen.** Die Schaltfläche „Nach Updates suchen“ fragt GitHub einmal nach dem neuesten Release und bietet den Download nur an, wenn es ein Paket für dieses System enthält, das neuer als die installierte Version ist. Das Paket wird nur akzeptiert, wenn SHA-256 und Ed25519-Signatur (der im Programm angeheftete Schlüssel der Releases) gültig sind; es wird erst nach Ihrer Bestätigung installiert, nie, solange ein Ausgang eingeschaltet ist, und die vorherige Version bleibt zum Zurückgehen erhalten (und wird von selbst wiederhergestellt, wenn die neue nicht startet). Nichts wird von selbst geprüft oder installiert: die Prüfung beim Start ist eine Option, standardmäßig aus, und die Bestätigung lässt sich nur im selben Fenster nach einer Warnung abschalten.

**Aufgezeichneten Trace abspielen.** „Trace öffnen“ lädt einen `.trc`- oder `.asc`-Trace (die des Bus-Monitors oder von PCAN-View und CANalyzer) und spielt seine empfangenen Frames in eine eigene Liste ein, markiert als REPLAY, mit 0,25x bis 10x, Pause, Stopp und Wiederholen; eine Stille von mehr als zwei Sekunden wird verkürzt. Eine Wiedergabe sendet nie, beantwortet nie eine Anfrage, vermischt sich nie mit dem Bus-Monitor oder dessen Export und läuft nicht, solange eine Platine verbunden ist (sie pausiert von selbst, wenn eine verbunden wird). Eine Datei über 50 MB oder ohne empfangenen Frame wird abgelehnt und das wird gesagt.

**Blackbox-Betrachter.** Der von der Platine gelesene Datensatz und jeder früher gespeicherte (`.json` oder `.csv`, von diesem Programm geschrieben, geöffnet mit „Gespeicherten Datensatz öffnen“, ohne Platine) wird als gemessene Temperatur und Sollwert über der Zeit gezeichnet, mit einer Marke, wo das Fehlerflag zuerst gesetzt wurde, und Messwert für Messwert mit den Flags in Worten aufgelistet. Jedes Feld muss eine ganze Zahl im Bereich sein, und ein Datensatz hat höchstens 67 Messwerte; eine Datei, die kein Datensatz ist, wird mit Grund abgelehnt, und die vorherige Zeichnung bleibt.

**Ohne Hardware:** Eine virtuelle Platine ersetzt Adapter und Platine. Starten Sie `python -m urtc_can.virtual_board` und geben Sie ihre serielle URL als Port an (`--transport serial --port socket://127.0.0.1:7777`); die Platine beantwortet die Versionsabfrage und den Schnellstatus wie eine Anwendung, sodass `info` und Pläne aus Abfragen ohne angeschlossene Geräte vollständig durchlaufen. Sie ist ein Modell nach der Protokollbeschreibung, kein Werkzeugkopf: Der Selbsttest eines Werkzeugs meldet, was er nicht lesen kann.

- **Verlauf der Vorgänge.** Die Schaltfläche **Verlauf** neben Hilfe öffnet die Nachweisdatensätze (`urtc-evidence/1`), die URTC-TESTER in seinem Protokollordner geschrieben hat. Jede Zeile zeigt die Art, das Ergebnis, das Werkzeug, die Platine und die Versionen, die neuesten zuerst; ein nach dem Schreiben bearbeiteter Eintrag, eine Datei, die kein JSON ist, oder ein Eintrag eines anderen Formats wird als ungültig angezeigt, mit dem, was nicht stimmt. Die Liste lässt sich nach Ergebnis und Text filtern oder auf die fehlgeschlagenen Einträge beschränken; sie liest den Ordner bei jedem Öffnen neu, zeigt höchstens 500 Zeilen (und nennt die Gesamtzahl) und ändert nichts auf dem Datenträger. Es ist dasselbe Fenster in URTC-FLASHER, URTC-TESTER und URTC-UPDATER, aus URTC-COMMON geteilt, in den acht Sprachen. Auf der Kommandozeile listet `python urtc_tester.py --headless history [FOLDER] [--json]` die Einträge eines Ordners auf, prüft jeden und endet mit Status 1, wenn einer ungültig ist; es öffnet keinen Bus.

- **Datei mit eigenen Kennungen.** `urtc_custom_ids.json` muss ein JSON-Objekt enthalten (`{"0x199": "Mein Sensor"}`); eine Datei mit einer Liste oder einem anderen ungültigen Inhalt wird mit einer Warnung ignoriert, und das Programm startet mit den eingebauten Namen.

- **Zeilen des Testplans und die Rack-Werkbank.** Jede Meldung, die ein Schritt eines Testplans liefert (keine Antwort, falsches Werkzeug, Firmware zu alt, Wert außerhalb des Bereichs, Bestätigung durch den Bediener ...), erscheint in der Sprache des Fensters; das Protokoll, der Ergebnisdatensatz und die Kommandozeile behalten den englischen Text. Die simulierte Rack-Werkbank beantwortet jeden Befehl mit seinem Antwortframe (eine Quittung oder eine Ablehnung mit Grund: falsche Länge, kein Werkzeug im Steckplatz, Temperatur über dem Grenzwert, ungültiges Werkzeug, keine Heizung, zu früh zurückgehalten, unbekannter Befehl), liest ihn zurück und nennt den Grund in der Sprache des Fensters; ein zweiter Befehl für ein Werkzeug vor dem Mindestabstand wird wie in der Firmware zurückgehalten.

**Ihre Daten über Updates hinweg:** eine durch das eigene Update des Programms installierte Kopie hält Einstellungen, Ihre Kennungen, Protokolle und Prüfpläne in einem Ordner `data` neben ihren Versionen, sodass ein Update sie nie zurücklässt. Eine aus einem entpackten Ordner gestartete Kopie legt sie neben das Programm.

**Der Elektromagnet:** Solange er etwas hält, wird vor dem Trennen, dem Wechsel des Werkzeugprofils oder dem Schließen des Fensters nachgefragt, bevor er loslässt.

## 🚀 Schnellstart

Dasselbe Schema wie der Flasher:

```
pip install -r requirements.txt
python urtc_tester.py          # Windows
python3 urtc_tester.py         # Linux
```

### Visuelles Steuerpult

Das **Qt-Quick**-Kommandopult ist jetzt der echte Standard:
~~~
python urtc_tester.py
~~~
Es nutzt die Transporte SLCAN/SocketCAN und startet im
Nur-Lese-Modus, kann also erst senden, wenn aktive Prüfungen bewusst aktiviert
werden. Jeder der Befehle der 25 Werkzeugprofile ist hier real und bestätigt
abgedeckt (Bewegung, Bohrer, AOI, Elektromagnet, Punkt-/Ultraschall-
Schweißpuls, Pastendosierung, Flying Probe, thermische Inspektion, die 5 Aktoren
mit Watchdog-Keepalive, Vakuum-/Scan-Probe-Telemetrie), jeweils gleich
abgesichert: eine Identitätsübereinstimmung, ein ausdrücklich aktivierter
aktiver Modus und eine Benutzerbestätigung in QML, bevor etwas gesendet wird.
Bisher wurde nichts davon an einer echten Platine geprüft - siehe die „Bekannten Grenzen“ unten.

Das Pult zeigt außerdem die **Live-Werte** des erkannten Werkzeugs (Temperatur mit rollendem Diagramm und CSV-Export, Drehzahl, Endschalter; sie hören nur zu und funktionieren daher im Nur-Hören-Modus und neben einem laufenden Ausgang), führt den **Selbsttest** aus, warnt in der Kopfzeile, wenn die **Busgesundheitsprüfung** (alle 3 Sekunden eine Abfrage des aktiven Werkzeugs, solange nichts anderes den Bus nutzt) ein Problem sieht, und hat einen **Über URTC Tester**-Dialog mit Readme, Lizenz und GitHub-Seite neben **Protokolle speichern...**.

Der Kopf des Qt-Quick-Fensters hat eine Sprachauswahl; die Auswahl wird gespeichert und gilt beim nächsten Start. Außerdem fragt es die Position des Drahtvorschubs des Lötkolbens ab und setzt sie zurück (Schätzung im offenen Regelkreis; das Zurücksetzen verlangt eine Bestätigung). Die Identitätsabfrage zeigt auch die Patch-Nummer der Firmware, wenn die Platine sie sendet (URTC-Firmware 0.3.5 und neuer); ältere Firmware zeigt nur Major.Minor.

Der bestehende Live-CAN-Diagnoseablauf verwendet jetzt eine dunkelblau-cyanfarbene Steueroberfläche: Produktkopf, kontrastreiche Verbindungskarte, klare Werkzeug-Tabs, dunkles Sitzungsprotokoll und sichtbarer Fortschritt. Diese Änderung von Darstellung und Zugänglichkeit verändert weder passives Monitoring noch Befehlsrouting, und nichts davon wurde auf einer echten Platine ausprobiert.

### Kopfzeile und Werkzeuge

- **Kopfzeile** - der Verbindungsstatus, die Busgesundheitswarnung, die Sprachauswahl (die Wahl wird gespeichert und gilt ab dem nächsten Start) und die Version.
- **Protokolle speichern...** und **SITZUNG EXPORTIEREN (LOG MIT HASH)** - das Bildschirmprotokoll als reiner Text bzw. ein Zip mit dem Protokoll, einem Manifest, das es über seinen SHA-256 benennt, und der Systemdiagnose (siehe „Protokolle und Debug-Pakete“ unten).
- **Über URTC Tester** - Version und Autor, mit Schaltflächen für **Readme** (in der Sprache der Oberfläche, wenn eine Übersetzung existiert), **Lizenz** und die **URTC GitHub**-Seite des Projekts.

### Dateistruktur

Der Tester ist aus Gründen der Lesbarkeit in Module nach Zuständigkeit organisiert - es gibt keinen funktionalen Unterschied zwischen separaten Dateien und einer großen Datei. Die vollständige Aufschlüsselung Datei für Datei steht im Abschnitt „📂 Struktur des Repositorys“ weiter unten in diesem Dokument.

**Gefährliche Kennungen in einem Plan**: Ein Planschritt, der eine Kennung schreibt, die ändert, was die Platine ist und die der Plan nicht ohnehin ablehnt (Fehler quittieren), fragt zuerst den Bediener. `"plan_dangerous_ids"` in `config.json` wählt `"confirm"` (Standard), `"allow"` (wie bisher senden) oder `"refuse"` (nie senden); jedes andere Wort gilt als `"refuse"`, und das Qt-Quick-Deck hat dafür unter dem Signatur-Kontrollkästchen eine Auswahlliste. Die PID-Einstellungen (`0x1B9`) und die Bootloader-Rahmen `0x7E9`-`0x7EF` sendet ein Plan nie.

**Wiederholte Befehle**: Ein Befehl, den die Firmware verwirft, wenn er nicht aufgefrischt wird (eine Heizung, eine Bohrmaschine, ein Laser, ein Lüfter), wird standardmäßig alle 150 ms oder im Takt des jeweiligen Werkzeugs wiederholt. `"keepalive"` in `config.json` ändert das: `"interval_ms"` (eine ganze Zahl von 20 bis 200) legt einen Takt für alle fest, und `"single_io_thread": true` wiederholt alle von einem gemeinsamen Thread aus, ein Frame nach dem anderen, statt je einen Thread (standardmäßig aus). Ein Wert außerhalb dieser Grenzen behält den Standard.

**Ein eingeschaltetes Werkzeug erhöhen**: Ein Werkzeug, dessen Befehl wiederholt wird (eine Heizung, eine Bohrmaschine, der Laser), übernimmt den Wert, der beim Einschalten bestätigt wurde. Wird er um mehr als 20 % über diesen Wert erhöht, wird erneut um eine Bestätigung gebeten (Senken fragt nie, und ein Ziehen in kleinen Schritten kann die Grenze nicht umgehen). `"power_guard"` in `config.json` ändert das: `"rise_percent"` (eine ganze Zahl von 0 bis 500) legt den Prozentsatz fest, `"enabled": false` schaltet die Rückfrage aus (standardmäßig an). Ein Wert außerhalb dieser Grenzen behält den Standardwert.

**Ein Bus mit gemischten Geschwindigkeiten**: Ein Kopf mit einer anderen Geschwindigkeit als der Bus ist nicht zu hören und kann seine Geschwindigkeit daher nicht angeben; der Tester erkennt den Bus an seinen Symptomen und zeigt eine Warnung: die Fehlerzähler oder ein Bus-off der gehörten Köpfe (Gesundheitsframe `0x1B8`), eine Suche bei allen Geschwindigkeiten, die niemanden findet, oder ein Kopf, der bekanntermaßen für 500 kbit/s gebaut ist. `"bus_health"` in `config.json` legt die Schwellen fest: `"tec_warn"`, `"rec_warn"` und `"bus_off_warn"` (ganze Zahlen von 1 bis 255; standardmäßig 96, 96 und 1) und `"legacy_heads"` (die Namen oder Seriennummern der für 500 kbit/s gebauten Köpfe). Ein Wert außerhalb der Grenzen behält den Standardwert. Mit simulierten Bussen getestet; nichts ist auf einem echten Bus gelaufen.

**Sprache**: Englisch als Standard. Wird mit der Sprachauswahl in der Kopfzeile des Fensters gewechselt - wechselt die Oberfläche (Beschriftungen, Schaltflächen, Dialoge, und Protokollnachrichten) zu einer der 8 verfügbaren Sprachen,
speichert sofort in `config.json` neben dem Tester, angewendet beim
nächsten Start. Übersetzungen leben in reinen Textdateien unter
`language/` (`english.lng`, `spanish.lng`, `italian.lng`, `french.lng`,
`german.lng`, `chinese.lng`, `japanese.lng`, `portuguese.lng`) als einfache
`SCHLÜSSEL=Wert`-Paare, eines pro Zeile -
Zeilen, die mit `#` beginnen, und leere Zeilen werden ignoriert, und ein
wörtliches `\n` innerhalb eines Werts wird zu einem echten Zeilenumbruch
(verwendet von der Handvoll mehrzeiliger Dialognachrichten). Aus dem Katalog von URTC-COMMON erzeugt (eine Übersetzung wird dort korrigiert und die Dateien werden neu geschrieben, nie von Hand bearbeitet), oder als Ausgangspunkt für eine andere Sprache (fügen Sie `language/<name>.lng`
hinzu, fügen Sie `("<name>", "Eigener Name")` zu `AVAILABLE_LANGUAGES`
nahe dem Anfang von `tester_config.py` hinzu, und setzen Sie
`"language": "<name>"` in `config.json`). Ein fehlender Schlüssel aus
einer Sprachdatei fällt darauf zurück, den Namen dieses Schlüssels
selbst anzuzeigen, statt abzustürzen, und eine fehlende oder unlesbare
Sprachdatei (fehlerhafte Bearbeitung, falscher Dateiname) fällt für die
gesamte Oberfläche auf Englisch zurück - so oder so bleibt das Tool
nutzbar, während die Unstimmigkeit behoben wird.

**SLCAN/SocketCAN-Einrichtung unter Linux** (Neuprogrammieren des Adapters, serielle
Berechtigungen, Aktivierung mit `ip link`) ist genau dieselbe wie
Abschnitt 1 des Flashers - siehe die eigene
[README von URTC Flasher](https://github.com/JuanenRac/URTC-FLASHER)
Abschnitte 1 und 2, statt es hier zu duplizieren.

<!-- urtc-section:compatibility -->
### Voraussetzungen und Kompatibilität

Welche Versionen der URTC-Programme zusammenarbeiten und welche Protokollversion jede spricht, steht in der Kompatibilitätstabelle, die URTC-COMMON erzeugt: [docs/COMPATIBILITY.md](https://github.com/JuanenRac/URTC/blob/main/docs/COMPATIBILITY.md). Die Notizen einer Version der Repositories, die `tools/changelog_section.py` mitführen (die Firmware, der Flasher, der Tester und der Updater), sind der Abschnitt des CHANGELOG dieser Version, gefolgt von dieser Tabelle: `python tools/changelog_section.py VERSION --compat`.
<!-- /urtc-section:compatibility -->

## 🧪 Tests

Die Suite hat 1489 Tests (`python -m pytest -q`; mit Qt auf einem Rechner ohne Bildschirm `QT_QPA_PLATFORM=offscreen`; die, die PySide6 brauchen, werden ohne übersprungen): die CAN-Nutzdaten-Kodierer und -Dekodierer jeder Werkzeugfamilie, die SLCAN- und SocketCAN-Transporte gegen Attrappen, die Identitätsabfrage, der Selbsttest, die Watchdog-Keepalives, die Busgesundheitsprüfung, die Testpläne und der Modus ohne Fenster, der Sitzungsexport mit seinem Hash, die Sprachdateien und die Qt-Quick-Panels. Vier Skripte im Wurzelverzeichnis (`verify_qt_*.py`) steuern die Qt-Quick-Panels mit einer echten Qt-Ereignisschleife durchgängig an. Die CI führt außerdem `ruff check`, `python -m mypy` und `tools/ci_validate.py` aus. Nichts davon lief gegen eine echte Platine.

### Betrieb und Werkzeuge

* **Erster Start eines aktualisierten Programms:** Der Starter (`urtc_can/launcher.py`) startet die Version, auf die `current.txt` zeigt, und kehrt von selbst zur vorherigen zurück, wenn ein erster Start scheitert (er endet mit einem Fehler, bevor das Programm `mark_started` gemeldet hat). Wird `URTC_UPDATE_FIRST_START_MIN_S` auf eine Sekundenzahl über null gesetzt, gilt auch ein erster Start als gescheitert, der früher mit Code 0 endet; ohne Wert, mit 0 oder einem negativen Wert ändert sich nichts, ein Kommandozeilenprogramm, das absichtlich schnell endet, ist also nicht betroffen.

## 🏗️ Build und Veröffentlichung

Oder erstellen Sie ein eigenständiges Binary: `build_exe.bat` unter
Windows, `./build_exe.sh` unter Linux. Beide bereinigen zuerst
`build/`/`dist/` und bündeln `assets/` (das Banner und das Symbol) in
das Executable - siehe [docs/BUILD_AND_RUN.md](docs/BUILD_AND_RUN.md)
für den versionsneutralen Validierungspfad
(`build-test.bat`/`build-test.sh`), auf dem diese Paketierungsskripte
aufbauen, und das eigene README des Flashers für die vollständige
Begründung hinter den Paketierungsskripten selbst, da sie hier identisch
gilt.

**Version:** `TESTER_VERSION` (in `tester_config.py`, sichtbar in der Titelleiste, im Über-Dialog, in den Sitzungsprotokollen und in den Debug-Paketen) folgt `MAJOR.MINOR.PATCH` und wird nur durch den ausdrücklichen Schritt `python bump.py` erhöht. Das Ausführen aus dem Quelltext (`python urtc_tester.py`) und das Bauen (`build_exe.bat` / `build_exe.sh`) berühren sie nie. Den Versionsverlauf siehe `CHANGELOG.md`.

## 📂 Struktur des Repositorys

<p align="center">
  <img src="images/repository-structure.svg" alt="Struktur des Repositorys URTC-TESTER" width="100%">
</p>

<details>
<summary>Textversion des Baums</summary>

```text
URTC-TESTER/
├── urtc_tester.py                                     Einstiegspunkt
├── qt_tester.py                                       das Qt-Quick-Deck
├── qt_tool_panel.py                                   das aus dem Profil gezeichnete Werkzeug-Panel
├── tester_*.py                                        Transporte, Monitor, Selbsttest, Pläne, Telemetrie
├── advanced_protocol.py                               reine CAN-Nutzdaten-Kodierer
├── verify_qt_*.py                                     End-to-End-Prüfungen der Qt-Panels
├── urtc_can/                                          Protokoll, Transporte und Updates (Kopie)
├── urtc_ui/                                           Oberflächen-Helfer (Kopie)
├── tests/                                             eine Testdatei je Bereich
├── plans/                                             Beispiel-Testpläne (JSON)
├── language/                                          die acht .lng-Sprachdateien
├── assets/                                            QML, Banner und Symbol
├── docs/                                              Architektur, Build und Betrieb
├── logs/                                              Sitzungsprotokolle (nicht in Git)
├── tools/                                             Build-Prüfung und gemeinsame Werkzeuge
├── images/                                            Banner und Bilder dieses READMEs
├── .github/                                           CI-Workflow sowie Vorlagen für Issues und Pull Requests
├── test.sh test.bat                                   führen die Tests aus
├── run.sh run.bat                                     starten das Programm
├── build-test.sh build-test.bat                       Build- und Testskripte, die im Repository nichts ändern
├── urtc.project.json                                  Manifest: Version, Rolle, Reifegrad und Build-Befehl
├── CHANGELOG.md                                       was sich in jeder Version geändert hat
├── SECURITY.md SUPPORT.md LICENSE                     Sicherheitsrichtlinie, Support und Lizenz
├── CONTRIBUTING.md CODE_OF_CONDUCT.md                 wie man mitwirkt, und der Verhaltenskodex
├── .gitattributes .gitignore                          Git-Einstellungen
├── build_exe.sh build_exe.bat                         eigenständiges Programm (PyInstaller)
├── bump.py bump_version.py bump_manifest_version.py   Skripte, die die Version erhöhen
├── requirements*.txt requirements*.lock               Abhängigkeiten, mit ihren Sperren
├── mypy.ini ruff.toml .coveragerc                     Einstellungen für Typen, Lint und Abdeckung
├── urtc_i18n.lock.json                                Sperre der erzeugten Sprachdateien
└── NOTICE LICENSE.md                                  Urheberrechtshinweis und Dokumentationslizenz
```

</details>

Die kommentierte Liste jeder Quelldatei, eine Zeile je Datei, steht in [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md).

## 🗺️ Roadmap und bekannte Grenzen

Der Nachweisvertrag dieses Testers - was als bestanden, fehlgeschlagen oder unbestimmt zählt, warum ein fehlender Nachweis immer unbestimmt und nie bestanden bedeutet und warum er selbst keine Berechtigung zum Flashen von Firmware erteilt - ist in [docs/INTEGRATION_CONTRACT.md](docs/INTEGRATION_CONTRACT.md) dokumentiert.

- **Nicht gegen echte Hardware getestet.** Jedes Teil - die Transportschicht, die Behandlung der CAN-IDs und des Byte-Layouts, das Timing der Watchdog-Auffrischung - wurde isoliert geprüft (simulierte Frames, wo relevant ein echter Subprozess für das Timing), aber die Umgebung, die dies gebaut hat, hat keinen USB-Zugriff. Behandeln Sie eine erste echte Sitzung mit derselben Vorsicht, die das README des Flashers verlangt.
- **Ein Werkzeugpanel nach dem anderen, gewollt**, keine aktuelle Einschränkung, die später entfernt werden soll - den Grund nennt die Einleitung oben.
- **Die globalen LED-Farben sind eine direkte Übersteuerung**, kein Rücklesen in Echtzeit - es gibt keine Telemetrie darüber, was die Status- und Ring-LEDs gerade tatsächlich anzeigen, nur darüber, was zuletzt befohlen wurde.
- **Das Wärmebild der Thermischen Inspektion wird auf Abruf geholt, nicht als Live-Strom.** Ein vollständiges Bild zu lesen bedeutet, alle 48 Blöcke nacheinander über CAN abzufragen (im ungünstigsten Fall bei der Auflösung des MLX90640/MLX90642); das kann einige Sekunden dauern, und das CAN-Protokoll dieses Testers kennt keinen Dauersendemodus, der es schneller machen würde.
  Zuerst muss eine Erfassung ausgelöst werden; Wärmebild Lesen wartet dann bis zu zwei Sekunden darauf, dass der Sensor „bereit“ meldet, und liest andernfalls nichts, weil die Firmware Blockanfragen vorher nicht beantwortet. Zuerst wird abgefragt, welcher Sensor verbaut ist (48 Blöcke für MLX90640/MLX90642, 12 für MLX90641), und ein verlorener Block lässt seine Pixel leer, statt den Rest des Bildes zu verschieben.
- **Selbsttest ausführen deckt nur 7 der 25 Werkzeuge ab** (Lötkolben, Bohrer, Laser, 3D-Drucker, AOI, Vakuum, Scan-Sonde) - siehe „Wie es funktioniert“ oben für die vollständige Erklärung. Die anderen 18 Werkzeuge erhalten von dieser Schaltfläche keine automatisierte Prüfung; sie zu überprüfen heißt weiterhin, die echte Hardware dabei zu beobachten, wie sie auf die Bedienelemente ihres eigenen Panels reagiert.

## 🌍 Sprachen

README und Texte gibt es auf Englisch, Spanisch, Französisch, Italienisch, Deutsch, Chinesisch, Japanisch und europäischem Portugiesisch.

## 🔗 Verwandte Projekte

URTC besteht aus unabhängigen Repositories mit jeweils eigener Version, eigenen Tests und eigenem README. Das ist die Familie, nach Gruppen:

* **URTC Tool Platform:**
  * [URTC](https://github.com/JuanenRac/URTC) - Firmware der Werkzeugkopf-Platine (25 Werkzeugprofile, CAN-Bootloader) und die Referenz des CAN-Protokolls.
  * [URTC-COMMON](https://github.com/JuanenRac/URTC-COMMON) - das CAN-Protokoll einmal als Daten geschrieben (Spezifikation, erzeugte Tabellen, Konformitätsvektoren) und der Code, den die Programme teilen.
  * [URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER) - Desktop-Werkzeug, das die Platinen-Firmware über CAN oder über SWD/JTAG aktualisiert.
  * [URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY) - Gateway vor dem CAN-Bus: lässt nur gelistete Kennungen durch, begrenzt ihre Rate und verlangt einen Sitzungsschlüssel.
  * [URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK) - hardwareunabhängige C-Logik und Befehlsprotokoll für eine Werkzeugablage mit Vorheizen und Lebenszyklusverfolgung.
  * **URTC-TESTER** (dieses Repository) - Desktop-Live-Tester für den CAN-Bus, der die Bedienelemente und die Telemetrie des von einer Platine gemeldeten Werkzeugprofils zeigt.
  * [URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL) - Sensor-Frame-Protokoll in C und ein Python-Thermo-/RGB-Begleiter für einen Inspektions-Werkzeugkopf.
  * [URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO) - Browser-App, die die Platine über Web Serial und SLCAN flasht und testet, ohne Installation.
* **Ecosystem Operations:**
  * [URTC-DEVTOOLS](https://github.com/JuanenRac/URTC-DEVTOOLS) - die gemeinsamen Repository-Werkzeuge der Familie als versionierter Satz, mit einer Sperrdatei, die eine bearbeitete von einer veralteten Kopie unterscheidet.
  * [URTC-DOCS](https://github.com/JuanenRac/URTC-DOCS) - Architektur, Schnittstellen, Sicherheitsbasis und erzeugter Katalog des Ökosystems sowie die Werkzeuge, die alle Repositories vergleichen.
  * [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER) - Desktop-Werkzeug, das die Repositories der URTC-Familie erkennt, installiert und aktualisiert, jeweils eine ausdrückliche Aktion.

**Schwesterprojekte (unabhängig, mit derselben Basis und denselben Werkzeugen):**

* **[HYDRA-UMC-DOCS](https://github.com/JuanenRac/HYDRA-UMC-DOCS)** - Schwesterprojekt: das Dokumentationszentrum von HYDRA-UMC, einem unabhängigen Ökosystem, das Basis und Werkzeuge mit diesem teilt
* **[ARMOR-DOCS](https://github.com/JuanenRac/ARMOR-DOCS)** - Schwesterprojekt: das Dokumentationszentrum von A.R.M.O.R., dem Sicherheits-Ökosystem, ebenfalls unabhängig und auf derselben Basis
* **[JuanenRac](https://github.com/JuanenRac/JuanenRac)** - das Profil und das Status-Dashboard aller Ökosysteme

## 📚 Dokumentation

- **[docs/WINDOW_GUIDE.md](docs/WINDOW_GUIDE.md)** — ein Rundgang durch das Fenster mit Bildern: das Hauptfenster, die Hilfe und das Update-Fenster.
- **[CONTRIBUTING.md](CONTRIBUTING.md)** — Technologie-Stack und Programmierrichtlinien für einen Pull Request.
- **[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)** — die in dieser Community erwarteten Verhaltensregeln.
- **[SECURITY.md](SECURITY.md)** — wie man eine Schwachstelle meldet, und die tatsächlichen Sicherheitsschwerpunkte dieses Projekts.
- **[SUPPORT.md](SUPPORT.md)** — wo man Fragen stellt und Fehler meldet.
- **[LICENSE.md](LICENSE.md)** — die eigene Lizenz dieses Projekts.

## 🤝 Mitwirken und Community

* Führen Sie vor einem Pull Request `URTC_CI=1 python tools/ci_validate.py` aus: Es muss bestehen. Siehe [CONTRIBUTING.md](CONTRIBUTING.md) und den [Verhaltenskodex](CODE_OF_CONDUCT.md).
* Das README gibt es in acht Sprachen: Eine Textänderung wird in allen acht Dateien vorgenommen, und die mit anderen Repositories geteilten Abschnitte schreibt `tools/readme_sections.py` von URTC-COMMON.
* Eine Änderung am CAN-Protokoll beginnt in URTC-COMMON (`spec/can_protocol.json`) und gelangt über die geprüfte Kopie in dieses Repository.
* Beschreiben Sie nichts als auf einer Platine funktionierend, was nur gebaut wurde.
* Melden Sie eine Schwachstelle privat: [SECURITY.md](SECURITY.md). Fragen, Ideen und Meldungen: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTOR

**JuanenRac** (Electro Hobby 3D)
📧 electrohobby3d@gmail.com
📺 [youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## 📜 LIZENZ

Lizenz: **GPL-3.0-or-later** für den Quellcode, **CC BY-SA 4.0** für diese
Dokumentation - siehe `LICENSE` in diesem Repository, oder den
Abschnitt „Lizenz und Urheberrechtshinweise“ am Ende dieses Dokuments.

URTC Tester ist (c) 2026 JuanenRac (Electro Hobby 3D). Dieser Hinweis
muss in jeder Verteilung dieses Projekts oder abgeleiteter Werke
enthalten sein.

Dieses Projekt besteht aus Quellcode und seiner eigenen Dokumentation,
die unter verschiedenen Lizenzen verfügbar gemacht werden - jede
passend zu dem, was sie tatsächlich abdeckt:

1. Der Quellcode (`urtc_tester.py` und jedes `tester_*.py`-Modul) und
   jedes daraus über `build_exe.bat`/`build_exe.sh` erstellte Programm
   sind unter der **GNU General Public License v3.0 or later (GPL-3.0-or-later)**
   verfügbar. Vollständiger Text unter
   https://www.gnu.org/licenses/gpl-3.0.html.

2. Die Dokumentation (dieses README und seine eigenen Übersetzungen -
   `README_spa.md`, `README_ita.md`, `README_fra.md`, `README_deu.md`,
   `README_zho.md`, `README_jpn.md`, `README_por.md` und die Anleitungen in `docs/`)
   ist unter **Creative Commons Attribution-ShareAlike 4.0
   International (CC BY-SA 4.0)** verfügbar. Vollständiger Text unter
   https://creativecommons.org/licenses/by-sa/4.0/.

Dieser Tester ist der Live-CAN-Bus-Diagnosebegleiter des Projekts [URTC (Universal Robot Tool Controller)](https://github.com/JuanenRac/URTC) - siehe dessen eigenes Repository für die Platinen-Firmware, die Hardware-Entwürfe und die vollständige Protokolldokumentation, gegen die dieser Tester geprüft wird. Die eigene Firmware von URTC steht unter GPL-3.0-or-later und ihre Hardware-Entwürfe unter CERN-OHL-S v2; die Lizenz dieses Testers erstreckt sich nicht auf dieses separate Projekt, und umgekehrt. Eine webbasierte Alternative mit ähnlichem Funktionsumfang gibt es ebenfalls: [URTC Web Studio](https://github.com/JuanenRac/URTC-WEB-STUDIO).

Wenn Sie auf diesem Projekt aufbauen, denken Sie an die Lizenztrennung:
Codeänderungen sollten GPL-3.0-or-later bleiben, Dokumentationsableitungen
sollten CC BY-SA bleiben - jeweils mit Zuschreibung zurück an dieses
Projekt und seinen Autor.
