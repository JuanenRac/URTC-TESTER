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
  🇫🇷 <b>Français</b> |
  <a href="README_ita.md">🇮🇹 Italiano</a> |
  <a href="README_deu.md">🇩🇪 Deutsch</a> |
  <a href="README_zho.md">🇨🇳 简体中文</a> |
  <a href="README_jpn.md">🇯🇵 日本語</a> |
  <a href="README_por.md">🇵🇹 Português</a>
</p>

### Un tester de bus CAN en direct pour la carte URTC : il n'affiche que les commandes et la télémétrie de la tête d'outil branchée

<p align="center">
  <img src="https://img.shields.io/badge/License-GPL%203.0--or--later-blue.svg" alt="GPL 3.0 or later">
  <img src="https://img.shields.io/badge/Langage-Python-3776AB.svg" alt="Python">
  <img src="https://img.shields.io/badge/UI-Qt%20Quick-38d4e6.svg" alt="Qt Quick">
  <img src="https://img.shields.io/badge/Tests-1491-2ea44f.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Protocole-CAN-yellow.svg" alt="CAN">
</p>

---

**Point d'honnêteté : ce qui fonctionne réellement aujourd'hui :** les encodeurs de charge utile CAN pour les familles de contrôle migrées vers Qt Quick (`advanced_protocol.py`) sont réels et couverts par les tests de `tests/` (`python -m pytest -q`). La propre CI de ce dépôt (`.github/workflows/ci.yml`) les exécute aussi, avec `ruff check`, `python -m mypy`, `tools/ci_validate.py`, une compilation de syntaxe de chaque fichier `.py` et les quatre scripts `verify_qt_*.py`, donc une régression là fait échouer la compilation. Les quatre scripts `verify_qt_*.py` à la racine du dépôt (`verify_qt_custom_frame.py`, `verify_qt_telemetry_watch.py`, `verify_qt_utility_panels.py`, `verify_qt_selftest.py`) sont de vraies vérifications de bout en bout, délibérément en dehors de `tests/`, contre un faux transport avec une vraie livraison de signaux entre threads - les quatre passent avec `QT_QPA_PLATFORM=offscreen python verify_qt_*.py`, que la CI exécute aussi. C'est le plafond honnête de ce qui est vérifié automatiquement : la couche de transport, la gestion ID/disposition des octets CAN, et la logique du pont Qt Quick sont réelles et exercées contre des trames simulées, pas du vrai matériel - comme le disent déjà les « limites connues » ci-dessous, ceci a été construit sans accès USB, donc rien ici n'a encore été vérifié contre une vraie carte. `qt_tester.py` et `assets/qml/TesterDeck.qml` sont l'implémentation réelle et substantielle (des milliers de lignes combinées), exercée par les tests avec des cartes simulées et par les scripts de vérification, jamais par une vraie carte.

---

> **État de la sûreté et de la cybersécurité :** cet écosystème n'est pas un système de sécurité certifié et aucune carte URTC assemblée n'existe encore. Le bootloader principal contrôle les images de firmware par CRC32 et un enregistrement Ed25519 face à une table de clés publiques, et ne garde aucun secret ; les versions officielles sont signées avec la clé de signature d'images des versions, tandis que les builds de banc font confiance à une clé publique de développement (`signing_key_kind: dev`), si bien que n'importe qui peut produire une image acceptée par un bootloader de banc ; rien n'a été transmis à une carte réelle. Lisez la [base de sécurité](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/SECURITY_BASELINE.md) et le [modèle de menaces](https://github.com/JuanenRac/URTC-DOCS/blob/main/docs/THREAT_MODEL.md) avant de vous fier à une affirmation de ce dépôt quant à la sécurité d'une personne.

## 📋 En un coup d'œil

| | |
|---|---|
| Version | `0.6.8` |
| Maturité | Fonctionnel |
| Tests | 1491 (`python -m pytest -q`) |
| Technologie | Python / PySide6 / Qt Quick / live CAN bus diagnostics |
| Cible | Le PC de la personne qui l'utilise |
| Sur matériel réel | Simulé seulement : testé avec des émulateurs, des doubles de test ou des simulateurs ; aucune exécution sur du matériel réel n'est consignée pour cette version |

**Aller à :** [Présentation](#-présentation) · [Architecture](#-architecture) · [Fonctionnalités](#-fonctionnalités) · [Sécurité](#-sécurité-et-protection) · [Interfaces](#-interfaces) · [Démarrage rapide](#-démarrage-rapide) · [Tests](#-tests) · [Structure](#-structure-du-dépôt) · [Liés](#-projets-liés)

<!-- urtc-section:status_tester -->
## 🚦 État du projet

🟢 fait et vérifié · 🟡 fonctionne, avec des limites connues · 🟠 à moitié fait ou non vérifié · 🔴 non fait ou non fonctionnel. Rien n'est vert si cela n'a jamais tourné sur du vrai matériel.

| Partie | État | Ce que le dépôt peut démontrer |
| --- | :---: | --- |
| Logiciel | 🟡 | Fonctionne sur un PC et face au simulateur ; jamais utilisé avec une vraie carte. |
| Interface | 🟡 | La fenêtre fonctionne et est vérifiée face à une carte simulée ; non essayée avec un vrai adaptateur. |
| Tests | 🟢 | La suite de tests passe dans la CI à chaque push. |
| Matériel réel | 🟠 | Pas encore d'essai sur une vraie carte : l'essai au banc reste à faire. |
| Langues et accessibilité | 🟡 | L'interface et son aide sont en huit langues ; l'usage au clavier et avec un lecteur d'écran n'a pas été testé |
| Documentation | 🟡 | README en huit langues et documents de référence ; les traductions n'ont pas été relues par des locuteurs natifs. |

<!-- /urtc-section:status_tester -->

## 🎯 Présentation

Un tester de bus CAN en direct pour la carte URTC. Il se connecte via
le même adaptateur USB-CAN que celui utilisé par le flasher, demande à
la carte pour lequel de ses 25 profils d'outil elle est actuellement
configurée par cavaliers, et n'affiche que les contrôles et la
télémétrie propres à cet outil - pas une seule fenêtre essayant de
représenter les 25 à la fois. Tout ce qu'il fait est une commande
d'exécution ou une lecture de télémétrie contre l'application en cours
d'exécution ; il ne touche jamais la flash, donc il n'y a rien ici qui
puisse laisser la carte moins fonctionnelle qu'au départ.

### Relation avec le flasher

Le tester et [URTC Flasher](https://github.com/JuanenRac/URTC-FLASHER) partagent la même couche de transport
(les classes SLCAN et SocketCAN sont identiques) puisque les deux ont
finalement juste besoin de faire entrer et sortir des trames CAN du
même type d'adaptateur, mais ils font des travaux fondamentalement
différents :

| | Flasher | Tester |
|---|---|---|
| Touche la flash | Oui (c'est tout l'intérêt) | Jamais |
| Parle à | Le bootloader, principalement | L'application en cours d'exécution |
| But | Mettre à jour le firmware | Exercer/vérifier le matériel réel d'une tête d'outil |

Si vous n'êtes pas sûr de celui dont vous avez besoin : si la carte
exécute déjà le firmware et que vous voulez vérifier qu'un outil
fonctionne réellement (le chauffage chauffe, le moteur tourne, la LED
s'allume), vous voulez celui-ci.

## 🧩 Rôle dans URTC

URTC-TESTER est le programme qui vérifie ce que fait réellement une tête d'outil URTC pendant qu'elle exécute son application : il se connecte par le même adaptateur USB-CAN que URTC-FLASHER, demande à la carte pour lequel de ses 25 profils d'outil elle est configurée par cavaliers et n'affiche que les commandes et la télémétrie de cet outil, jamais une fenêtre qui tente de représenter les 25. Tout ce qu'il fait est une commande en cours d'exécution ou une lecture de télémétrie ; il ne touche jamais à la flash, donc il ne peut pas laisser une carte en plus mauvais état qu'il ne l'a trouvée. Le protocole est celui d'URTC-COMMON, et URTC-WEB-STUDIO propose les mêmes flux dans un navigateur.

## 🏛️ Architecture

<p align="center">
  <img src="images/architecture.svg" alt="Architecture de URTC-TESTER : qui l'utilise, ce qu'il contient et de quoi il dépend" width="100%">
</p>

Comment les parties de ce dépôt s'articulent : qui l'utilise, ce qu'il contient et de quoi il dépend. L'image est dessinée à partir de `docs/architecture.json` et vérifiée par rapport au code.

<!-- urtc-section:updates -->
### Comment il se met à jour

Ce programme peut chercher une version plus récente de lui-même : le bouton « Rechercher une mise à jour » interroge GitHub une fois et ne propose un paquet signé que s'il est pour votre système et plus récent. Rien n'est vérifié ni installé tout seul tant que vous n'activez pas la vérification, et une mise à jour demande votre confirmation. Le paquet doit correspondre à son SHA-256 et à la signature de la clé des releases épinglée dans le programme ; la version précédente est conservée et rétablie d'elle-même si la nouvelle ne démarre pas. `urtc-updater --cli package list|check|install|rollback` fait la même chose en ligne de commande pour le flasher et le tester, et `install --file` fonctionne sans réseau.
<!-- /urtc-section:updates -->

<!-- urtc-section:screenshots -->
## 🖼️ Captures d'écran

Capturées sur un banc d'essai avec des données d'exemple fictives et sans installation réelle derrière.

<p align="center">
  <img src="images/screenshots/deck.png" alt="Fenêtre principale" width="100%">
</p>

<p align="center"><em>La fenêtre à l'ouverture : la porte de transport, le mode sûr en écoute seule, les profils d'outil et les points de contrôle d'identité et de santé.</em></p>

<p align="center">
  <img src="images/screenshots/heads.png" alt="Têtes d'outil sur le bus" width="100%">
</p>

<p align="center"><em>Têtes d'outil sur le bus : un bus modélisé avec six têtes, une dans chaque état possible (sélectionnée, conflit d'adresse, défaut mémorisé, dans son bootloader, perdue et prête).</em></p>

<p align="center">
  <img src="images/screenshots/history.png" alt="Historique" width="100%">
</p>

<p align="center"><em>La fenêtre de l'historique : tous les enregistrements que les programmes ont écrits pour chaque carte, le plus récent d'abord, chacun vérifié séparément, avec une colonne Signature qui dit s'il est signé, par laquelle de vos clés, ou s'il n'est pas valide.</em></p>

<p align="center">
  <img src="images/screenshots/updates.png" alt="Rechercher des mises à jour" width="100%">
</p>

<p align="center"><em>La fenêtre de mise à jour : un paquet signé plus récent n'est installé qu'après votre confirmation.</em></p>
<!-- /urtc-section:screenshots -->

## ✨ Fonctionnalités

**Enregistreur de défauts, fonctions optionnelles, banc du rack et vue thermique (nouveau, vérifié avec des simulations seulement) :** le tableau de commande lit la boîte noire de la carte (`0x1A8` / `0x1A9`) et l'enregistre en CSV et JSON, automatiquement une fois pour chaque erreur signalée par la carte quand cette option est activée ; il lit les registres que le dernier HardFault a laissés (`0x1BC` / `0x1BD`, seulement d'un firmware compilé avec la capture de plantage) et les enregistre en JSON ; il active les fonctions optionnelles du firmware (`0x1AE` / `0x1AF`, désactivées par défaut, effet au prochain démarrage ; un second interrupteur, `ALLOW_UPDATE_ACTIVE_ACTUATOR`, accepte la fin de la mise à jour d'une carte esclave avec un outil actif : désactivé par défaut, avec confirmation et entrée dans le journal) ; il propose un rack d'outils simulé avec le protocole série d'URTC-SMART-RACK, l'identité de chaque tête (type et numéro de série) et l'export d'une page d'état ; et il affiche l'image d'inspection thermique en fausses couleurs (une image simulée l'indique). Les noms et types d'outils viennent désormais des profils d'outil partagés d'URTC-COMMON. Rien de cela n'a été utilisé avec une vraie carte.

**PID du chauffage (nouveau, vérifié avec des simulations seulement) :** le tableau de commande lit l'état du PID du chauffage du firmware (`0x1B9` / `0x1BA` : les gains en vigueur, l'état et la sortie du dernier cycle de régulation), enregistre des gains (de 0 à 600) et lance ou annule l'autoréglage par relais, qui chauffe la panne autour de la consigne actuelle du fer à souder (100 à 445 C) et enregistre les gains trouvés. Enregistrer des gains et lancer l'autoréglage demandent la confirmation habituelle ; annuler non. La tête simulée de la ligne de commande (`--transport simulate`) répond aussi à ces trames. La fonction doit d'abord être activée parmi les fonctions optionnelles ; rien de cela n'a été utilisé avec une vraie carte.

