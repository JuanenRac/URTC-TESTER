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
  🇮🇹 <b>Italiano</b> |
  <a href="README_deu.md">🇩🇪 Deutsch</a> |
  <a href="README_zho.md">🇨🇳 简体中文</a> |
  <a href="README_jpn.md">🇯🇵 日本語</a> |
  <a href="README_por.md">🇵🇹 Português</a>
</p>

### Un esercitatore di bus CAN dal vivo per la scheda URTC: mostra solo i controlli e la telemetria della testa utensile collegata

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Linguaggio-Python-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/UI-Qt%20Quick-38d4e6.svg" alt="Qt Quick">
  <img src="https://img.shields.io/badge/Tests-1491-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Protocollo-CAN-yellow.svg" alt="CAN">
</p>

---

**Verifica di onestà - cosa funziona davvero oggi:** gli encoder di payload CAN per le famiglie di controllo migrate a Qt Quick (`advanced_protocol.py`) sono reali e coperti dai test in `tests/` (`python -m pytest -q`). Anche la CI di questo repository (`.github/workflows/ci.yml`) li esegue, insieme a `ruff check`, `python -m mypy`, `tools/ci_validate.py`, una compilazione di sintassi di ogni file `.py` e i quattro script `verify_qt_*.py`, quindi una regressione lì fa fallire la build. I quattro script `verify_qt_*.py` nella radice del repository (`verify_qt_custom_frame.py`, `verify_qt_telemetry_watch.py`, `verify_qt_utility_panels.py`, `verify_qt_selftest.py`) sono vere verifiche end-to-end, deliberatamente tenute fuori da `tests/`, contro un trasporto fittizio con vera consegna di segnali cross-thread - tutti e quattro passano con `QT_QPA_PLATFORM=offscreen python verify_qt_*.py`, che la CI esegue a sua volta. Questo è il tetto onesto di ciò che viene verificato automaticamente: il livello di trasporto, la gestione ID/layout dei byte CAN, e la logica del ponte Qt Quick sono reali ed esercitati contro frame simulati, non hardware reale - come già dicono i «limiti noti» più sotto, questo è stato costruito senza accesso USB, quindi niente qui è stato ancora verificato contro una scheda reale. `qt_tester.py` e `assets/qml/TesterDeck.qml` sono l'implementazione reale e sostanziale (migliaia di righe combinate), esercitata dai test con schede simulate e dagli script di verifica, mai da una scheda reale.

---

> **Stato di sicurezza (safety e security):** questo ecosistema non è un sistema di sicurezza certificato e non esiste ancora alcuna scheda URTC assemblata. Il bootloader principale controlla le immagini firmware con CRC32 e un record Ed25519 rispetto a una tabella di chiavi pubbliche e non custodisce alcun segreto; le release ufficiali sono firmate con la chiave di firma delle immagini delle release, mentre le build da banco si fidano di una chiave pubblica di sviluppo (`signing_key_kind: dev`), quindi chiunque può produrre un'immagine accettata da un bootloader da banco; nulla è stato trasmesso a una scheda reale. Leggi la [base di sicurezza](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/SECURITY_BASELINE.md) e il [modello delle minacce](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/THREAT_MODEL.md) prima di fidarti di qualsiasi affermazione qui per la sicurezza di una persona.

## 📋 In breve

| | |
|---|---|
| Versione | `0.6.8` |
| Maturità | Funzionale |
| Test | 1491 (`python -m pytest -q`) |
| Tecnologia | Python / PySide6 / Qt Quick / live CAN bus diagnostics |
| Destinazione | Il PC di chi lo usa |
| Su hardware reale | Solo simulato: provato con emulatori, test double o simulatori; per questa versione non risulta alcuna esecuzione su hardware reale |

**Vai a:** [Panoramica](#-panoramica) · [Architettura](#-architettura) · [Funzionalità](#-funzionalità) · [Sicurezza](#-sicurezza-e-protezione) · [Interfacce](#-interfacce) · [Avvio rapido](#-avvio-rapido) · [Test](#-test) · [Struttura](#-struttura-del-repository) · [Correlati](#-progetti-correlati)

<!-- urtc-section:status_tester -->
## 🚦 Stato del progetto

🟢 fatto e verificato · 🟡 funziona, con limiti noti · 🟠 a metà o non verificato · 🔴 non fatto o non funzionante. Nulla è verde se non ha mai girato su hardware reale.

| Parte | Stato | Ciò che il repository può dimostrare |
| --- | :---: | --- |
| Software | 🟡 | Funziona su un PC e contro il simulatore; mai usato con una scheda reale. |
| Interfaccia | 🟡 | La finestra funziona ed è verificata con una scheda simulata; non provata con un adattatore reale. |
| Test | 🟢 | La suite di test passa nella CI a ogni push. |
| Hardware reale | 🟠 | Nessuna esecuzione su una scheda reale: la prova al banco è ancora da fare. |
| Lingue e accessibilità | 🟡 | L'interfaccia e la sua guida sono in otto lingue; l'uso con tastiera e screen reader non è stato provato |
| Documentazione | 🟡 | README in otto lingue e documenti di riferimento; le traduzioni non sono state riviste da madrelingua. |

<!-- /urtc-section:status_tester -->

## 🎯 Panoramica

Un esercitatore live del bus CAN per la scheda URTC. Si connette tramite
lo stesso adattatore USB-CAN usato dal flasher, chiede alla scheda per
quale dei suoi 25 profili strumento è attualmente configurata via jumper,
e mostra solo i controlli e la telemetria propri di quello strumento -
non una singola finestra che cerca di rappresentare tutti e 25 insieme.
Tutto ciò che fa è un comando runtime o una lettura di telemetria contro
l'applicazione in esecuzione; non tocca mai la flash, quindi non c'è
nulla qui che possa lasciare la scheda meno funzionante di come ha
iniziato.

### Relazione con il flasher

Questo strumento e [URTC Flasher](https://github.com/JuanenRac/URTC-FLASHER) condividono lo stesso layer di
trasporto (le classi SLCAN e SocketCAN sono identiche) poiché entrambi
in definitiva devono solo far entrare e uscire frame CAN dallo stesso
tipo di adattatore, ma svolgono compiti fondamentalmente diversi:

| | Flasher | Tester |
|---|---|---|
| Tocca la flash | Sì (è tutto il punto) | Mai |
| Parla con | Il bootloader, principalmente | L'applicazione in esecuzione |
| Scopo | Aggiornare il firmware | Esercitare/verificare l'hardware reale di una testa strumento |

Se non sei sicuro di quale ti serva: se la scheda sta già eseguendo
firmware e vuoi controllare che uno strumento funzioni davvero (il
riscaldatore scalda, il motore gira, il LED si accende), vuoi questo.

## 🧩 Ruolo in URTC

URTC-TESTER è il programma che verifica che cosa fa davvero una testa utensile URTC mentre esegue la sua applicazione: si collega con lo stesso adattatore USB-CAN di URTC-FLASHER, chiede alla scheda per quale dei suoi 25 profili utensile è configurata con i ponticelli e mostra solo i controlli e la telemetria di quell'utensile, mai una finestra che cerchi di rappresentarli tutti e 25. Tutto ciò che fa è un comando in esecuzione o una lettura di telemetria; non tocca mai la flash, quindi non può lasciare una scheda peggio di come l'ha trovata. Il protocollo è quello di URTC-COMMON, e URTC-WEB-STUDIO offre gli stessi flussi in un browser.

## 🏛️ Architettura

<p align="center">
  <img src="images/architecture.svg" alt="Architettura di URTC-TESTER: chi lo usa, che cosa contiene e da che cosa dipende" width="100%">
</p>

Come si incastrano le parti di questo repository: chi lo usa, che cosa contiene e da che cosa dipende. L'immagine è disegnata da `docs/architecture.json` e verificata rispetto al codice.

<!-- urtc-section:updates -->
### Come si aggiorna

Questo programma può cercare una versione più recente di sé stesso: il pulsante «Cerca aggiornamenti» interroga GitHub una volta e propone un pacchetto firmato solo se è per il tuo sistema e più recente. Nulla viene controllato o installato da solo a meno che tu non attivi il controllo, e un aggiornamento richiede la tua conferma. Il pacchetto deve corrispondere al suo SHA-256 e alla firma della chiave delle release fissata nel programma; la versione precedente viene conservata e ripristinata da sola se la nuova non si avvia. `urtc-updater --cli package list|check|install|rollback` fa lo stesso da riga di comando per il flasher e il tester, e `install --file` funziona senza rete.
<!-- /urtc-section:updates -->

<!-- urtc-section:screenshots -->
## 🖼️ Schermate

Catturate su un banco di prova con dati di esempio inventati e senza alcuna installazione reale dietro.

<p align="center">
  <img src="images/screenshots/deck.png" alt="Finestra principale" width="100%">
</p>

<p align="center"><em>La finestra all'apertura: il varco di trasporto, la modalità sicura di solo ascolto, i profili degli utensili e i punti di controllo di identità e salute.</em></p>

<p align="center">
  <img src="images/screenshots/heads.png" alt="Teste utensile sul bus" width="100%">
</p>

<p align="center"><em>Teste utensile sul bus: un bus modellato con sei teste, una per ogni stato possibile (selezionata, conflitto di indirizzo, guasto memorizzato, nel bootloader, persa e pronta).</em></p>

<p align="center">
  <img src="images/screenshots/history.png" alt="Cronologia" width="100%">
</p>

<p align="center"><em>La finestra della cronologia: tutti i record che i programmi hanno scritto per ogni scheda, il più recente per primo, ciascuno verificato a sé, con una colonna Firma che dice se è firmato, con quale delle tue chiavi, o se non è valido.</em></p>

<p align="center">
  <img src="images/screenshots/updates.png" alt="Cerca aggiornamenti" width="100%">
</p>

<p align="center"><em>La finestra degli aggiornamenti: un pacchetto firmato più recente viene installato solo dopo la tua conferma.</em></p>
<!-- /urtc-section:screenshots -->

## ✨ Funzionalità

**Registratore di guasti, funzioni opzionali, banco del rack e vista termica (nuovo, verificato solo con simulazioni):** il pannello legge la scatola nera della scheda (`0x1A8` / `0x1A9`) e la salva in CSV e JSON, automaticamente una volta per ogni errore segnalato dalla scheda quando l'opzione è attiva; legge i registri lasciati dall'ultimo HardFault (`0x1BC` / `0x1BD`, solo da un firmware compilato con la cattura dei crash) e li salva in JSON; attiva le funzioni opzionali del firmware (`0x1AE` / `0x1AF`, spente per impostazione predefinita, efficaci al prossimo avvio; un secondo interruttore, `ALLOW_UPDATE_ACTIVE_ACTUATOR`, accetta la fine dell'aggiornamento di una scheda slave con un utensile attivo: spento per impostazione predefinita, con conferma e voce nel registro); ha un rack di utensili simulato con il protocollo seriale di URTC-SMART-RACK, l'identità di ogni testa (tipo e numero di serie) e l'esportazione di una pagina di stato; e mostra l'immagine di ispezione termica in falsi colori (un'immagine simulata lo dichiara). I nomi e i tipi degli utensili ora derivano dai profili utensile condivisi di URTC-COMMON. Nulla di tutto ciò è stato usato con una scheda reale.

**PID del riscaldatore (nuovo, verificato solo con simulazioni):** il pannello legge lo stato del PID del riscaldatore del firmware (`0x1B9` / `0x1BA`: i guadagni in vigore, lo stato e l'uscita dell'ultimo ciclo di controllo), salva i guadagni (da 0 a 600) e avvia o annulla l'autotuning a relè, che scalda la punta attorno al setpoint attuale del saldatore (da 100 a 445 C) e salva i guadagni trovati. Salvare i guadagni e avviare l'autotuning chiedono la solita conferma; annullare no. Anche la testa simulata della riga di comando (`--transport simulate`) risponde a questi frame. La funzione va prima attivata tra le funzioni opzionali; nulla di tutto ciò è stato usato con una scheda reale.

### Come funziona

La finestra è disposta in 3 colonne: sinistra e centro contengono le
sezioni sempre visibili qui sotto (1-4, poi 6), destra contiene il
pannello per strumento della sezione 5, che è l'unica parte della
finestra che effettivamente cambia in base a cosa viene rilevato.
Dividere le sezioni sempre visibili su 2 colonne invece di impilarle
tutte in una mantiene la finestra dal crescere abbastanza in altezza da
non stare in uno schermo ordinario, man mano che più di queste sezioni
sono state aggiunte nel tempo. Il pannello stesso della stampante 3D (il
più alto dei 25) va un passo oltre e divide i propri controlli in 2
sottocolonne internamente, per lo stesso motivo. Vedi
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) per la guida
all'architettura a livello di modulo che questa sezione riassume.

**Connetti** (sezione 1, identica al flasher): scegli Seriale/SLCAN o
SocketCAN, la porta/interfaccia, opzionalmente auto-rileva la velocità del bus,
poi Connetti.

**Il rilevamento avviene automaticamente alla connessione** (o clicca
**Rileva** per ripeterlo): lo strumento invia `0x110` (interroga
strumento attivo) e `0x7F8` (interroga versione), e usa la risposta
per:
- Mostrare quale dei 25 profili strumento è attivo, e lo stato generale
  della scheda (qualsiasi errore dichiarato, guasto bus CAN, ancora
  nella schermata di avvio).
- Mostrare l'HardwareID e la versione firmware riportati, segnalando
  una discrepanza se non corrisponde al proprio `THIS_HARDWARE_ID` di
  questo progetto.
- Costruire il pannello **Controlli Strumento** a destra per quello
  strumento specifico - e solo quello strumento. Cambiare quale
  strumento è impostato tramite jumper e rilevare di nuovo smonta il vecchio pannello e
  ne costruisce uno nuovo da zero.

**Controlli Globali** (sezione 2, sempre visibile indipendentemente da
quale strumento è attivo): l'override del colore del LED di stato, il
colore e accensione/spegnimento dell'anello LED, e la modalità display
OLED (`0x100`) - questi si applicano a ogni strumento, quindi non si
spostano nel pannello dinamico. In modalità Ispezione AOI nello
specifico, l'accensione/spegnimento dell'anello qui viene ignorato a
favore del controllo strobo proprio di quello strumento (secondo
[docs/CANBUS.md](docs/CANBUS.md)) - il colore si applica comunque in entrambi i casi.

**Scheda di Espansione** (sezione 3, sempre visibile): il bus SPI
generico e la linea DIAG0 propri di `CONN_EXPANSION` - il passthrough
grezzo condiviso da tutte le varianti di scheda di espansione con
driver. L'ADS1115 e i sensori MLX9064x, e il driver proprio
dell'attuatore di crimpatura, non si controllano da qui - vivono
all'interno del pannello del proprio strumento invece (Sonda Volante,
Ispezione termica, Attuatore di Crimpatura - vedi sezione 4 sotto),
poiché quale di essi si applica realmente dipende da quale profilo
strumento è configurato via jumper.

**F-RAM di Persistenza** (sezione 4, anch'essa sempre visibile, ma
deliberatamente separata da Scheda di Espansione sopra): la FM24CL64B
condivide il bus I2C2 hardware proprio dell'OLED - un componente
centrale della scheda, non qualcosa cablato a `CONN_EXPANSION` affatto.
Raggruppare i due insieme implicherebbe una connessione tra loro che
non è reale - il connettore di espansione stesso non ha F-RAM, né
EEPROM, niente di non volatile su di esso.
- **Passthrough SPI**: digita byte hex separati da spazi (1-7 di essi,
  es. `01 02 03`), premi Invia, e vedi esattamente cosa è tornato su
  MISO durante quello stesso trasferimento (`0x180`/`0x181`) - un
  trasporto di byte grezzo, non consapevole dei registri TMC5160, come
  l'approccio proprio del firmware. Utile per esercitare il bus stesso
  prima che valga la pena costruire un pannello dedicato per il
  protocollo di registri di una specifica scheda di espansione.
- **Livello DIAG0**: **Interroga DIAG0** legge lo stato attuale della
  linea di diagnostica stall/guasto di un TMC5160 (`0x182`/`0x183`) -
  HIGH (inattivo) o LOW (asserito). Una semplice lettura polled, non un
  valore live/spinto - premi di nuovo il pulsante per aggiornarlo.
- **F-RAM di Persistenza**: **Interroga Stato** rilegge ciò che la
  scheda ha salvato l'ultima volta prima di una perdita di alimentazione
  (`0x190`/`0x191`) - quale strumento era, il setpoint, se un errore
  critico era attivo in quel momento. **Cancella F-RAM...** la cancella
  (`0x192`, con un dialogo di conferma prima - questo non può essere
  annullato).
- **Tipo scheda di espansione**: **Interroga** mostra quale delle 7
  configurazioni possibili di `CONN_EXPANSION` è attualmente impostata
  (`0x1A1` - vedi `EXPANSION.TXT`). Sola lettura qui - impostala dalla
  sezione CAN OTA propria di `URTC Flasher` invece, poiché è un passo
  di configurazione hardware una tantum, non qualcosa da cambiare con
  leggerezza da uno strumento diagnostico live.
- **Variante sensore MLX9064x**: **Interroga** mostra quale dei 3
  sensori termici della famiglia MLX9064x (o nessuno) è attualmente
  configurato (`0x1A7` - vedi `CANBUS.md`) - rilevante solo quando il
  tipo di scheda di espansione sopra è una variante Advanced o
  Basic+MLX9064x. Sola lettura qui, stesso ragionamento del tipo di
  scheda di espansione sopra.
- **Configurazione libera dello strumento**: **Interroga** mostra la
  lettura grezza dei jumper ID (0-31) accanto a ciò che dice
  attualmente il registro `free_tool_selection` della F-RAM (`0x1A3` -
  vedi `EEPROM.TXT` sezione 5) - consultato effettivamente solo da una
  scheda i cui jumper leggono 0x1F/11111b. Sola lettura qui, stesso
  ragionamento del tipo scheda di espansione sopra - `URTC Flasher` è
  l'unico strumento che lo scrive.
- **Tipo periferica e numero di serie**: **Interroga** mostra il tipo
  di periferica fisso (sempre URTC/0x03) accanto al numero di serie del
  dispositivo attualmente impostato (`0x1A5` - vedi `EEPROM.TXT`
  sezione 6), un'etichetta assegnata dall'host per distinguere più
  schede altrimenti identiche sullo stesso bus CAN. Sola lettura anche
  qui - `URTC Flasher` scrive il numero di serie, questo strumento lo
  legge solo indietro.

**Frame CAN Personalizzato** (sezione 6, anch'essa sempre visibile):
un'immissione di ID grezzo + byte hex con invio singolo e periodico -
per un comando che non ha ancora un proprio controllo qui, o per
testare qualcosa non (o non ancora) documentato in `docs/CANBUS.md`.
Nessuna validazione oltre all'intervallo ID e DLC≤8; qualsiasi cosa
questo invii è esattamente ciò che va sul bus. La stessa sezione apre
anche il **Monitor Bus Grezzo** (vedi sotto).

**Esegui Autotest** (accanto a Rileva): esegue un piccolo insieme di
controlli di comunicazione sicuri e a riposo per lo strumento
attualmente rilevato - conferma che sia l'interrogazione strumento
attivo che quella versione rispondano, poi (per strumenti con
telemetria) invia un setpoint/velocità/potenza sicuro di 0 e controlla
che arrivi la telemetria attesa. Deliberatamente non invia mai nulla
che effettivamente riscaldi, spari, o giri a potenza significativa -
questo verifica che il giro di comunicazione funzioni, non che un
attuatore risponda fisicamente, poiché confermare ciò richiede comunque
un umano che osserva. Chiede conferma prima di inviare qualsiasi cosa.
Ogni controllo termina con superato, fallito o indeterminato: il superato richiede una risposta leggibile che dica ciò che dice uno strumento sano a riposo (strumento giusto, applicazione in esecuzione, nessun flag di guasto, ogni campo nel suo intervallo, una temperatura sotto il limite e fredda quando il riscaldatore ha ricevuto l'ordine di spegnersi, un trapano fermo); nessuna risposta o una risposta sbagliata è fallito; una risposta illeggibile, un riscaldatore ancora caldo, un trapano che gira ancora e gli strumenti senza telemetria (movimento semplice) o puramente guidati da eventi (sonda di scansione) sono indeterminati, mai un superato. L'intera esecuzione prende il risultato peggiore (fallito, poi indeterminato, poi superato); i limiti sono in config.json sotto selftest_limits. **La copertura è
parziale**: solo 7 dei 25 strumenti hanno un passo di autotest definito
(saldatore, trapano, laser, stampante 3D, AOI, vuoto, sonda di
scansione) - gli altri 18 strumenti non eseguono alcun controllo quando
si preme questo pulsante.

**Grafici di temperatura live**: sia i pannelli del saldatore che
dell'ugello della stampante 3D mostrano un piccolo grafico a linee
scorrevole accanto alla loro lettura di temperatura live - un semplice
Canvas di Qt Quick, non una nuova dipendenza (matplotlib/
pyqtgraph romperebbero la politica di dipendenza zero di questo
strumento oltre pyserial). Scala asse Y fissa (0 fino al tetto di
setpoint proprio di quello strumento) invece di auto-scala, così il
trend è facile da leggere a colpo d'occhio invece che la scala si
sposti sotto di esso.

**Monitor Bus Grezzo** (aperto dalla sezione Frame CAN Personalizzato):
una finestra separata che mostra ogni frame visto, qualsiasi ID,
indipendente dal pannello strumento attivo - una tabella a scorrimento
live (Tempo/ID/DLC/Dati/Δt), Pausa/Pulisci, e una lettura approssimativa
di carico bus/frequenza dei frame (aggiornata una volta al secondo; la
cifra di carico non modella l'overhead di bit-stuffing, quindi trattala
come una cifra diagnostica approssimativa, non una misurazione
certificata). **Esporta .trc...**/**Esporta .asc...** salvano la
tabella attualmente mostrata come file di traccia semplificato in stile
PEAK PCAN-View / Vector CANalyzer rispettivamente - abbastanza vicino
da essere leggibile dalla maggior parte degli strumenti che si
aspettano quei formati, non garantito byte-identico a ciò che
producono le applicazioni reali. Se `urtc_custom_ids.json` esiste
accanto a questo script (opzionale, non incluso di default -
`{"0x199": "My Sensor"}`), la colonna ID mostra quel nome amichevole
accanto all'ID hex grezzo - utile per chiunque stia testando il
traffico proprio di una scheda di espansione personalizzata senza
bisogno di modificare il codice sorgente di questo strumento.

### Copertura strumenti

Ognuno dei 25 profili ha il proprio pannello, costruito direttamente da
`docs/CANBUS.md`:

| Strumento | Controlli | Telemetria live |
|---|---|---|
| Saldatore | Temperatura di setpoint, accensione/spegnimento; alimentatore stagno direzione + conteggio passi (movimento singolo); interrogazione e azzeramento a 0 della posizione dell'alimentatore | Temperatura reale; posizione alimentatore (stima ad anello aperto) |
| Dispenser Pasta/Liquido, Cacciavite, entrambi i Gripper, SMT Pick & Place, Gripper a vuoto (LG) | Direzione + conteggio passi (movimento singolo) | nessuna (0x120 condiviso, nessuna telemetria per nessuno di questi 7) |
| Prelievo a Vuoto | nessuno | Lettura analogica, pezzo rilevato |
| Trapano | Velocità + direzione | RPM reale, endstop |
| Ispezione AOI | Modalità anello (spento/strobo/continuo) + periodo strobo | Endstop |
| Incisore Laser | Potenza + armato/sicuro del blocco laser (un'uscita del firmware, non un interblocco hardware) | Endstop |
| Stampante 3D | Setpoint ugello, direzione/passi estrusore, potenza ventola strato, potenza ventola hotend | Temperatura hotend, RPM ventola strato, RPM ventola hotend |
| Sonda di Scansione | nessuno | Conteggio eventi impatto + timestamp (`0x095` a massima priorità) |
| Elettromagnete | Casella energizza/rilascia bobina | nessuna |
| Saldatrice a Punti | Durata impulso + Attiva | nessuna (spara solo se il sensore di contatto legge HIGH prima - vedi il proprio `0x1C0` in `docs/CANBUS.md`) |
| Rivestimento Conformale, Inseritore a Pressione | nessuno - pannello solo informativo | nessuna - entrambi gli ID strumento non hanno alcun gestore CAN, il proprio attuatore e sensore vivono sulla scheda madre del robot stesso, vedi `docs/TOOLS.TXT` |
| Sonda Volante | La lettura base è automatica; la lettura avanzata richiede una parola di config ADS1115 grezza (hex) + Avvia Conversione + Leggi Risultato | Lettura base ADC integrato (automatica, `0x243`) |
| Cura UV | Cursore potenza (0-255) + Invia/Spegni | nessuna |
| Aria Calda per Rilavorazione | Temperatura di setpoint, potenza ventola, accensione/spegnimento | Temperatura live (condivide la propria telemetria `0x135` e il grafico live del saldatore - stesso ciclo termico fisico) |
| Attuatore di Crimpatura | Direzione + conteggio passi (movimento singolo, stessa forma degli strumenti di movimento condivisi sopra, ma raggiunge il driver di una scheda di espansione via `0x1F0` invece dello `0x120` integrato) | nessuna |
| Ispezione termica | Avvia Acquisizione, Controlla Stato, Leggi Immagine Termica | Area mappa di calore 32x24 pixel (gradiente blu-rosso), estratta blocco per blocco via CAN su richiesta - non è un feed video live, vedi sezione 6 sotto |
| Jetting Pasta Saldante | Canale PWM + frequenza (Configura), poi ciclo + durata (Attiva Impulso) | nessuna |
| Saldatrice a Ultrasuoni | Durata impulso + Attiva | nessuna (stessa forma della Saldatrice a Punti, ma senza il gate del sensore di contatto) |

**I watchdog di comunicazione sono gestiti per te.** Il saldatore,
l'Aria Calda per Rilavorazione (condivide lo stesso ciclo termico e
watchdog del saldatore), il laser, e l'ugello della stampante 3D hanno
ciascuno un watchdog di 250ms nel firmware; la ventola dello strato ne
ha uno di 1000ms. Spuntare la relativa casella «Attivo» non invia
semplicemente il comando una volta - lo reinvia automaticamente (150ms
per gli strumenti con watchdog 250ms, 400ms per la ventola dello
strato) finché la casella rimane spuntata, allo stesso modo in cui un
vero controller master deve fare. Deselezionarla invia un singolo
frame zero/spento e si ferma. La ventola hotend non ha watchdog (un
rilevatore di stallo invece - vedi `docs/CANBUS.md`), quindi è un
semplice invio singolo.

**Note di comodità (utilità software, non funzioni di sicurezza).**

- **FERMA TUTTE LE USCITE** (in entrambe le finestre, disponibile a connessione stabilita e con i controlli attivi armati) invia tutti i comandi di spegnimento noti - riscaldatori, laser, trapano, lampada UV, ventola di strato, rilascio dell'elettromagnete, motori passo-passo semplici e crimpatrice - qualunque sia lo strumento montato, e ferma ogni refresh. La ventola dell'hotend viene lasciata accesa di proposito, perché l'ugello potrebbe essere ancora caldo. È un comando software inviato sul bus CAN, non un arresto di emergenza: non può agire se il bus, l'adattatore, il PC o la scheda si guastano.
- Gli impulsi di saldatura singoli, l'impulso di pasta e la crimpatura chiedono conferma anche nella finestra classica, come fa sempre il deck Qt Quick.
- Il trapano e la lampada UV vengono rinfrescati come il laser e i riscaldatori. Finché il riscaldatore della stampante 3D è mantenuto, il suo refresh di 150 ms porta 0 passi di estrusore, che il firmware legge come ordine di arresto: un movimento dell'estrusore avviato in quello stato viene annullato entro 150 ms, quindi muovi l'estrusore con il riscaldatore spento finché il firmware non offrirà una modalità che lo lasci in pace.
- La porta e la velocità vengono ricordate per la sessione successiva (`config.json`) e il deck Qt Quick ha un proprio selettore di velocità. Il **rilevamento automatico** prima ascolta soltanto a ogni velocità (su un bus attivo non si trasmette nulla) e interroga a ogni velocità solo quando il bus è completamente silenzioso.
- Il Monitor del bus grezzo può essere limitato ad alcuni ID CAN (**Filtro ID**) e ai frame i cui dati sono cambiati (**Solo variazioni**). Su un bus con più teste utensile (l'estensione multinodo) ogni riga porta il suo nodo (`N03`), `n3 n12` nel filtro tiene solo i frame di quei nodi e un riepilogo sotto la tabella dà i frame al secondo e la quota di bus di ogni nodo.

#### 🔥 Test al banco della fuga termica (firmware URTC 0.3.2+ / 0.3.3+)

**Rileva** ora mostra *perché* una scheda ha bloccato un errore: il byte 4 di
`0x111` (protezione dalla fuga termica: MAXTEMP, HEATING_NO_RISE o
DROPPED_AT_TARGET) compare nello stato della scheda, e un reset causato dal
watchdog hardware (byte 5 di `0x111`) viene registrato nel log. **Contatori
termici** (pannello F-RAM in entrambe le interfacce) legge `0x1AA`/`0x1AB`:
guasti termici totali, ore totali di riscaldatore acceso e ultimo guasto. Le
risposte di firmware più vecchi (`0x111` a 4 byte, nessun `0x1AB`) vengono
mostrate come «non riportato», mai come zero. La procedura passo passo per
verificare la protezione su una scheda reale è in
[`docs/THERMAL_RUNAWAY_BENCH_TEST.md`](docs/THERMAL_RUNAWAY_BENCH_TEST.md).

<!-- urtc-section:heads -->
### Più teste utensile su un bus

Il firmware può far condividere un bus CAN a più teste utensile (l'estensione multinodo). È **disattivata per impostazione predefinita**, e un bus con una sola testa funziona esattamente come prima. La finestra **Teste** trova le teste, elenca ciascuna con indirizzo, utensile e numero di serie, e mostra il suo stato: pronta, selezionata, conflitto di indirizzo, guasto memorizzato, nel suo bootloader o persa. Ne selezioni una, il programma chiede conferma e solo dopo le invia qualcosa; finché sul bus ci sono più teste, un comando viene rifiutato finché una non è selezionata e l'ha confermato. Se la testa selezionata si perde, tutte le teste passano allo stato sicuro (una casella della finestra lo disattiva). Provata solo contro un modello del bus, non con schede. Vedi `docs/MULTINODE.md` in URTC-COMMON.
<!-- /urtc-section:heads -->

<!-- urtc-section:bus_scenarios -->
### Guasti del bus simulato

Un piano o un aggiornamento può essere eseguito contro un bus simulato che si comporta male come uno reale, senza hardware. Uno scenario è un file JSON (`urtc-scenario/1`) che elenca i guasti: frame persi, ripetuti, riordinati, ritardati, persi a raffiche o accorciati, un nodo che resta in silenzio o rifiuta un comando dicendo perché, e una testa in configurazione libera (`0x1F`) che risponde a `0x1A3` e `0x1A2` in modi diversi. Nulla cambia se non lo chiedi: l'opzione è `--scenario FILE` (con la testa simulata del tester o il trasporto mock del flasher), il file viene controllato con rigore e rifiutato se qualcosa non si capisce, e un adattatore reale non ne accetta mai. Lo stesso scenario con lo stesso seed dà gli stessi frame nello stesso ordine, e `bus_scenario.py generate --seed N` scrive scenari di prova che combinano i guasti. L'esecuzione lascia il consueto record di evidenza (`urtc-evidence/1`), che dice che il bus era una simulazione e con quale scenario e seed. Uno scenario può togliere frame, ripeterli o spostarli, ma non può far dire a un nodo che qualcosa ha funzionato. Formato e regole: [Scenari del bus](https://github.com/JuanenRac/URTC-COMMON/blob/main/docs/BUS_SCENARIOS.md).
<!-- /urtc-section:bus_scenarios -->

<!-- urtc-section:evidence_report -->
### Rapporto delle evidenze

I registri di evidenza di una cartella (`urtc-evidence/1`) possono diventare un rapporto da allegare a una compilazione o a un fascicolo di validazione: `python urtc_tester.py --headless report --evidence-dir CARTELLA --out FILE [--format html|pdf] [--language NOME]` (se non indicato, il formato segue l'estensione del file), oppure il pulsante **Rapporto** della finestra Storico, che scrive `evidence_report.html` e `evidence_report.pdf` nella cartella. Il rapporto ha un riepilogo, una riga e una sezione per ogni registro, l'esito del controllo di ciascuno e un segno chiaro che dice se il registro è SIMULATO, una riproduzione di una traccia, di un adattatore reale o non lo dice. Un registro che non supera il controllo compare come NON VALIDO con il motivo e non viene mai omesso; il codice di uscita è 1 se uno non è valido, e il rapporto viene scritto comunque. L'HTML è un solo file senza script né risorse esterne, ogni testo di un registro viene sottoposto a escape, e il PDF lo scrive il programma stesso (testo occidentale con un carattere standard, cinese e giapponese con un sottoinsieme incorporato di Noto Sans CJK con licenza SIL Open Font License 1.1; l'HTML conserva tutti i caratteri). Gli stessi registri danno gli stessi byte. Un'impronta che coincide dimostra che un registro non è stato modificato dopo la scrittura, non chi l'ha scritto, e il segno di adattatore reale significa solo che non è dichiarata alcuna simulazione: nulla di tutto ciò è stato eseguito su una scheda reale. Il tester può anche firmare con una chiave Ed25519 dell'utente il registro di evidenza che scrive (disattivato per impostazione predefinita: `"sign_evidence": true` in `config.json`, oppure `--sign-evidence` per un'esecuzione); il rapporto mostra allora, per ogni registro, se la firma corrisponde e, con `--public-key`, se è stata fatta dalla chiave di cui ti fidi. Una firma dimostra che chi possiede la chiave ha scritto il registro e che non è stato modificato dopo; non dice chi sia quella persona. L'interruttore si può attivare anche nel pannello (una casella nel suo menu), e le chiavi di cui ti fidi si possono elencare per alias in `trusted_keys` di `config.json` (solo chiavi pubbliche): lo storico, la sua finestra e il rapporto dicono allora «Firmato da <alias>» o «Firma valida, chiave sconosciuta». Dettagli: [Registri di evidenza](https://github.com/JuanenRac/URTC-COMMON/blob/main/docs/EVIDENCE.md).
<!-- /urtc-section:evidence_report -->

## 🔒 Sicurezza e protezione

| Rischio | Difesa |
|---|---|
| Un ordine inviato a una scheda che non è l'utensile mostrato dalla finestra | Il pannello di un utensile viene mostrato solo per l'utensile che la scheda stessa ha dichiarato, e ogni comando è subordinato a una corrispondenza di identità |
| Trasmettere senza volerlo | La finestra parte in modalità solo ascolto: non può trasmettere finché i controlli attivi non vengono armati deliberatamente, e ogni azione che agisce sulla scheda chiede prima una conferma nella finestra |
| Danneggiare la scheda | Il tester non tocca mai la flash: tutto ciò che fa è un comando in esecuzione o una lettura di telemetria verso l'applicazione in funzione |
| Un registro che qualcuno potrebbe alterare | L'esportazione della sessione è uno zip con il registro, un manifesto che lo indica con il suo SHA-256 e la diagnostica del sistema |

Niente di tutto questo è stato provato su una scheda reale e niente è una funzione di sicurezza certificata; vedi i limiti più sotto.

## 🔌 Interfacce

Come il flasher: un registro di sessione con marca temporale viene
scritto automaticamente in `logs/` (sicuro da
eliminare), ed **Esporta Pacchetto Debug** salva uno `.zip` con il
registro attuale a schermo più diagnostica di base del sistema (SO,
versione Python, trasporto/porta/velocità del bus attuale, strumento rilevato)
per consegnare a chi sta facendo debug di un problema di testa
strumento.

### 🤖 Senza finestra: piani di prova

`python urtc_tester.py --headless COMANDO` esegue il tester senza finestra, per una linea di produzione, uno script di banco o un lavoro di CI: `info` (chi risponde: utensile, firmware, stato rapido), `selftest`, `run-plan FILE` e `validate-plan FILE`. Un piano è un breve file JSON di passi nella cartella `plans/` (attendere un utensile, nessun guasto, una versione minima del firmware, l'autotest, un frame il cui valore sta in un intervallo, un'attesa, una domanda alla persona al banco). Il comando scrive un registro di ogni frame e un record di risultato che nomina il registro tramite il suo SHA-256, lo stesso record del pannello. Un piano invia solo interrogazioni a meno che dica `"actuation": true` e l'operatore aggiunga `--allow-actuation`; i frame di aggiornamento, cancellazione e impostazione memorizzata (`0x7F0`-`0x7FF`, il collegamento slave, gli identificatori `SET_`) non vengono mai inviati (ciò che cambia la scheda in altro modo viene prima chiesto, vedi sotto), un comando che il firmware abbandona se non viene rinfrescato (un riscaldatore, un trapano, un laser) può essere ripetuto mentre il piano attende (`keepalive_ms`), e dopo un piano che ha comandato qualcosa tutte le uscite vengono spente di nuovo. `--transport simulate` riproduce una testa utensile simulata e `--transport replay --port FILE` una traccia `.trc` o `.asc` registrata, così un piano si può provare senza scheda. Codice di uscita: 0 superato, 1 una verifica è fallita, 2 il piano o gli argomenti sono errati, 3 la prova non ha potuto essere eseguita, 4 nulla è fallito ma le prove non bastano per decidere (indeterminato). Il testo stampato è in inglese, come la riga di comando del flasher. Dettagli in [`docs/HEADLESS.md`](docs/HEADLESS.md). Nulla di tutto ciò è stato eseguito su una scheda reale.

`image-info FILE` (anche senza finestra) legge l'intestazione che un'immagine firmware porta al suo interno: l'hardware a cui è destinata, la sua versione, la sua lunghezza e il suo CRC-32. Dice se il file è accettato, accettato con un avviso (un'immagine precedente senza intestazione) o rifiutato (un'intestazione che non regge, un file `.urimg` timbrato, un'altra scheda con `--hardware main|slave`), e `--policy accept|warn|require` è l'interruttore di compatibilità per un'immagine senza intestazione. Non apre alcun bus.

**Piani nella finestra (nuovo, verificato solo con test e la testa simulata):** la sezione PIANI DI TEST, in fondo alla colonna di destra del deck, elenca i piani di `plans/`, esegue quello scelto sulla scheda collegata con lo stesso motore (non in modalità solo ascolto e solo finché nient'altro legge il bus), mostra ogni passo appena termina, pone in una finestra di dialogo le domande di un passo di conferma e salva il log e il record del risultato. Un piano che comanda uscite chiede prima una conferma e alla fine tutte le uscite vengono spente; Annulla lo ferma dopo il passo in corso.

**Cerca aggiornamenti.** Il pulsante «Cerca aggiornamenti» interroga GitHub una volta sull'ultima release e propone il download solo se contiene un pacchetto per questo sistema più recente della versione installata. Il pacchetto è accettato solo se SHA-256 e firma Ed25519 (la chiave delle release, fissata nel programma) sono validi; viene installato solo dopo la tua conferma, mai finché un'uscita è attiva, e la versione precedente è conservata per tornare indietro (e ripristinata da sola se la nuova non si avvia). Nulla viene mai controllato o installato da solo: il controllo all'avvio è un'opzione, spenta per impostazione predefinita, e la conferma si disattiva solo nella stessa finestra dopo un avviso.

**Riproduci una traccia registrata.** «Apri traccia» carica una traccia `.trc` o `.asc` (quelle che esporta il monitor del bus, o di PCAN-View e CANalyzer) e ne riproduce i frame ricevuti in un elenco proprio, marcati REPLAY, da 0,25x a 10x, con pausa, stop e ripetizione; un silenzio di oltre due secondi viene accorciato. Una riproduzione non trasmette mai, non risponde mai a una richiesta, non si mescola mai con il monitor del bus né con la sua esportazione, e non parte finché una scheda è collegata (si mette in pausa da sola se ne colleghi una). Un file oltre 50 MB o senza frame ricevuti viene rifiutato e lo dice.

**Visualizzatore della scatola nera.** La registrazione letta dalla scheda, e ogni registrazione salvata prima (`.json` o `.csv` scritti da questo programma, aperti con «Apri una registrazione salvata», senza scheda), viene disegnata come temperatura misurata e setpoint nel tempo, con un segno dove il flag di errore è stato alzato per la prima volta, ed elencata campione per campione con i flag in parole. Ogni campo deve essere un intero nell'intervallo e una registrazione ha al massimo 67 campioni; un file che non è una registrazione viene rifiutato con il motivo e il disegno precedente resta.

**Senza hardware:** una scheda virtuale fa le veci dell'adattatore e della scheda. Avvia `python -m urtc_can.virtual_board` e passa il suo URL seriale come porta (`--transport serial --port socket://127.0.0.1:7777`); la scheda risponde alla richiesta di versione e allo stato rapido come un'applicazione, così `info` e i piani di sole richieste girano da capo a fondo senza nulla collegato. È un modello scritto dalla descrizione del protocollo, non una testa utensile: l'autotest di un utensile segnala ciò che non riesce a leggere.

- **Storico delle operazioni.** Il pulsante **Storico**, accanto a Guida, apre i record di evidenza (`urtc-evidence/1`) che URTC-TESTER ha scritto nella sua cartella dei log. Ogni riga mostra il tipo, il risultato, lo strumento, la scheda e le versioni, dal più recente; un record modificato dopo la scrittura, un file che non è JSON o un record di un altro formato viene mostrato come non valido, con ciò che non va. L'elenco si può filtrare per risultato e per testo o ridurre ai record che falliscono; rilegge la cartella a ogni apertura, mostra al massimo 500 righe (e indica quante sono) e non modifica nulla sul disco. È la stessa finestra in URTC-FLASHER, URTC-TESTER e URTC-UPDATER, condivisa da URTC-COMMON, nelle otto lingue. Da riga di comando, `python urtc_tester.py --headless history [FOLDER] [--json]` elenca i record di una cartella, controlla ciascuno e termina con stato 1 se uno non è valido; non apre alcun bus.

- **File di identificatori personalizzati.** `urtc_custom_ids.json` deve contenere un oggetto JSON (`{"0x199": "Il mio sensore"}`); un file con un elenco, o con qualsiasi altro contenuto non valido, viene ignorato con un avviso e il programma parte con i nomi integrati.

- **Righe del piano di test e banco del rack.** Ogni messaggio che un passo di un piano di test dà (nessuna risposta, utensile sbagliato, firmware troppo vecchio, valore fuori intervallo, conferma dell'operatore...) compare nella lingua della finestra; il log, il record del risultato e la riga di comando mantengono il testo inglese. Il banco simulato del rack risponde a ogni ordine con il suo frame di risposta (una conferma, o un rifiuto con il motivo: lunghezza errata, nessun utensile nello slot, temperatura sopra il limite, utensile non valido, nessun riscaldatore, trattenuto perché troppo presto, comando sconosciuto), lo rilegge e dice il motivo nella lingua della finestra; un secondo ordine per un utensile prima dell'intervallo minimo viene trattenuto come fa il firmware.

**I suoi dati tra un aggiornamento e l'altro:** una copia installata dall'aggiornamento del programma tiene le impostazioni, i suoi identificatori, i log e i piani di prova in una cartella `data` accanto alle sue versioni, quindi un aggiornamento non li lascia indietro. Una copia eseguita da una cartella estratta li tiene accanto al programma.

**L'elettromagnete:** finché tiene qualcosa, disconnettersi, cambiare profilo utensile o chiudere la finestra chiede conferma prima di rilasciarlo.

## 🚀 Avvio rapido

Stesso schema del flasher:

```
pip install -r requirements.txt
python urtc_tester.py          # Windows
python3 urtc_tester.py         # Linux
```

### Console visiva di controllo

La console di comando **Qt Quick** è ora quella predefinita:
~~~
python urtc_tester.py
~~~
Usa i trasporti SLCAN/SocketCAN e si avvia in sola
lettura, quindi non può trasmettere finché non vengono armati deliberatamente i
controlli attivi. Ognuno dei comandi dei 25 profili di strumento ha qui una
copertura reale e confermata (movimento, trapano, AOI, elettromagnete, impulso
di saldatura a punti/ultrasonica, getto di pasta, flying probe, ispezione
termica, i 5 attuatori con watchdog-keepalive, telemetria di vuoto/scan-probe),
tutti soggetti allo stesso controllo: una corrispondenza di identità, una
modalità attiva armata esplicitamente e una conferma dell'utente in QML prima
di trasmettere qualsiasi cosa. Nulla di tutto ciò è stato ancora verificato con una scheda reale - vedi i «limiti noti» più sotto.

La console mostra anche i **valori in tempo reale** dello strumento rilevato (temperatura con grafico scorrevole ed esportazione CSV, giri, finecorsa; si limitano ad ascoltare, quindi funzionano in sola ascolto e accanto a un'uscita attiva), esegue l'**autotest**, avvisa nell'intestazione quando il **controllo di salute del bus** (una richiesta dello strumento attivo ogni 3 secondi finché nient'altro usa il bus) rileva un problema, e ha una finestra **Informazioni su URTC Tester** con il Readme, la Licenza e la pagina GitHub, accanto a **Salva registri...**.

L'intestazione della finestra Qt Quick ha un selettore della lingua; la scelta viene salvata e vale dal prossimo avvio. Interroga inoltre la posizione dell'alimentatore di filo del saldatore e la azzera (stima ad anello aperto; l'azzeramento chiede conferma). La sonda di identità mostra anche il numero di patch del firmware quando la scheda lo invia (firmware URTC 0.3.5 e successivi); un firmware più vecchio mostra solo maggiore.minore.

Il flusso di diagnostica CAN dal vivo esistente usa ora una superficie di controllo blu notte/ciano: intestazione di prodotto, scheda di connessione ad alto contrasto, schede degli strumenti leggibili, registro di sessione scuro e progresso visibile. Questa modifica visiva e di accessibilità non altera il monitoraggio passivo né il routing dei comandi, e nulla di tutto ciò è stato provato su una scheda reale.

### Intestazione e strumenti

- **Intestazione** - lo stato della connessione, l'avviso di salute del bus, il selettore della lingua (la scelta viene salvata e si applica al prossimo avvio) e la versione.
- **Salva registri...** e **ESPORTA SESSIONE (LOG CON HASH)** - il log a schermo come testo semplice, oppure uno zip con il log, un manifesto che lo identifica con il suo SHA-256 e la diagnostica di sistema (vedi «Registri e pacchetti di debug» più sotto).
- **Informazioni su URTC Tester** - versione e autore, con i pulsanti per **Readme** (nella lingua dell'interfaccia se esiste una traduzione), **Licenza** e la pagina **GitHub di URTC** del progetto.

### Struttura dei file

Questo strumento è organizzato in moduli per responsabilità, puramente per leggibilità - non c'è alcuna differenza funzionale tra averli come file separati o come uno grande. Vedi la sezione «📂 Struttura del repository» verso la fine di questo documento per il dettaglio completo file per file.

**Identificatori pericolosi in un piano**: un passo di un piano che scrive un identificatore che cambia ciò che la scheda è e che il piano non rifiuta già (azzerare l'errore) chiede prima all'operatore. `"plan_dangerous_ids"` in `config.json` sceglie `"confirm"` (predefinito), `"allow"` (inviarlo come prima) o `"refuse"` (non inviarlo mai); qualsiasi altra parola vale `"refuse"`, e il pannello Qt Quick ha un elenco a discesa per questo sotto la casella della firma. Le impostazioni PID (`0x1B9`) e i frame `0x7E9`-`0x7EF` del bootloader non vengono mai inviati da un piano.

**Comandi ripetuti**: un comando che il firmware scarta se non viene rinfrescato (un riscaldatore, un trapano, un laser, una ventola) viene ripetuto ogni 150 ms per impostazione predefinita, o al periodo del proprio strumento. `"keepalive"` in `config.json` lo cambia: `"interval_ms"` (un intero da 20 a 200) fissa un periodo per tutti, e `"single_io_thread": true` li ripete tutti da un thread condiviso, un frame alla volta, invece di un thread ciascuno (disattivato per impostazione predefinita). Un valore fuori da questi limiti mantiene il predefinito.

**Aumentare un utensile acceso**: un utensile il cui comando si ripete (un riscaldatore, un trapano, il laser) prende il valore confermato all'accensione. Aumentarlo di oltre il 20 % rispetto a quel valore richiede una nuova conferma (diminuire non la chiede mai, e un trascinamento a piccoli passi non permette di superare il limite). `"power_guard"` in `config.json` lo cambia: `"rise_percent"` (un intero da 0 a 500) imposta la percentuale e `"enabled": false` disattiva la domanda (attiva per impostazione predefinita). Un valore fuori da questi limiti mantiene il valore predefinito.

**Un bus che mescola le velocità**: una testa a una velocità diversa da quella del bus non si sente, quindi non può dichiarare la propria velocità; il tester riconosce il bus dai suoi sintomi e mostra un avviso: i contatori di errore o un bus-off delle teste che si sentono (frame di salute `0x1B8`), una ricerca a tutte le velocità che non trova nessuno, o una testa nota per essere fatta per 500 kbit/s. `"bus_health"` in `config.json` imposta le soglie: `"tec_warn"`, `"rec_warn"` e `"bus_off_warn"` (interi da 1 a 255; 96, 96 e 1 per impostazione predefinita) e `"legacy_heads"` (i nomi o i numeri di serie delle teste fatte per 500 kbit/s). Un valore fuori dai limiti mantiene il valore predefinito. Provato con bus simulati; nulla è stato eseguito su un bus reale.

**Lingua**: inglese di default. Si cambia con il selettore della lingua nell'intestazione della finestra - cambia l'interfaccia (etichette, pulsanti, dialoghi, e messaggi di registro) a una qualsiasi delle 8 lingue disponibili, salva immediatamente in `config.json` accanto a
questo strumento, applicato al prossimo avvio. Le traduzioni vivono in
file di testo semplice sotto `language/` (`english.lng`, `spanish.lng`,
`italian.lng`, `french.lng`, `german.lng`, `chinese.lng`,
`japanese.lng`, `portuguese.lng`) come semplici coppie `CHIAVE=Valore`, una per riga - le righe che iniziano con `#` e le righe
vuote vengono ignorate, e un `\n` letterale dentro un valore diventa un
vero a capo (usato dalla manciata di messaggi di dialogo multi-riga).
Generati dal catalogo di URTC-COMMON (una traduzione si corregge lì e i file vengono riscritti, mai modificati a mano), o come punto di partenza per un'altra lingua (aggiungi
`language/<nome>.lng`, aggiungi `("<nome>", "Nome nativo")` a
`AVAILABLE_LANGUAGES` vicino all'inizio di `tester_config.py`, e imposta
`"language": "<nome>"` in `config.json`). Una chiave mancante da un file
di lingua ricade nel mostrare il nome della chiave stessa invece di
andare in crash, e un file di lingua mancante o illeggibile (modifica
errata, nome file sbagliato) ricade sull'inglese per l'intera interfaccia
- in entrambi i casi lo strumento resta usabile mentre si risolve il
disallineamento.

**Configurazione SLCAN/SocketCAN su Linux** (reflash dell'adattatore,
permessi seriali, attivazione con `ip link`) è esattamente uguale alla
sezione 1 del flasher - vedi il
[README di URTC Flasher](https://github.com/JuanenRac/URTC-FLASHER)
sezioni 1 e 2 invece di duplicarlo qui.

<!-- urtc-section:compatibility -->
### Requisiti e compatibilità

Quali versioni dei programmi URTC funzionano insieme, e quale versione del protocollo parla ciascuna, è elencato nella tabella di compatibilità generata da URTC-COMMON: [docs/COMPATIBILITY.md](https://github.com/JuanenRac/URTC/blob/main/docs/COMPATIBILITY.md). Le note di una versione dei repository che includono `tools/changelog_section.py` (il firmware, il flasher, il tester e l'updater) sono la sezione del CHANGELOG di quella versione seguita da questa tabella: `python tools/changelog_section.py VERSION --compat`.
<!-- /urtc-section:compatibility -->

## 🧪 Test

La suite ha 1491 test (`python -m pytest -q`; con Qt su una macchina senza schermo, `QT_QPA_PLATFORM=offscreen`; quelli che richiedono PySide6 vengono saltati senza): i codificatori e decodificatori dei payload CAN di ogni famiglia di utensili, i trasporti SLCAN e SocketCAN contro finti, la sonda di identità, l'autotest, i reinvii di sorveglianza, il controllo di salute del bus, i piani di test e la modalità senza finestra, l'esportazione della sessione con il suo hash, i file di lingua e i pannelli Qt Quick. Quattro script nella radice (`verify_qt_*.py`) pilotano i pannelli Qt Quick end-to-end con un vero ciclo di eventi Qt. La CI esegue anche `ruff check`, `python -m mypy` e `tools/ci_validate.py`. Niente di tutto questo è girato contro una scheda reale.

### Operatività e strumenti

* **Primo avvio di un programma aggiornato:** Il launcher (`urtc_can/launcher.py`) esegue la versione a cui punta `current.txt` e torna da solo alla precedente se il primo avvio fallisce (termina con un errore prima che il programma segnali `mark_started`). Se `URTC_UPDATE_FIRST_START_MIN_S` è impostata a un numero di secondi maggiore di zero, è considerato fallito anche un primo avvio che termina con codice 0 prima di quel tempo; non definita, a 0 o negativa non cambia nulla, quindi un programma da riga di comando che termina presto di proposito non è toccato.

## 🏗️ Compilazione e rilascio

Oppure compila un binario standalone: `build_exe.bat` su Windows,
`./build_exe.sh` su Linux. Entrambi puliscono prima `build/`/`dist/` e
impacchettano `assets/` (il banner e l'icona) nell'eseguibile - vedi
[docs/BUILD_AND_RUN.md](docs/BUILD_AND_RUN.md) per il percorso di
validazione senza incremento di versione (`build-test.bat`/
`build-test.sh`) su cui si basano questi script di pacchettizzazione, e
il README stesso del flasher per il ragionamento completo dietro gli
script di pacchettizzazione stessi, poiché si applica identicamente qui.

**Versione:** `TESTER_VERSION` (in `tester_config.py`, mostrata nella barra del titolo, nella finestra Informazioni, nei registri di sessione e nei pacchetti di debug) segue `MAJOR.MINOR.PATCH` e viene alzata solo dal passo esplicito `python bump.py`. Eseguire dal sorgente (`python urtc_tester.py`) e compilare (`build_exe.bat` / `build_exe.sh`) non la toccano mai. Vedi `CHANGELOG.md` per la cronologia delle versioni.

## 📂 Struttura del repository

<p align="center">
  <img src="images/repository-structure.svg" alt="Struttura del repository URTC-TESTER" width="100%">
</p>

<details>
<summary>Versione testuale dell'albero</summary>

```text
URTC-TESTER/
├── urtc_tester.py                                     punto di ingresso
├── qt_tester.py                                       il pannello Qt Quick
├── qt_tool_panel.py                                   il pannello di uno strumento disegnato dal profilo
├── tester_*.py                                        trasporti, monitor, autotest, piani, telemetria
├── advanced_protocol.py                               codificatori puri di payload CAN
├── verify_qt_*.py                                     controlli end-to-end dei pannelli Qt
├── urtc_can/                                          protocollo, trasporti e aggiornamenti (copia)
├── urtc_ui/                                           aiuti per l'interfaccia (copia)
├── tests/                                             un file di test per area
├── plans/                                             piani di test di esempio (JSON)
├── language/                                          gli otto file di lingua .lng
├── assets/                                            QML, banner e icona
├── docs/                                              architettura, compilazione ed esecuzione
├── logs/                                              registri di sessione (fuori da Git)
├── tools/                                             controllo di compilazione e strumenti condivisi
├── images/                                            banner e immagini di questo README
├── .github/                                           workflow di CI e modelli per issue e pull request
├── test.sh test.bat                                   eseguono i test
├── run.sh run.bat                                     avviano il programma
├── build-test.sh build-test.bat                       script di compilazione e test che non cambiano nulla nel repository
├── urtc.project.json                                  manifesto: versione, ruolo, maturità e comando di compilazione
├── CHANGELOG.md                                       che cosa è cambiato in ogni versione
├── SECURITY.md SUPPORT.md LICENSE                     politica di sicurezza, supporto e licenza
├── CONTRIBUTING.md CODE_OF_CONDUCT.md                 come contribuire e codice di condotta
├── .gitattributes .gitignore                          impostazioni di Git
├── build_exe.sh build_exe.bat                         programma autonomo (PyInstaller)
├── bump.py bump_version.py bump_manifest_version.py   script che alzano la versione
├── requirements*.txt requirements*.lock               dipendenze, con i loro blocchi
├── mypy.ini ruff.toml .coveragerc                     impostazioni di tipi, lint e copertura
├── urtc_i18n.lock.json                                blocco dei file di lingua generati
└── NOTICE LICENSE.md                                  avviso di copyright e licenza della documentazione
```

</details>

L'elenco annotato di ogni file sorgente, una riga per file, è in [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md).

## 🗺️ Roadmap e limiti noti

Il contratto di evidenza di questo strumento - cosa conta come
pass/fail/unknown, perché l'assenza di evidenza è sempre unknown e mai
pass, e perché di per sé non concede alcuna autorità di flashing del
firmware - è documentato in
[docs/INTEGRATION_CONTRACT.md](docs/INTEGRATION_CONTRACT.md).

- **Non testato contro hardware reale.** Ogni pezzo qui - il layer di
  trasporto, la gestione ID CAN/layout byte, la temporizzazione
  keepalive del watchdog - è stato controllato in isolamento (frame
  simulati, un sottoprocesso reale per la temporizzazione dove
  rilevante) ma l'ambiente che ha costruito questo non ha accesso USB.
  Tratta una prima sessione reale con la stessa cautela che il README
  stesso del flasher richiede.
- **Un pannello strumento alla volta, per design**, non una limitazione
  attuale da rimuovere più avanti - vedi l'introduzione sopra per il
  motivo.
- **I colori LED globali sono un override diretto**, non una rilettura
  live - non c'è telemetria di cosa stanno effettivamente mostrando in
  questo momento i LED di stato/anello, solo cosa è stato comandato
  l'ultima volta.
- **L'immagine termica propria dell'Ispezione termica è basata su
  estrazione, non un feed live.** Leggere un frame completo significa
  richiedere tutti i 48 blocchi sequenzialmente via CAN (caso peggiore,
  la risoluzione propria di MLX90640/MLX90642) - questo può richiedere
  alcuni secondi, e non esiste una modalità di invio in streaming nel
  protocollo CAN proprio di questo strumento per renderlo più veloce.
  Prima va avviata un'acquisizione; Leggi Immagine Termica attende poi fino a due secondi che il sensore segnali di essere pronto e, se non lo fa, non legge nulla, perché il firmware non risponde alle richieste di blocco prima di quel momento. Si chiede prima quale sensore è installato (48 blocchi per MLX90640/MLX90642, 12 per MLX90641), e un blocco perso lascia i suoi pixel vuoti invece di spostare il resto dell'immagine.
- **Esegui Autotest copre solo 7 dei 25 strumenti** (saldatore,
  trapano, laser, stampante 3D, AOI, vuoto, sonda di scansione) - vedi
  «Come funziona» sopra per la spiegazione completa. Gli altri 18
  strumenti non ricevono alcun controllo automatico da quel pulsante;
  verificarli significa comunque osservare come l'hardware reale
  risponde ai controlli del proprio pannello.

## 🌍 Lingue

Il README e i testi esistono in inglese, spagnolo, francese, italiano, tedesco, cinese, giapponese e portoghese europeo.

## 🔗 Progetti correlati

URTC è fatto di repository indipendenti, ciascuno con la propria versione, i propri test e il proprio README. Ecco la famiglia, per gruppi:

* **URTC Tool Platform:**
  * [URTC](https://github.com/JuanenRac/URTC) - firmware della scheda della testa utensile (25 profili utensile, bootloader CAN) e riferimento del protocollo CAN.
  * [URTC-COMMON](https://github.com/JuanenRac/URTC-COMMON) - il protocollo CAN scritto una sola volta come dati (specifica, tabelle generate, vettori di conformità) e il codice condiviso dai programmi.
  * [URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER) - strumento desktop che aggiorna il firmware della scheda via CAN o via SWD/JTAG.
  * [URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY) - gateway davanti al bus CAN: lascia passare solo gli identificatori di un elenco, ne limita la frequenza e chiede una chiave di sessione.
  * [URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK) - logica C indipendente dall'hardware e protocollo di comandi per un portautensili con preriscaldamento e tracciamento del ciclo di vita.
  * **URTC-TESTER** (questo repository) - tester desktop del bus CAN in tempo reale che mostra i comandi e la telemetria del profilo utensile segnalato da una scheda.
  * [URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL) - protocollo di frame del sensore in C e un companion Python termico/RGB per una testa utensile di ispezione.
  * [URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO) - app per browser che programma e collauda la scheda via Web Serial e SLCAN, senza installare nulla.
* **Ecosystem Operations:**
  * [URTC-DEVTOOLS](https://github.com/JuanenRac/URTC-DEVTOOLS) - gli strumenti di repository condivisi della famiglia come un insieme versionato, con un file di lock che distingue una copia modificata da una rimasta indietro.
  * [URTC-DOCS](https://github.com/JuanenRac/URTC-DOCS) - architettura, interfacce, base di sicurezza e catalogo generato dell'ecosistema, più gli strumenti che confrontano tutti i repository.
  * [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER) - strumento desktop che rileva, installa e aggiorna i repository della famiglia URTC, un'azione esplicita alla volta.

**Progetti fratelli (indipendenti, con la stessa base e gli stessi strumenti):**

* **[HYDRA-UMC-DOCS](https://github.com/JuanenRac/HYDRA-UMC-DOCS)** - progetto fratello: il centro di documentazione di HYDRA-UMC, un ecosistema indipendente che condivide base e strumenti con questo
* **[ARMOR-DOCS](https://github.com/JuanenRac/ARMOR-DOCS)** - progetto fratello: il centro di documentazione di A.R.M.O.R., l'ecosistema di sicurezza, anch'esso indipendente e sulla stessa base
* **[JuanenRac](https://github.com/JuanenRac/JuanenRac)** - il profilo e il pannello di stato di tutti gli ecosistemi

## 📚 Documentazione

- **[docs/WINDOW_GUIDE.md](docs/WINDOW_GUIDE.md)** — una guida alla finestra con immagini: la finestra principale, la guida e la finestra di aggiornamento.
- **[CONTRIBUTING.md](CONTRIBUTING.md)** — stack tecnologico e linee guida di codifica per una pull request.
- **[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)** — gli standard di comportamento attesi in questa comunità.
- **[SECURITY.md](SECURITY.md)** — come segnalare una vulnerabilità, e le reali aree di attenzione sulla sicurezza di questo progetto.
- **[SUPPORT.md](SUPPORT.md)** — dove porre domande e segnalare bug.
- **[LICENSE.md](LICENSE.md)** — la licenza propria di questo progetto.

## 🤝 Contribuire e comunità

* Prima di una pull request esegui `URTC_CI=1 python tools/ci_validate.py`: deve passare. Vedi [CONTRIBUTING.md](CONTRIBUTING.md) e il [codice di condotta](CODE_OF_CONDUCT.md).
* Il README esiste in otto lingue: una modifica del testo si fa in tutti e otto i file, e le sezioni condivise con altri repository le scrive `tools/readme_sections.py` di URTC-COMMON.
* Una modifica al protocollo CAN parte da URTC-COMMON (`spec/can_protocol.json`) e arriva in questo repository tramite la copia verificata.
* Non descrivere come funzionante su una scheda ciò che è stato solo compilato.
* Segnala una vulnerabilità in privato: [SECURITY.md](SECURITY.md). Domande, idee e segnalazioni: electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTORE

**JuanenRac** (Electro Hobby 3D)
📧 electrohobby3d@gmail.com
📺 [youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## 📜 LICENZA

Licenza: **GPL-3.0-or-later** per il codice sorgente, **CC BY-SA 4.0** per questa
documentazione - vedi `LICENSE` in questo repository, o la sezione
«Licenza e avvisi di copyright» alla fine di questo documento.

URTC Tester è (c) 2026 JuanenRac (Electro Hobby 3D). Questo avviso deve
essere incluso in qualsiasi distribuzione di questo progetto o lavoro
derivato.

Questo progetto consiste di codice sorgente e propria documentazione,
resi disponibili sotto licenze diverse - ciascuna adatta a ciò che
effettivamente copre:

1. Il codice sorgente (`urtc_tester.py` e ogni modulo `tester_*.py`) e
   qualsiasi binario compilato a partire da esso tramite
   `build_exe.bat`/`build_exe.sh` sono disponibili sotto la
   **GNU General Public License v3.0 or later (GPL-3.0-or-later)**. Testo completo su
   https://www.gnu.org/licenses/gpl-3.0.html.

2. La documentazione (questo README e le proprie traduzioni -
   `README_spa.md`, `README_ita.md`, `README_fra.md`, `README_deu.md`,
   `README_zho.md`, `README_jpn.md`, `README_por.md` e le guide in `docs/`)
   è disponibile sotto **Creative Commons Attribution-ShareAlike 4.0
   International (CC BY-SA 4.0)**. Testo completo su
   https://creativecommons.org/licenses/by-sa/4.0/.

Questo strumento è il compagno diagnostico live del bus CAN del
progetto [URTC (Universal Robot Tool Controller)](https://github.com/JuanenRac/URTC)
- vedi il repository proprio di quel progetto per il firmware della
scheda, i design hardware, e la documentazione completa del protocollo
che questo strumento esercita. Il firmware proprio di URTC è GPL-3.0-or-later e
i suoi design hardware sono CERN-OHL-S v2; la licenza propria di questo
strumento qui non si estende a quel progetto separato, e viceversa.
Esiste anche un'alternativa basata sul web che copre ambiti simili su
[URTC Web Studio](https://github.com/JuanenRac/URTC-WEB-STUDIO).

Se costruisci su questo progetto, tieni presente la separazione delle
licenze: le modifiche al codice dovrebbero rimanere GPL-3.0-or-later, i derivati
della documentazione dovrebbero rimanere CC BY-SA - ciascuno con
attribuzione a questo progetto e al suo autore.