### Comment ça fonctionne

La fenêtre est disposée en trois colonnes : à gauche et au centre se trouvent les sections toujours visibles (1-4, puis 6), à droite le panneau par outil de la section 5, seule partie de la fenêtre qui change selon l'outil détecté. Répartir les sections toujours visibles sur deux colonnes, plutôt que de les empiler toutes en une seule, évite que la fenêtre devienne trop haute pour tenir sur un écran ordinaire, alors que de nouvelles sections se sont ajoutées au fil du temps. Le panneau propre de l'imprimante 3D (le plus haut des 25) va un cran plus loin et répartit ses propres contrôles en deux sous-colonnes, pour la même raison. Voir [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) pour le guide d'architecture au niveau des modules que cette section résume.

**Connecter** (section 1, identique à celle du flasher) : choisissez Série/SLCAN ou SocketCAN et le port ou l'interface, faites détecter si vous le souhaitez le débit du bus automatiquement, puis cliquez sur Connecter.

**La détection se fait automatiquement à la connexion** (ou cliquez sur **Détecter** pour la refaire) : le tester envoie `0x110` (interroger l'outil actif) et `0x7F8` (interroger la version) et utilise la réponse pour
- montrer lequel des 25 profils d'outil est actif, ainsi que l'état général de la carte (toute erreur déclarée, défaut du bus CAN, écran de démarrage encore affiché) ;
- montrer le HardwareID et la version du firmware rapportés, en signalant une discordance s'ils ne correspondent pas au `THIS_HARDWARE_ID` de ce projet ;
- construire à droite le panneau **Contrôles d'Outil** pour cet outil précis, et seulement pour lui. Si vous changez l'outil choisi par les cavaliers et détectez à nouveau, l'ancien panneau est démonté et un nouveau est construit depuis zéro.

**Contrôles Globaux** (section 2, toujours visible quel que soit l'outil actif) : le remplacement de la couleur de la LED d'état, la couleur de l'anneau LED et son allumage/extinction, et le mode d'affichage OLED (`0x100`) - ils s'appliquent à tous les outils et ne passent donc pas dans le panneau dynamique. Dans le seul mode Inspection AOI, l'allumage/extinction de l'anneau est ignoré ici au profit du contrôle de stroboscope propre à cet outil (selon [docs/CANBUS.md](docs/CANBUS.md)) ; la couleur s'applique quand même.

**Carte d'Extension** (section 3, toujours visible) : le bus SPI générique et la ligne DIAG0 de `CONN_EXPANSION` - le passage brut partagé par toutes les variantes de carte d'extension avec pilote. L'ADS1115, les capteurs MLX9064x et le pilote propre de l'actionneur de sertissage ne se commandent pas d'ici : ils se trouvent dans le panneau de leur outil (Sonde Volante, Inspection thermique, Actionneur de Sertissage - voir section 4 ci-dessous), car celui qui s'applique dépend du profil d'outil choisi par les cavaliers.

**F-RAM de Persistance** (section 4, également toujours visible, mais délibérément séparée de la Carte d'Extension ci-dessus) : la FM24CL64B partage avec l'OLED le bus I2C2 matériel - c'est un composant central de la carte, pas du tout relié à `CONN_EXPANSION`. Les regrouper laisserait croire à un lien qui n'existe pas - le connecteur d'extension lui-même n'a ni F-RAM, ni EEPROM, rien de non volatile.
- **Passage direct SPI** : tapez des octets hexadécimaux séparés par des espaces (1 à 7, p. ex. `01 02 03`), appuyez sur Envoyer et voyez exactement ce qui est revenu sur MISO pendant ce même transfert (`0x180`/`0x181`) - un transport d'octets brut, qui ne connaît pas les registres du TMC5160, comme le firmware. Utile pour éprouver le bus lui-même avant de construire un panneau dédié au protocole de registres d'une carte d'extension précise.
- **Niveau DIAG0** : **Interroger DIAG0** lit l'état actuel de la ligne de diagnostic de blocage/défaut d'un TMC5160 (`0x182`/`0x183`) - HIGH (inactif) ou LOW (actif). Une simple lecture à la demande, pas une valeur envoyée en continu - appuyez de nouveau sur le bouton pour l'actualiser.
- **F-RAM de Persistance** : **Interroger l'État** relit ce que la carte a sauvegardé en dernier avant une coupure d'alimentation (`0x190`/`0x191`) - quel outil c'était, quelle consigne était active, et si une erreur critique l'était à ce moment-là. **Effacer la F-RAM...** l'efface (`0x192`, avec d'abord une boîte de dialogue de confirmation - c'est irréversible).
- **Type de carte d'extension** : **Interroger** montre laquelle des 7 configurations possibles de `CONN_EXPANSION` est actuellement définie (`0x1A1` - voir `EXPANSION.TXT`). En lecture seule ici - définissez-la plutôt dans la section CAN OTA de `URTC Flasher`, car c'est une étape de configuration matérielle ponctuelle, pas quelque chose qu'un outil de diagnostic en direct doit changer au passage.
- **Variante de capteur MLX9064x** : **Interroger** montre lequel des 3
  capteurs thermiques de la famille MLX9064x (ou aucun) est
  actuellement configuré (`0x1A7` - voir `CANBUS.md`) - pertinent
  uniquement lorsque le type de carte d'extension ci-dessus est une
  variante Advanced ou Basic+MLX9064x. Lecture seule ici, même
  raisonnement que le type de carte d'extension ci-dessus.
- **Configuration libre de l'outil** : **Interroger** montre la lecture brute des cavaliers ID (0-31) à côté de ce que contient actuellement le registre `free_tool_selection` de la F-RAM (`0x1A3` - voir `EEPROM.TXT` section 5) ; il n'est consulté que par une carte dont les cavaliers lisent 0x1F/11111b. En lecture seule ici aussi, pour la même raison que le type de carte d'extension ci-dessus - `URTC Flasher` est le seul programme qui l'écrit.
- **Type de périphérique et numéro de série** : **Interroger** montre le type de périphérique fixe (toujours URTC/0x03) à côté du numéro de série de l'appareil actuellement défini (`0x1A5` - voir `EEPROM.TXT` section 6), une étiquette attribuée par l'hôte pour distinguer plusieurs cartes par ailleurs identiques sur le même bus CAN. En lecture seule ici aussi - `URTC Flasher` écrit le numéro de série, le tester ne fait que le relire.

**Trame CAN Personnalisée** (section 6, également toujours visible) : une saisie d'ID brut + octets hexadécimaux avec envoi unique et périodique - pour une commande qui n'a pas encore son propre contrôle ici, ou pour tester quelque chose qui n'est pas (ou pas encore) documenté dans `docs/CANBUS.md`. Il n'y a aucune validation au-delà de la plage d'ID et de DLC≤8 ; ce qui est envoyé ici part tel quel sur le bus. La même section ouvre aussi le **Moniteur de Bus Brut** (voir ci-dessous).

**Exécuter Auto-test** (à côté de Détecter) : exécute un petit ensemble de vérifications de communication sûres et au repos pour l'outil actuellement détecté - il confirme que l'interrogation de l'outil actif et celle de la version répondent toutes les deux, puis (pour les outils avec télémétrie) envoie une consigne, une vitesse ou une puissance sûre de 0 et vérifie que la télémétrie attendue arrive. Il n'envoie délibérément jamais rien qui chaufferait, tirerait ou tournerait réellement à une puissance significative : il vérifie que la communication fonctionne dans les deux sens, pas qu'un actionneur réagit physiquement, car seul un humain sur place peut de toute façon le constater.
Il demande une confirmation avant d'envoyer quoi que ce soit. Chaque contrôle se termine par réussi, échoué ou indéterminé : un succès exige une réponse lisible qui dit ce que dit un outil sain au repos (bon outil, application en marche, aucun drapeau de défaut, chaque champ dans sa plage, une température sous sa limite et froide quand le chauffage a reçu l'ordre de s'arrêter, une perceuse arrêtée) ; l'absence de réponse ou une mauvaise réponse échoue ; une réponse illisible, un chauffage encore chaud, une perceuse encore en rotation, ainsi que les outils sans télémétrie (mouvement simple) ou purement pilotés par événements (sonde de balayage) sont indéterminés, jamais un succès. L'ensemble prend le pire résultat (échec, puis indéterminé, puis réussi) ; les limites sont dans config.json sous selftest_limits. **La couverture est
partielle** : seuls 7 des 25 outils ont une étape d'auto-test définie
(fer à souder, perceuse, laser, imprimante 3D, AOI, vide, sonde de
balayage) - les 18 autres outils n'exécutent aucune vérification quand
ce bouton est actionné.

**Courbes de température en direct** : les panneaux du fer à souder et de la buse de l'imprimante 3D montrent chacun une petite courbe défilante à côté de leur mesure de température - un simple Canvas Qt Quick, sans nouvelle dépendance (matplotlib/pyqtgraph casseraient la règle du tester de n'avoir aucune dépendance en dehors de pyserial). L'axe Y a une échelle fixe (de 0 au plafond de consigne propre à l'outil) plutôt qu'une échelle automatique, si bien que la tendance se lit d'un coup d'œil sans que l'échelle ne bouge en dessous.

**Moniteur de Bus Brut** (ouvert depuis la section Trame CAN Personnalisée) : une fenêtre séparée qui montre chaque trame vue, avec son ID, indépendamment du panneau d'outil actif - un tableau qui défile en direct (Temps/ID/DLC/Données/Δt), Pause/Effacer et une indication approximative de la charge du bus et de la cadence des trames (mise à jour une fois par seconde ; la charge ne tient pas compte du bit-stuffing, considérez-la donc comme un ordre de grandeur, pas comme une mesure certifiée). **Exporter .trc...**/**Exporter .asc...** enregistrent le tableau actuellement affiché sous forme d'un fichier de trace simplifié dans le style de PEAK PCAN-View / Vector CANalyzer respectivement - assez proche pour être lu par la plupart des programmes qui attendent ces formats, mais sans garantie d'être identique octet par octet à ce que produisent les applications réelles. Si `urtc_custom_ids.json` existe à côté de ce script (facultatif, non inclus par défaut - `{"0x199": "My Sensor"}`), la colonne ID montre ce nom lisible à côté de l'ID hexadécimal brut - utile pour quiconque teste le trafic d'une carte d'extension personnalisée sans avoir à modifier le code source du tester.

### Couverture des outils

Chacun des 25 profils a son propre panneau, construit directement à
partir de `docs/CANBUS.md` :

| Outil | Contrôles | Télémétrie en direct |
|---|---|---|
| Fer à souder | Température de consigne, marche/arrêt ; alimentateur de fil direction + nombre de pas (mouvement unique) ; interrogation et réinitialisation à 0 de la position de l'alimentateur | Température réelle ; position de l'alimentateur (estimation en boucle ouverte) |
| Distributeur Pâte/Liquide, Tournevis, les deux Pinces, SMT Pick & Place, Pince à vide (LG) | Direction + nombre de pas (mouvement unique) | aucune (0x120 partagé, aucune télémétrie pour aucun de ces 7) |
| Prélèvement par Aspiration | aucun | Lecture analogique, pièce détectée |
| Perceuse | Vitesse + direction | RPM réel, fin de course |
| Inspection AOI | Mode anneau (éteint/stroboscope/continu) + période de stroboscope | Fin de course |
| Graveur Laser | Puissance + armement/sécurité du verrou laser (une sortie du firmware, pas un verrouillage matériel) | Fin de course |
| Imprimante 3D | Consigne de buse, direction/pas de l'extrudeur, puissance ventilateur de couche, puissance ventilateur hotend | Température hotend, RPM ventilateur de couche, RPM ventilateur hotend |
| Sonde de Balayage | aucun | Nombre d'événements d'impact + horodatage (`0x095` priorité maximale) |
| Électroaimant | Case à cocher activer/relâcher bobine | aucune |
| Soudeuse par Points | Durée d'impulsion + Déclencher | aucune (ne se déclenche que si le capteur de contact lit HIGH d'abord - voir le propre `0x1C0` de `docs/CANBUS.md`) |
| Revêtement Conforme, Insertion à Force | aucun - panneau purement informatif | aucune - les deux ID d'outil n'ont aucun gestionnaire CAN, leur propre actionneur et capteur vivent sur la carte mère du robot lui-même, voir `docs/TOOLS.TXT` |
| Sonde Volante | La lecture basique est automatique ; la lecture avancée nécessite un mot de config ADS1115 brut (hex) + Déclencher Conversion + Lire Résultat | Lecture basique ADC intégré (automatique, `0x243`) |
| Durcissement UV | Curseur de puissance (0-255) + Envoyer/Éteindre | aucune |
| Air Chaud pour Retouche | Température de consigne, puissance ventilateur, marche/arrêt | Température en direct (partage la propre télémétrie `0x135` et le graphique en direct du fer à souder - même boucle thermique physique) |
| Actionneur de Sertissage | Direction + nombre de pas (mouvement unique, même forme que les outils de mouvement partagés ci-dessus, mais atteint le pilote d'une carte d'extension via `0x1F0` au lieu du `0x120` intégré) | aucune |
| Inspection thermique | Déclencher Capture, Vérifier Statut, Lire Image Thermique | Toile de carte thermique 32x24 pixels (dégradé bleu-rouge), extraite morceau par morceau via CAN à la demande - pas un flux vidéo en direct, voir section 6 ci-dessous |
| Jetting de Pâte à Souder | Canal PWM + fréquence (Configurer), puis cycle + durée (Déclencher Impulsion) | aucune |
| Soudeuse Ultrasonique | Durée d'impulsion + Déclencher | aucune (même forme que la Soudeuse par Points, mais sans verrou du capteur de contact) |

**Le programme se charge des watchdogs de communication.** Le fer à souder, l'Air Chaud pour Retouche (qui partage la même boucle thermique et le même watchdog que le fer à souder), le laser et la buse de l'imprimante 3D ont chacun un watchdog de 250 ms dans le firmware ; le ventilateur de couche en a un de 1000 ms. Cocher la case « Actif » correspondante n'envoie pas la commande une seule fois : elle est renvoyée automatiquement (toutes les 150 ms pour les outils à watchdog de 250 ms, 400 ms pour le ventilateur de couche) tant que la case reste cochée, comme doit le faire un vrai contrôleur maître. La décocher envoie une seule trame zéro/arrêt et s'arrête. Le ventilateur hotend n'a pas de watchdog (un détecteur de blocage à la place - voir `docs/CANBUS.md`) : il n'est donc envoyé qu'une fois.

**Notes de confort (commodités logicielles, pas des fonctions de sécurité).**

- **ARRÊTER TOUTES LES SORTIES** (dans les deux fenêtres, disponible une fois connecté avec les vérifications actives armées) envoie toutes les commandes d'arrêt connues - chauffages, laser, perceuse, lampe UV, ventilateur de couche, relâchement de l'électroaimant, moteurs pas à pas simples et sertisseuse - quel que soit l'outil monté, et arrête tous les rafraîchissements. Le ventilateur du hotend est laissé en marche volontairement, car la buse peut être encore chaude. C'est une commande logicielle envoyée sur le bus CAN, pas un arrêt d'urgence : elle ne peut pas agir si le bus, l'adaptateur, le PC ou la carte tombe en panne.
- Les impulsions de soudure ponctuelles, l'impulsion de pâte et le sertissage demandent aussi une confirmation dans la fenêtre classique, comme le fait toujours le tableau de commande Qt Quick.
- La perceuse et la lampe UV sont rafraîchies comme le laser et les chauffages. Tant que le chauffage de l'imprimante 3D est maintenu, son rafraîchissement de 150 ms porte 0 pas d'extrudeur, que le firmware lit comme un ordre d'arrêt : un mouvement d'extrudeur lancé dans cet état est annulé en 150 ms, donc déplacez l'extrudeur chauffage éteint jusqu'à ce que le firmware offre un mode qui le laisse tranquille.
- Le port et le débit sont mémorisés pour la prochaine session (`config.json`) et le tableau de commande Qt Quick a son propre sélecteur de débit. La **détection automatique** commence par écouter à chaque débit (rien n'est émis sur un bus actif) et n'interroge à chaque débit que si le bus est complètement silencieux.
- Le Moniteur de bus brut peut être limité à certains ID CAN (**Filtre d'ID**) et aux trames dont les données ont changé (**Changements seulement**). Sur un bus avec plusieurs têtes d'outil (l'extension multinœud), chaque ligne porte son nœud (`N03`), `n3 n12` dans le filtre ne garde que les trames de ces nœuds, et un résumé sous le tableau donne les trames par seconde et la part du bus de chaque nœud.

#### 🔥 Test de banc d'emballement thermique (firmware URTC 0.3.2+ / 0.3.3+)

**Détecter** affiche désormais *pourquoi* une carte a verrouillé une erreur :
l'octet 4 de `0x111` (protection contre l'emballement thermique : MAXTEMP,
HEATING_NO_RISE ou DROPPED_AT_TARGET) apparaît dans l'état de la carte, et un
redémarrage causé par le watchdog matériel (octet 5 de `0x111`) est
journalisé. **Compteurs thermiques** (panneau F-RAM dans les deux
interfaces) lit `0x1AA`/`0x1AB` : défauts thermiques cumulés, heures totales
de chauffe et dernier défaut. Les réponses d'un ancien firmware (`0x111` sur
4 octets, pas de `0x1AB`) sont affichées comme « non renseigné », jamais
comme zéro. La procédure pas à pas pour valider la protection sur une vraie
carte est dans [`docs/THERMAL_RUNAWAY_BENCH_TEST.md`](docs/THERMAL_RUNAWAY_BENCH_TEST.md).

<!-- urtc-section:heads -->
### Plusieurs têtes d'outil sur un bus

Le firmware peut faire partager un bus CAN à plusieurs têtes d'outil (l'extension multinœud). Elle est **désactivée par défaut**, et un bus avec une seule tête fonctionne exactement comme avant. La fenêtre **Têtes** trouve les têtes, liste chacune avec son adresse, son outil et son numéro de série, et affiche son état : prête, sélectionnée, conflit d'adresse, défaut mémorisé, dans son bootloader ou perdue. Vous en sélectionnez une, le programme demande confirmation et ne lui envoie rien avant ; tant que plusieurs têtes sont sur le bus, une commande est refusée jusqu'à ce qu'une soit sélectionnée et l'ait confirmé. Si la tête sélectionnée est perdue, toutes les têtes passent à leur état sûr (une case de la fenêtre le désactive). Testé seulement contre un modèle du bus, pas avec des cartes. Voir `docs/MULTINODE.md` dans URTC-COMMON.
<!-- /urtc-section:heads -->

<!-- urtc-section:bus_scenarios -->
### Défauts du bus simulé

Un plan ou une mise à jour peut être exécuté contre un bus simulé qui se comporte mal comme un vrai, sans matériel. Un scénario est un fichier JSON (`urtc-scenario/1`) qui liste les défauts : trames perdues, répétées, réordonnées, retardées, perdues en rafales ou tronquées, un nœud qui reste silencieux ou refuse une commande en disant pourquoi, et une tête en configuration libre (`0x1F`) qui répond de différentes façons à `0x1A3` et `0x1A2`. Rien ne change si vous ne le demandez pas : l'option est `--scenario FICHIER` (avec la tête simulée du tester ou le transport mock du flasher), le fichier est vérifié strictement et refusé si quelque chose n'y est pas compris, et un vrai adaptateur n'en accepte jamais. Le même scénario avec la même graine donne les mêmes trames dans le même ordre, et `bus_scenario.py generate --seed N` écrit des scénarios de test qui combinent les défauts. L'exécution laisse l'enregistrement de preuve habituel (`urtc-evidence/1`), qui indique que le bus était une simulation et avec quel scénario et quelle graine. Un scénario peut retirer des trames, les répéter ou les déplacer, mais il ne peut pas faire dire à un nœud que quelque chose a fonctionné. Format et règles : [Scénarios du bus](https://github.com/JuanenRac/URTC-COMMON/blob/main/docs/BUS_SCENARIOS.md).
<!-- /urtc-section:bus_scenarios -->

<!-- urtc-section:evidence_report -->
### Rapport des preuves

Les enregistrements de preuves d'un dossier (`urtc-evidence/1`) peuvent devenir un rapport à joindre à une compilation ou à un dossier de validation : `python urtc_tester.py --headless report --evidence-dir DOSSIER --out FICHIER [--format html|pdf] [--language NOM]` (le format suit l'extension du fichier s'il n'est pas donné), ou le bouton **Rapport** de la fenêtre Historique, qui écrit `evidence_report.html` et `evidence_report.pdf` dans le dossier. Le rapport comporte un résumé, une ligne et une section par enregistrement, le résultat du contrôle de chacun et une marque claire disant si l'enregistrement est SIMULÉ, un rejeu d'une trace, d'un adaptateur réel ou ne le dit pas. Un enregistrement qui échoue à son contrôle apparaît comme NON VALIDE avec la raison et n'est jamais omis ; le code de sortie est 1 si l'un est non valide, et le rapport est écrit quand même. Le HTML est un seul fichier sans script ni ressource externe, tout texte d'un enregistrement est échappé, et le PDF est écrit par le programme lui-même (texte occidental avec une police standard, chinois et japonais avec un sous-ensemble incorporé de Noto Sans CJK sous la SIL Open Font License 1.1 ; le HTML garde tous les caractères). Les mêmes enregistrements donnent les mêmes octets. Une empreinte qui correspond montre qu'un enregistrement n'a pas été modifié après son écriture, pas qui l'a écrit, et la marque d'adaptateur réel signifie seulement qu'aucune simulation n'est indiquée : rien de cela n'a tourné sur une vraie carte. Le tester peut aussi signer l'enregistrement de preuve qu'il écrit avec une clé Ed25519 de l'utilisateur (désactivé par défaut : `"sign_evidence": true` dans `config.json`, ou `--sign-evidence` pour une exécution) ; le rapport montre alors, pour chaque enregistrement, si sa signature correspond et, avec `--public-key`, si elle a été faite par la clé à laquelle vous faites confiance. Une signature montre que le détenteur de la clé a écrit l'enregistrement et qu'il n'a pas été modifié ensuite ; elle ne dit pas qui est cette personne. L'interrupteur peut aussi être activé dans le pupitre (une case à cocher dans son menu), et les clés auxquelles vous faites confiance peuvent être listées par alias dans `trusted_keys` de `config.json` (clés publiques uniquement) : l'historique, sa fenêtre et le rapport disent alors « Signé par <alias> » ou « Signature valide, clé inconnue ». Détails : [Enregistrements de preuves](https://github.com/JuanenRac/URTC-COMMON/blob/main/docs/EVIDENCE.md).
<!-- /urtc-section:evidence_report -->

## 🔒 Sécurité et protection

| Risque | Défense |
|---|---|
| Un ordre envoyé à une carte qui n'est pas l'outil que montre la fenêtre | Le panneau d'un outil n'est affiché que pour l'outil que la carte elle-même a annoncé, et chaque commande est conditionnée par une correspondance d'identité |
| Transmettre sans le vouloir | La fenêtre démarre en écoute seule : elle ne peut pas transmettre tant que les vérifications actives ne sont pas armées délibérément, et chaque action qui agit sur la carte demande d'abord une confirmation dans la fenêtre |
| Abîmer la carte | Le tester ne touche jamais à la flash : tout ce qu'il fait est une commande en cours d'exécution ou une lecture de télémétrie contre l'application qui tourne |
| Un journal que quelqu'un pourrait altérer | L'export de session est un zip avec le journal, un manifeste qui le désigne par son SHA-256 et les diagnostics du système |

Rien de tout cela n'a été essayé sur une vraie carte et rien n'est une fonction de sécurité certifiée ; voir les limites plus bas.

## 🔌 Interfaces

Comme le flasher : un journal de session horodaté est écrit
automatiquement dans `logs/` (sûr à supprimer), et
**Exporter le Paquet de Débogage** enregistre un `.zip` avec le journal
actuel à l'écran plus des diagnostics système de base (OS, version
Python, transport/port/débit binaire actuel, outil détecté) pour
remettre à quiconque déboguant un problème de tête d'outil.

### 🤖 Sans fenêtre : plans de test

`python urtc_tester.py --headless COMMANDE` exécute le tester sans fenêtre, pour une ligne de production, un script de banc ou une tâche de CI : `info` (qui répond : outil, firmware, état rapide), `selftest`, `run-plan FICHIER` et `validate-plan FICHIER`. Un plan est un court fichier JSON d'étapes rangé dans `plans/` (attendre un outil, aucun défaut, une version minimale du firmware, l'autotest, une trame dont la valeur est dans une plage, une attente, une question à la personne au banc). La commande écrit un journal de chaque trame et un enregistrement de résultat qui nomme le journal par son SHA-256, le même que celui du tableau de commande. Un plan n'envoie que des requêtes, sauf s'il dit `"actuation": true` et que l'opérateur ajoute `--allow-actuation` ; les trames de mise à jour, d'effacement et de réglage enregistré (`0x7F0`-`0x7FF`, la liaison esclave, les identifiants `SET_`) ne sont jamais envoyées (ce qui change autrement la carte est d'abord demandé, voir plus bas), une commande que le firmware abandonne si elle n'est pas rafraîchie (un chauffage, une perceuse, un laser) peut être répétée pendant que le plan attend (`keepalive_ms`), et après un plan qui a commandé quelque chose toutes les sorties sont de nouveau coupées. `--transport simulate` joue une tête d'outil simulée et `--transport replay --port FICHIER` une trace `.trc` ou `.asc` enregistrée, de sorte qu'un plan peut être essayé sans carte. Code de sortie : 0 réussi, 1 une vérification a échoué, 2 le plan ou les arguments sont faux, 3 le test n'a pas pu être mené, 4 rien n'a échoué mais les preuves ne permettent pas de trancher (indéterminé). Le texte affiché est en anglais, comme la ligne de commande du flasher. Détails dans [`docs/HEADLESS.md`](docs/HEADLESS.md). Rien de cela n'a tourné contre une vraie carte.

`image-info FICHIER` (également sans fenêtre) lit l'en-tête qu'une image de firmware porte en elle : le matériel auquel elle est destinée, sa version, sa longueur et son CRC-32. Il dit si le fichier est accepté, accepté avec un avertissement (une image plus ancienne sans en-tête) ou refusé (un en-tête qui ne tient pas, un fichier `.urimg` estampillé, une autre carte avec `--hardware main|slave`), et `--policy accept|warn|require` est l'interrupteur de compatibilité pour une image sans en-tête. Il n'ouvre aucun bus.

**Plans dans la fenêtre (nouveau, vérifié seulement par des tests et la tête simulée) :** la section PLANS DE TEST, en bas de la colonne de droite du tableau de commande, liste les plans de `plans/`, exécute celui que vous choisissez contre la carte connectée avec le même moteur (pas en mode écoute seule, et seulement tant que rien d'autre ne lit le bus), affiche chaque étape dès qu'elle se termine, pose dans une boîte de dialogue les questions d'une étape de confirmation et enregistre le journal et l'enregistrement du résultat. Un plan qui commande des sorties demande d'abord une confirmation et toutes les sorties sont coupées à la fin ; Annuler l'arrête après l'étape en cours.

**Rechercher une mise à jour.** Le bouton « Rechercher une mise à jour » interroge GitHub une fois sur la dernière release et ne propose le téléchargement que si elle contient un paquet pour ce système plus récent que la version installée. Le paquet n'est accepté que si son SHA-256 et sa signature Ed25519 (la clé des releases, épinglée dans le programme) sont valides ; il n'est installé qu'après votre confirmation, jamais tant qu'une sortie est active, et la version précédente est conservée pour revenir en arrière (et rétablie d'elle-même si la nouvelle ne démarre pas). Rien n'est jamais vérifié ni installé tout seul : la vérification à l'ouverture est une option, désactivée par défaut, et la confirmation ne se désactive que dans la même fenêtre, après un avertissement.

**Rejouer une trace enregistrée.** « Ouvrir une trace » charge une trace `.trc` ou `.asc` (celles qu'exporte le moniteur de bus, ou de PCAN-View et CANalyzer) et rejoue ses trames reçues dans une liste à part, marquées REPLAY, de 0,25x à 10x, avec pause, arrêt et répétition ; un silence de plus de deux secondes est raccourci. Une relecture ne transmet jamais, ne répond jamais à une requête, ne se mélange jamais au moniteur du bus ni à son export, et ne joue pas tant qu'une carte est connectée (elle se met en pause d'elle-même si l'on en connecte une). Un fichier de plus de 50 Mo ou sans trame reçue est refusé et le dit.

**Visionneuse de la boîte noire.** L'enregistrement lu sur la carte, et tout enregistrement sauvegardé avant (`.json` ou `.csv` écrit par ce programme, ouvert avec « Ouvrir un enregistrement sauvegardé », sans carte), est tracé comme la température mesurée et la consigne dans le temps, avec un repère là où le drapeau d'erreur a été levé pour la première fois, et listé échantillon par échantillon avec les drapeaux en toutes lettres. Chaque champ doit être un entier dans la plage et un enregistrement compte au plus 67 échantillons ; un fichier qui n'est pas un enregistrement est refusé avec la raison et le tracé précédent reste.

**Sans matériel :** une carte virtuelle remplace l'adaptateur et la carte. Lancez `python -m urtc_can.virtual_board`, puis donnez son URL série comme port (`--transport serial --port socket://127.0.0.1:7777`) ; la carte répond à la demande de version et à l'état rapide comme une application, si bien que `info` et les plans de requêtes s'exécutent de bout en bout sans rien de branché. C'est un modèle écrit d'après la description du protocole, pas une tête d'outil : l'autotest d'un outil signale ce qu'il ne peut pas lire.

- **Historique des opérations.** Le bouton **Historique**, à côté d'Aide, ouvre les enregistrements de preuve (`urtc-evidence/1`) que URTC-TESTER a écrits dans son dossier de journaux. Chaque ligne indique le type, le résultat, l'outil, la carte et les versions, du plus récent au plus ancien ; un enregistrement modifié après son écriture, un fichier qui n'est pas du JSON ou un enregistrement d'un autre format est affiché comme non valide, avec ce qui ne va pas. La liste peut être filtrée par résultat et par texte ou réduite aux enregistrements en échec ; elle relit le dossier à chaque ouverture, affiche au plus 500 lignes (et indique combien il y en a) et ne modifie rien sur le disque. C'est la même fenêtre dans URTC-FLASHER, URTC-TESTER et URTC-UPDATER, partagée depuis URTC-COMMON, dans les huit langues. En ligne de commande, `python urtc_tester.py --headless history [FOLDER] [--json]` liste les enregistrements d'un dossier, vérifie chacun et se termine avec le statut 1 si l'un n'est pas valide ; il n'ouvre aucun bus.

- **Fichier d'identifiants personnalisés.** `urtc_custom_ids.json` doit contenir un objet JSON (`{"0x199": "Mon capteur"}`) ; un fichier qui contient une liste, ou tout autre contenu non valide, est ignoré avec un avertissement et le programme démarre avec les noms intégrés.

- **Lignes du plan de test et banc du rack.** Chaque message qu'une étape d'un plan de test donne (pas de réponse, mauvais outil, firmware trop ancien, valeur hors limites, confirmation de l'opérateur...) s'affiche dans la langue de la fenêtre ; le journal, l'enregistrement du résultat et la ligne de commande gardent le texte anglais. Le banc simulé du rack répond à chaque ordre par sa trame de réponse (un acquittement, ou un refus avec le motif : longueur incorrecte, aucun outil dans l'emplacement, température au-dessus de la limite, outil invalide, pas de chauffage, retenu pour être arrivé trop tôt, commande inconnue), la relit et dit le motif dans la langue de la fenêtre ; un second ordre pour un outil avant l'intervalle minimal est retenu comme le fait le firmware.

**Vos données d'une mise à jour à l'autre :** une copie installée par la mise à jour du programme garde les réglages, vos identifiants, les journaux et les plans de test dans un dossier `data` à côté de ses versions ; une mise à jour ne les abandonne donc jamais. Une copie lancée depuis un dossier décompressé les garde à côté du programme.

**L'électroaimant :** tant qu'il tient quelque chose, se déconnecter, changer de profil d'outil ou fermer la fenêtre demande confirmation avant de le relâcher.

## 🚀 Démarrage rapide

Même schéma que le flasher :

```
pip install -r requirements.txt
python urtc_tester.py          # Windows
python3 urtc_tester.py         # Linux
```

### Console visuelle de contrôle

La console de commandes **Qt Quick** est désormais celle par défaut :
~~~
python urtc_tester.py
~~~
Elle utilise les transports SLCAN/SocketCAN et démarre en écoute
seule, elle ne peut donc pas émettre avant l'armement volontaire des contrôles
actifs. Chacune des commandes propres aux 25 profils d'outil y est couverte de
manière réelle et confirmée (mouvement, perceuse, AOI, électro-aimant,
impulsion de soudure par points/ultrasons, jet de pâte, flying probe,
inspection thermique, les 5 actionneurs à watchdog-keepalive, télémétrie
vide/scan-probe), chacune soumise à la même porte : une correspondance
d'identité, un mode actif armé explicitement et une confirmation de
l'utilisateur dans QML avant toute émission.
Rien de tout cela n'a encore été vérifié sur une vraie carte - voir les « limites connues » ci-dessous.

La console affiche aussi les **valeurs en direct** de l'outil détecté (température avec un graphique défilant et export CSV, régime, fins de course ; elles ne font qu'écouter, donc elles fonctionnent en écoute seule et à côté d'une sortie en marche), exécute l'**autotest**, avertit dans l'en-tête quand le **contrôle de santé du bus** (une interrogation de l'outil actif toutes les 3 secondes tant que rien d'autre n'utilise le bus) voit un problème, et a une boîte **À propos d'URTC Tester** avec le Readme, la Licence et la page GitHub, à côté de **Enregistrer les journaux...**.

L'en-tête de la fenêtre Qt Quick a un sélecteur de langue ; le choix est enregistré et s'applique au prochain démarrage. Il interroge aussi la position de l'alimenteur de fil du fer à souder et la remet à zéro (estimation en boucle ouverte ; la remise à zéro demande une confirmation). La sonde d'identité affiche aussi le numéro de correctif du firmware lorsque la carte l'envoie (firmware URTC 0.3.5 et suivants) ; un firmware plus ancien n'affiche que majeur.mineur.

Le flux de diagnostic CAN en direct existant utilise désormais une surface de contrôle bleu nuit/cyan : en-tête produit, carte de connexion contrastée, onglets d'outils lisibles, journal de session sombre et progression visible. Ce changement visuel et d'accessibilité ne modifie ni la surveillance passive ni le routage des commandes, et rien de tout cela n'a été essayé sur une vraie carte.

### En-tête et outils

- **En-tête** - l'état de la connexion, l'avertissement de santé du bus, le sélecteur de langue (le choix est enregistré et s'applique au prochain démarrage) et la version.
- **Enregistrer les journaux...** et **EXPORTER LA SESSION (JOURNAL AVEC EMPREINTE)** - le journal affiché en texte brut, ou un zip avec le journal, un manifeste qui le désigne par son SHA-256 et les diagnostics système (voir « Journaux et paquets de débogage » plus bas).
- **À propos d'URTC Tester** - version et auteur, avec des boutons pour **Lisez-moi** (dans la langue de l'interface si une traduction existe), **Licence** et la page **GitHub d'URTC** du projet.

### Structure des fichiers

Le tester est organisé en modules par responsabilité, purement pour la lisibilité - il n'y a aucune différence fonctionnelle entre les avoir comme fichiers séparés ou comme un seul gros fichier. Voir la section « 📂 Structure du dépôt » vers la fin de ce document pour le détail complet fichier par fichier.

**Identifiants dangereux dans un plan** : une étape de plan qui écrit un identifiant changeant ce qu'est la carte et que le plan ne refuse pas déjà (acquitter l'erreur) demande d'abord à l'opérateur. `"plan_dangerous_ids"` dans `config.json` choisit `"confirm"` (par défaut), `"allow"` (l'envoyer comme avant) ou `"refuse"` (ne jamais l'envoyer) ; tout autre mot compte comme `"refuse"`, et le panneau Qt Quick a une liste déroulante pour cela sous la case de la signature. Les réglages PID (`0x1B9`) et les trames `0x7E9`-`0x7EF` du bootloader ne sont jamais envoyés par un plan.

**Commandes répétées** : une commande que le firmware abandonne si elle n'est pas rafraîchie (un chauffage, une perceuse, un laser, un ventilateur) est répétée toutes les 150 ms par défaut, ou à la période de son outil. `"keepalive"` dans `config.json` la modifie : `"interval_ms"` (un entier de 20 à 200) fixe une période pour toutes, et `"single_io_thread": true` les répète toutes depuis un fil partagé, une trame à la fois, au lieu d'un fil chacune (désactivé par défaut). Une valeur hors de ces limites garde la valeur par défaut.

**Augmenter un outil allumé** : un outil dont la commande se répète (un chauffage, une perceuse, le laser) prend la valeur confirmée à son allumage. Le monter de plus de 20 % au-dessus de cette valeur demande une nouvelle confirmation (baisser ne demande jamais, et un glissement par petits pas ne permet pas de dépasser la limite). `"power_guard"` dans `config.json` le modifie : `"rise_percent"` (un entier de 0 à 500) fixe le pourcentage et `"enabled": false` supprime la question (activée par défaut). Une valeur hors de ces limites garde la valeur par défaut.

**Un bus qui mélange les vitesses** : une tête à une autre vitesse que le bus ne s'entend pas, elle ne peut donc pas déclarer sa vitesse ; le tester reconnaît le bus à ses symptômes et affiche un avertissement : les compteurs d'erreurs ou un bus-off des têtes que l'on entend (trame de santé `0x1B8`), une recherche à toutes les vitesses qui ne trouve personne, ou une tête connue pour être prévue pour 500 kbit/s. `"bus_health"` dans `config.json` fixe les seuils : `"tec_warn"`, `"rec_warn"` et `"bus_off_warn"` (entiers de 1 à 255 ; 96, 96 et 1 par défaut) et `"legacy_heads"` (les noms ou numéros de série des têtes prévues pour 500 kbit/s). Une valeur hors des limites garde la valeur par défaut. Testé avec des bus simulés ; rien n'a tourné sur un vrai bus.

**Langue** : anglais par défaut. Se change avec le sélecteur de langue de l'en-tête de la fenêtre - change l'interface (étiquettes, boutons, dialogues, et messages de journal) vers l'une des 8 langues disponibles,
enregistre immédiatement dans `config.json` à côté du tester,
appliqué au prochain démarrage. Les traductions vivent dans des fichiers
texte brut sous `language/` (`english.lng`, `spanish.lng`, `italian.lng`,
`french.lng`, `german.lng`, `chinese.lng`, `japanese.lng`, `portuguese.lng`) sous forme de
paires simples `CLE=Valeur`, une par ligne - les lignes commençant par `#` et les lignes vides sont
ignorées, et un `\n` littéral dans une valeur devient un vrai saut de
ligne (utilisé par la poignée de messages de dialogue multi-lignes).
Générés depuis le catalogue d'URTC-COMMON (une traduction s'y corrige et les fichiers sont réécrits, jamais modifiés à la main), ou comme point de départ pour une autre langue (ajoutez
`language/<nom>.lng`, ajoutez `("<nom>", "Nom natif")` à
`AVAILABLE_LANGUAGES` près du début de `tester_config.py`, et définissez
`"language": "<nom>"` dans `config.json`). Une clé manquante d'un
fichier de langue retombe sur l'affichage du nom de cette clé même
plutôt que de planter, et un fichier de langue manquant ou illisible
(mauvaise modification, mauvais nom de fichier) retombe sur l'anglais
pour toute l'interface - dans les deux cas l'outil reste utilisable
pendant que le décalage se règle.

**Configuration SLCAN/SocketCAN sous Linux** (reprogrammation de l'adaptateur,
permissions série, activation avec `ip link`) est exactement la même
que la section 1 du flasher - voir le
[README d'URTC Flasher](https://github.com/JuanenRac/URTC-FLASHER)
sections 1 et 2 plutôt que de la dupliquer ici.

<!-- urtc-section:compatibility -->
### Prérequis et compatibilité

Les versions des programmes URTC qui fonctionnent ensemble, et la version du protocole que parle chacune, figurent dans le tableau de compatibilité que génère URTC-COMMON : [docs/COMPATIBILITY.md](https://github.com/JuanenRac/URTC/blob/main/docs/COMPATIBILITY.md). Les notes d'une version des dépôts qui portent `tools/changelog_section.py` (le firmware, le flasher, le tester et l'updater) sont la section du CHANGELOG de cette version suivie de ce tableau : `python tools/changelog_section.py VERSION --compat`.
<!-- /urtc-section:compatibility -->

## 🧪 Tests

La suite compte 1491 tests (`python -m pytest -q` ; avec Qt sur une machine sans écran, `QT_QPA_PLATFORM=offscreen` ; ceux qui ont besoin de PySide6 sont ignorés sans lui) : les encodeurs et décodeurs de charge CAN de chaque famille d'outils, les transports SLCAN et SocketCAN face à des faux, la sonde d'identité, l'autotest, les renvois de surveillance, le contrôle de santé du bus, les plans de test et le mode sans fenêtre, l'export de session avec son hachage, les fichiers de langue et les panneaux Qt Quick. Quatre scripts à la racine (`verify_qt_*.py`) pilotent les panneaux Qt Quick de bout en bout avec une vraie boucle d'événements Qt. La CI exécute aussi `ruff check`, `python -m mypy` et `tools/ci_validate.py`. Rien de tout cela n'a tourné contre une vraie carte.

### Exploitation et outils

* **Premier démarrage d'un programme mis à jour :** Le lanceur (`urtc_can/launcher.py`) lance la version vers laquelle pointe `current.txt` et revient seul à la précédente si le premier démarrage échoue (il se termine par une erreur avant que le programme ait signalé `mark_started`). Si `URTC_UPDATE_FIRST_START_MIN_S` est réglée à un nombre de secondes supérieur à zéro, un premier démarrage qui se termine avec le code 0 plus tôt que cela est aussi considéré comme échoué ; non définie, à 0 ou négative, rien ne change : un programme en ligne de commande qui se termine vite exprès n'est pas touché.

## 🏗️ Compilation et publication

Ou construisez un binaire autonome : `build_exe.bat` sous Windows,
`./build_exe.sh` sous Linux. Les deux nettoient d'abord `build/`/`dist/`
et empaquettent `assets/` (la bannière et l'icône) dans l'exécutable -
voir [docs/BUILD_AND_RUN.md](docs/BUILD_AND_RUN.md) pour le chemin de
validation sans gestion de version (`build-test.bat`/`build-test.sh`)
sur lequel s'appuient ces scripts d'empaquetage, et le propre README du
flasher pour le raisonnement complet derrière les scripts d'empaquetage
eux-mêmes, puisqu'il s'applique identiquement ici.

**Version :** `TESTER_VERSION` (dans `tester_config.py`, affichée dans la barre de titre, la boîte À propos, les journaux de session et les paquets de débogage) suit `MAJOR.MINOR.PATCH` et n'est augmentée que par l'étape explicite `python bump.py`. Lancer depuis les sources (`python urtc_tester.py`) et compiler (`build_exe.bat` / `build_exe.sh`) n'y touchent jamais. Voir `CHANGELOG.md` pour l'historique des versions.

## 📂 Structure du dépôt

<p align="center">
  <img src="images/repository-structure.svg" alt="Structure du dépôt URTC-TESTER" width="100%">
</p>

<details>
<summary>Version texte de l'arborescence</summary>

```text
URTC-TESTER/
├── urtc_tester.py                                     point d'entrée
├── qt_tester.py                                       le tableau Qt Quick
├── qt_tool_panel.py                                   le panneau d'un outil dessiné depuis son profil
├── tester_*.py                                        transports, moniteur, autotest, plans, télémétrie
├── advanced_protocol.py                               encodeurs purs de charges CAN
├── verify_qt_*.py                                     contrôles de bout en bout des panneaux Qt
├── urtc_can/                                          protocole, transports et mises à jour (copie)
├── urtc_ui/                                           aides d'interface (copie)
├── tests/                                             un fichier de tests par domaine
├── plans/                                             plans de test d'exemple (JSON)
├── language/                                          les huit fichiers de langue .lng
├── assets/                                            QML, bannière et icône
├── docs/                                              architecture, compilation et exécution
├── logs/                                              journaux de session (hors de Git)
├── tools/                                             contrôle de compilation et outils partagés
├── images/                                            bannière et images de ce README
├── .github/                                           workflow de CI et modèles d'issues et de pull requests
├── test.sh test.bat                                   lancent les tests
├── run.sh run.bat                                     lancent le programme
├── build-test.sh build-test.bat                       scripts de compilation et de test qui ne changent rien dans le dépôt
├── urtc.project.json                                  manifeste : version, rôle, maturité et commande de compilation
├── CHANGELOG.md                                       ce qui a changé à chaque version
├── SECURITY.md SUPPORT.md LICENSE                     politique de sécurité, assistance et licence
├── CONTRIBUTING.md CODE_OF_CONDUCT.md                 comment contribuer et code de conduite
├── .gitattributes .gitignore                          réglages Git
├── build_exe.sh build_exe.bat                         programme autonome (PyInstaller)
├── bump.py bump_version.py bump_manifest_version.py   scripts qui augmentent la version
├── requirements*.txt requirements*.lock               dépendances, avec leurs verrous
├── mypy.ini ruff.toml .coveragerc                     réglages des types, du lint et de la couverture
├── urtc_i18n.lock.json                                verrou des fichiers de langue générés
└── NOTICE LICENSE.md                                  avis de droit d'auteur et licence de la documentation
```

</details>

La liste annotée de chaque fichier source, une ligne par fichier, est dans [docs/SOURCE_MAP.md](docs/SOURCE_MAP.md).

## 🗺️ Feuille de route et limites connues

Le contrat de preuve du tester - ce qui compte comme réussi, échoué ou indéterminé, pourquoi l'absence de preuve est toujours indéterminée et jamais réussie, et pourquoi il n'accorde par lui-même aucune autorisation de flashage de firmware - est documenté dans [docs/INTEGRATION_CONTRACT.md](docs/INTEGRATION_CONTRACT.md).

- **Non testé contre du matériel réel.** Chaque élément - la couche de transport, la gestion des ID CAN et de la disposition des octets, la synchronisation du renvoi périodique (keepalive) du watchdog - a été vérifié isolément (trames simulées et, quand c'est pertinent, un vrai sous-processus pour la synchronisation), mais l'environnement qui l'a construit n'a pas d'accès USB. Traitez une première session réelle avec la même prudence que demande le README du flasher.
- **Un panneau d'outil à la fois, par conception**, et non une limitation actuelle à supprimer plus tard - voir l'introduction ci-dessus pour la raison.
- **Les couleurs globales des LED sont un remplacement direct**, pas une relecture en direct - il n'y a pas de télémétrie de ce que les LED d'état et de l'anneau affichent réellement, seulement de ce qui a été commandé en dernier.
- **L'image thermique de l'Inspection thermique est obtenue à la demande, pas en flux direct.** Lire une image complète signifie demander les 48 morceaux l'un après l'autre via CAN (dans le pire des cas, à la résolution du MLX90640/MLX90642) ; cela peut prendre plusieurs secondes, et le protocole CAN du tester n'a aucun mode d'envoi continu pour l'accélérer.
  Il faut d'abord déclencher une capture ; Lire Image Thermique attend alors jusqu'à deux secondes que le capteur signale qu'il est prêt et, s'il ne le fait pas, ne lit rien, car le firmware ne répond pas aux demandes de morceau avant cela. Le capteur installé est interrogé en premier (48 morceaux pour MLX90640/MLX90642, 12 pour MLX90641), et un morceau perdu laisse ses pixels vides au lieu de décaler le reste de l'image.
- **Exécuter l'auto-test ne couvre que 7 des 25 outils** (fer à souder,
  perceuse, laser, imprimante 3D, AOI, aspiration, sonde de balayage)
  - voir « Comment ça fonctionne » ci-dessus pour l'explication
  complète. Les 18 autres outils ne reçoivent aucune vérification
  automatisée de ce bouton ; les vérifier signifie toujours observer
  le matériel réel répondre aux commandes de son propre panneau.

## 🌍 Langues

Le README et les textes existent en anglais, espagnol, français, italien, allemand, chinois, japonais et portugais européen.

## 🔗 Projets liés

URTC est fait de dépôts indépendants, chacun avec sa version, ses tests et son README. Voici la famille, par groupes :

* **URTC Tool Platform:**
  * [URTC](https://github.com/JuanenRac/URTC) - firmware de la carte de la tête d'outil (25 profils d'outil, bootloader CAN) et référence du protocole CAN.
  * [URTC-COMMON](https://github.com/JuanenRac/URTC-COMMON) - le protocole CAN écrit une seule fois comme données (spécification, tables générées, vecteurs de conformité) et le code que les programmes partagent.
  * [URTC-FLASHER](https://github.com/JuanenRac/URTC-FLASHER) - outil de bureau qui met à jour le firmware de la carte par CAN ou par SWD/JTAG.
  * [URTC-GATEWAY](https://github.com/JuanenRac/URTC-GATEWAY) - passerelle devant le bus CAN : ne laisse passer que les identifiants d'une liste, limite leur cadence et demande une clé de session.
  * [URTC-SMART-RACK](https://github.com/JuanenRac/URTC-SMART-RACK) - logique C indépendante du matériel et protocole de commandes pour un support d'outils avec préchauffage et suivi du cycle de vie.
  * **URTC-TESTER** (ce dépôt) - tester de bureau du bus CAN en direct qui affiche les commandes et la télémétrie du profil d'outil signalé par une carte.
  * [URTC-VISION-TOOL](https://github.com/JuanenRac/URTC-VISION-TOOL) - protocole de trames de capteur en C et compagnon Python thermique/RGB pour une tête d'outil d'inspection.
  * [URTC-WEB-STUDIO](https://github.com/JuanenRac/URTC-WEB-STUDIO) - application de navigateur qui flashe et teste la carte via Web Serial et SLCAN, sans rien installer.
* **Ecosystem Operations:**
  * [URTC-DEVTOOLS](https://github.com/JuanenRac/URTC-DEVTOOLS) - les outils de dépôt communs de la famille en un ensemble versionné, avec un fichier de verrouillage qui distingue une copie modifiée d'une copie en retard.
  * [URTC-DOCS](https://github.com/JuanenRac/URTC-DOCS) - architecture, interfaces, base de sécurité et catalogue généré de l'écosystème, plus les outils qui comparent tous les dépôts.
  * [URTC-UPDATER](https://github.com/JuanenRac/URTC-UPDATER) - outil de bureau qui détecte, installe et met à jour les dépôts de la famille URTC, une action explicite à la fois.

**Projets frères (indépendants, avec la même base et les mêmes outils) :**

* **[HYDRA-UMC-DOCS](https://github.com/JuanenRac/HYDRA-UMC-DOCS)** - projet frère : le centre de documentation de HYDRA-UMC, un écosystème indépendant qui partage la base et les outils de celui-ci
* **[ARMOR-DOCS](https://github.com/JuanenRac/ARMOR-DOCS)** - projet frère : le centre de documentation d'A.R.M.O.R., l'écosystème de sécurité, lui aussi indépendant et construit sur la même base
* **[JuanenRac](https://github.com/JuanenRac/JuanenRac)** - le profil et le tableau d'état de tous les écosystèmes

## 📚 Documentation

- **[docs/WINDOW_GUIDE.md](docs/WINDOW_GUIDE.md)** — un guide de la fenêtre avec des images : la fenêtre principale, l'aide et la fenêtre de mise à jour.
- **[CONTRIBUTING.md](CONTRIBUTING.md)** — technologies utilisées et consignes de codage pour une pull request.
- **[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)** — les règles de conduite attendues dans cette communauté.
- **[SECURITY.md](SECURITY.md)** — comment signaler une vulnérabilité, et les véritables priorités de sécurité de ce projet.
- **[SUPPORT.md](SUPPORT.md)** — où poser des questions et signaler des bugs.
- **[LICENSE.md](LICENSE.md)** — la licence propre de ce projet.

## 🤝 Contribuer et communauté

* Avant une pull request, lancez `URTC_CI=1 python tools/ci_validate.py` : il doit réussir. Voir [CONTRIBUTING.md](CONTRIBUTING.md) et le [code de conduite](CODE_OF_CONDUCT.md).
* Le README existe en huit langues : une modification du texte se fait dans les huit fichiers, et les sections partagées avec d'autres dépôts sont écrites par `tools/readme_sections.py` d'URTC-COMMON.
* Un changement du protocole CAN commence dans URTC-COMMON (`spec/can_protocol.json`) et arrive dans ce dépôt par la copie vérifiée.
* Ne décrivez pas comme fonctionnant sur une carte ce qui a seulement été compilé.
* Signalez une vulnérabilité en privé : [SECURITY.md](SECURITY.md). Questions, idées et rapports : electrohobby3d@gmail.com ([SUPPORT.md](SUPPORT.md)).

## 👤 AUTEUR

**JuanenRac** (Electro Hobby 3D)
📧 electrohobby3d@gmail.com
📺 [youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## 📜 LICENCE

Licence : **GPL-3.0-or-later** pour le code source, **CC BY-SA 4.0** pour cette
documentation - voir `LICENSE` dans ce dépôt, ou la section « Licence
et avis de droit d'auteur » à la fin de ce document.

URTC Tester est (c) 2026 JuanenRac (Electro Hobby 3D). Cet avis doit
être inclus dans toute distribution de ce projet ou de ses travaux
dérivés.

Ce projet consiste en du code source et sa propre documentation,
disponibles sous des licences différentes - chacune adaptée à ce
qu'elle couvre réellement :

1. Le code source (`urtc_tester.py` et chaque module `tester_*.py`) et
   tout binaire construit à partir de celui-ci via
   `build_exe.bat`/`build_exe.sh` sont disponibles sous la
   **GNU General Public License v3.0 or later (GPL-3.0-or-later)**. Texte complet sur
   https://www.gnu.org/licenses/gpl-3.0.html.

2. La documentation (ce README et ses propres traductions -
   `README_spa.md`, `README_ita.md`, `README_fra.md`, `README_deu.md`,
   `README_zho.md`, `README_jpn.md`, `README_por.md` et les guides de `docs/`)
   est disponible sous **Creative Commons Attribution-ShareAlike 4.0
   International (CC BY-SA 4.0)**. Texte complet sur
   https://creativecommons.org/licenses/by-sa/4.0/.

Le tester est le compagnon de diagnostic en direct du bus CAN du projet [URTC (Universal Robot Tool Controller)](https://github.com/JuanenRac/URTC) - voir le dépôt de ce projet pour le firmware de la carte, les conceptions matérielles et la documentation complète du protocole contre lequel le tester est éprouvé. Le firmware d'URTC est sous GPL-3.0-or-later et ses conceptions matérielles sous CERN-OHL-S v2 ; la licence du tester ne s'étend pas à ce projet séparé, et inversement. Une alternative basée sur le web, de portée comparable, existe aussi : [URTC Web Studio](https://github.com/JuanenRac/URTC-WEB-STUDIO).

Si vous construisez sur ce projet, gardez la séparation des licences à
l'esprit : les modifications de code devraient rester GPL-3.0-or-later, les
dérivés de documentation devraient rester CC BY-SA - chacun avec une
attribution à ce projet et son auteur.
