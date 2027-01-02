# Changelog

All notable changes to this project are documented here.

## [Unreleased]

- The copies of the shared tools of URTC-DEVTOOLS are current: a check that did not run is not a pass (`build-test` ends with 75), a git that never answers no longer hangs the check of the translations, and the manifest facts read the CI workflows better.
- The copy of the shared CAN vectors is current.
- - The shared code and texts copied from URTC-COMMON are up to date with its latest changes.

### Fixed

- **STOP ALL is in sight:** the button is in the header bar, which does not scroll, and F12 stops everything from anywhere in the window, a question on top included.

- **The repeated hand written frame is the one that was confirmed:** what is typed afterwards is not sent, and a send that fails ends the repetition and is said.

- **The thermal view asks which sensor is fitted** before it reads it.

- **The optional functions are read before they are written,** and disconnecting forgets what the board had said.

- **The packaged program ships the test plans,** and they are listed together with your own.

- **Building no longer empties the output folder:** only the files the build itself makes are replaced.

- **A damaged settings file is kept:** a copy is put aside, the log says so, and it is not overwritten.

- **The documentation matches the program:** the confirmation when the power of a tool that is on changes (10 % by default, up or down), the session export (there is no automatic session log) and where STOP ALL is.

### Changed

- **Level of evidence: tried on a bench.** The README, the project manifest and the list of limitations say so.

## [0.6.8] - Safe STOP ALL, refused adapters and data kept across updates

### Fixed

- **The README states the current number of tests (1491).**

- **An adapter that does not transmit is heard:** STOP ALL sends the offs again when a serial adapter refused them, and says so when they never got out. A serial channel the adapter does not open is an error, refused frames are said, a stuck adapter no longer blocks every send, and an unplugged one gives a clear error.

- **An update no longer leaves your data behind:** the settings, your own identifiers, the logs and the test plans now live in a data folder that stays when the program updates itself; what earlier versions kept next to themselves is brought over the first time.

- **A warning before the electromagnet drops what it holds:** disconnecting, changing the tool profile or closing the window while the coil is energised asks first; STOP ALL stays one press away.

- **Reading with no wait reads, and a clear-error order never lifts a latched stop:** the copy of the shared code is up to date.

- **The simulated rack switches a heater off whatever the sequence number of the order says:** an order of 0 that looked like a repeat or an old frame (a sender that restarted and counts again from the start) was acknowledged and dropped. It is applied now, the recorded sequence number stays,.

- **STOP ALL also ends what would switch an output on again:** it cancels the test plan that is running (only offs go out afterwards) and turns off the repeated hand written frame, the tool panel forgets what it had on (moving a control sends nothing), and the window of a plan question has its own stop button.

- **With several heads STOP ALL reaches every one:** it sends the safe stop of the multi-head extension, so no head needs to be selected. When a switch-off does not get out, the window says so.

- **Switching one output off needs only the connection:** the safe off of each repeated command, the release of the electromagnet, the motion stop and the check boxes of the panel work while the program is busy or the profile no longer matches.

- **Disconnecting and changing the tool switch every output off:** also the ones the firmware has no watchdog for.

- **The pictures of the window are taken again:** they showed an earlier version of the program; they are drawn by the capture tool of the repository with made-up data.

## [0.6.7] - Plain digits only for command values and trace time stamps

- **The shared copies are those of URTC-COMMON 0.3.9:** the version of the shared package in `urtc_can/` and the compatibility table in `docs/` are copied again with the tool.

- **The shared evidence and update modules are refreshed:** `urtc_can/evidence.py` and `urtc_can/update_service.py` are copied again from URTC-COMMON with the tool, so the time, the version and the package name of an evidence record are read as plain ASCII with no trailing line break. The lock file is rewritten with them; no hand edits.

- **A command value and the raw bytes of the SPI passthrough take plain digits only:** `bounded_int`, `clamp_for_display`, the field reader of the command deck and `spi_passthrough_frame` read the text with `int()`, which also accepts a digit group with an underscore (`1_0`, `f_f`) and the digits of other scripts; both are now refused like any other malformed value, and the readings that were already accepted (blanks, a sign, `0x` bytes, a float) are unchanged.

- **The time stamp of an exported trace takes plain digits only:** `parse_ts_to_seconds` read each field with `int()`, which also accepts a sign, blanks, underscores and digits of other scripts, so a stamp such as `10:00:00.-250` gave a time before its own second. A field is now ASCII digits or the stamp is not readable (the row then falls back to the ten-millisecond spacing, as before). Tests in `tests/test_trace_export_edges.py`, which also cover the stamp limits, the offsets, the spacing of the bytes, the empty trace and the exact lines of the two formats.

- **The shared update module is refreshed:** `urtc_can/self_update.py` is copied again from URTC-COMMON with the tool, so the stricter version pattern (anchored at the end of the text) and the size check (a boolean is not a size) reach this tool. The lock file is rewritten with it; no hand edits.

- **The README states the current number of tests:** the badge, the At a glance row and the text of the eight README files say 1477, the number the suite collects.

## [0.6.6] - Tests of the limits of the CAN protocol and current shared copies

### Added

- **Tests of the limits of the CAN protocol:** every command value one step outside its range is refused and never clamped into a frame, directions and families must be exactly the documented ones, every answer cut short is read as no answer, each family of keep-alive carries the frame that switches its tool off, and the random inputs use a fixed seed (`tests/test_protocol_boundaries.py`).

### Changed

- **The test launchers carry the licence line:** `test.sh` and `test.bat` are taken again from the shared tools, with the same header as in the other family; `tools/devtools.lock.json` holds the new hashes.

- The README now starts with the name and e-mail of the author.

- **The copies of the table of versions are current:** taken again from the shared code after the latest releases.

- **The copies of the table of versions are current:** taken again from the shared code after the latest releases.

- **The copies of the table of versions are current:** taken again from the shared code after the latest releases.

- **The copies of the shared code are taken from URTC-COMMON 0.3.8:** the compatibility table and the files of `urtc_can/` are current.

- **The copy of the compatibility table is current:** `docs/COMPATIBILITY.md` is taken again from URTC-COMMON, with the versions the repositories of the family are at.

## [0.6.5] - Evidence files of every run kept and the first start of an update protected

- **An update installed while the program runs keeps its first-start protection:** the launcher of `urtc_can/` is refreshed from URTC-COMMON, so closing the old release no longer drops the protection of the first start of the new one.

- **Two runs in the same second no longer overwrite each other:** the log, the result record and the evidence record of a plan get a number at the end of their name when a file of that name is already there (two boards tested into one folder, or two quick runs).

- **An output folder that cannot be written is not reported as a failed board:** the command line now says why it could not write the log and the record, and ends with status 3 (the test could not be carried out) instead of stopping with an error dump and status 1.

- **A recorded trace with an absurd number is read past that line:** a length or a time with hundreds of digits refuses that line only, where the length stopped the whole replay.

- **More tests of edges and cuts:** damaged plan files and traces (fixed seed), a link lost at every point of a plan that heats, and the trace player under irregular clocks and pauses.

- **Every source file names its author and contact address:** the header of the source files, scripts and workflows carries `Copyright (C) 2026 JuanenRac (Electro Hobby 3D)` with the address (only that line changes; code of other makers, generated files and the copies of the shared code are left as they are), and `tools/ci_validate.py` runs the new `tools/_file_headers.py`, which fails when a file lacks it (`--fix` writes it). Tests in `tests/test_file_headers.py`.

- **The copies of the shared code are current:** `docs/COMPATIBILITY.md` and the version file of `urtc_can/` are refreshed from URTC-COMMON 0.3.7, so the table names the next tool head firmware and the comparison with the shared code passes.

- **The README states the current number of tests:** the badge, the At a glance row and the Testing sentence of the eight README files say 1247, the number the suite collects.

- **The lock of the shared development tools lists the profile path check:** `tools/devtools.lock.json` carries the line of `tools/_profile_paths.py`, now one of the shared files, so the check of the shared tools finds an edited copy of it.

- **The lock of the shared development tools follows URTC-DEVTOOLS 0.1.1:** `tools/devtools.lock.json` names the new version and no longer lists `dashboard-dispatch.yml`, which is not a shared file any more.

- **The copy of the compatibility table is current:** `docs/COMPATIBILITY.md` (and `compat.json` where the repository carries it) is refreshed from URTC-COMMON, so it lists the present versions of the tools.

## [0.6.4] - No scheduled triggers and a lock file free of local folder paths

- **No workflow runs on a timer any more:** the scheduled triggers (and the notice sent to the central dashboard, where there was one) are removed, so GitHub Actions only works on the software of this repository when it changes or when a person starts it.

- **The lock file no longer names a folder of the computer that wrote it:** the `-c` constraints line of `requirements.lock` is now `-c constraints.txt` instead of a path into a user profile (the pins and hashes are unchanged), and `tools/ci_validate.py` runs the new `tools/_profile_paths.py`, which fails when a versioned text file holds such a path (`C:/Users/<name>/...`, with backslashes or seen from WSL); placeholders such as `x` or `<workspace-root>` are fine. Tests in `tests/test_profile_paths.py`.

## [0.6.3] - Current shared code, with its copies checked in the CI

- **Current copies of the shared code:** they are those of version 0.3.6 of the shared code.

- **Current copy of the compatibility table:** it names the shared code the firmware and the gateway now carry.

- **Current copy of the shared protocol code:** it describes the signed downgrade order on `0x7FD` and the check of a thermal chunk on `0x254`/`0x255`. Nothing this program sends changes.

- **The compatibility table names the shared code each program really runs:** the Shared

code column of the copy in `docs/` now follows the copy of the protocol code of each project.

- **The check that the copies of the shared code are current now runs in the CI:** it was skipped on every run because the shared repository was not checked out there. Every job that runs the tests fetches it first, and on a runner its absence is a failure.
- **The tool profile of the crimping actuator labels the 10 A of the TMC5160A as a design aim**, not as a measured rating (copy of the shared tool table).

## [0.6.2] - Current shared code and safer handling of damaged files

- **Current copies of the compatibility table and of the release notes tool:** the notes of a release are now refused when the table names another version of this project than the one released.

- **The shared stop-following rule names 0x002 for the silence announcement of the master**, the identifier the heads listen on, instead of 0x003. Refreshed copy only; nothing is sent by this tool.

- **A history file that cannot be written no longer turns a finished update step into an error:** the shared update code is current again.

- **The copy of the shared code takes damaged files and odd values without a traceback:** a deeply nested file, a release listing whose assets are not a list, a digit such as a superscript or a very long number in the node filter or in a number field, an evidence record with a value of the wrong type or half of a Unicode pair, and a simulator configuration that is not an object are refused or skipped.

- **Damaged files no longer end in an unhandled error:** a `config.json` or a list of own identifier names with an enormous number or deep nesting is read as empty (the tool did not start with it), and a plan or a result record of that kind is refused with its message. Tests added.

## [0.6.1] - Current copies of the shared code, bus-fault verdict tests and the pre-heat reply text

- **The copy of the shared rack model is current:** the simulated rack applies the order that switches a heater off (target 0) at once, even inside the interval between commands, like the rack firmware.

- **The copy of the compatibility table is current again:** the copy in `docs/` follows the table of versions of the shared code, with the current version of the updater, the smart rack and the vision tool.

- **A faulty bus can only make a verdict worse, and the tests now say so:** under seeded bus scenarios (frames lost, repeated, reordered, delayed, cut short, a silent head, a refused command) the plan outcome, the steps and the exit status always agree, a plan that passed has the answers of the head in its log, and a plan that asks for a version the head does not have never passes. Simulation only; 61 more tests.

- **The copy of the shared CAN code is current:** the follow-the-stop-frame module is the one of the shared repository again.

- **Copies of the shared code are current:** The copy of the compatibility table in `docs/` is current again (shared code 0.3.2 for the web studio).

- **The copy of the compatibility table is current again:** it lists the current versions of the gateway and the tester.

- **The language files take the text of the new pre-heat reply reason:** the reply of a rack slot refused by the longest pre-heat has its text from the shared catalog, in the eight languages.

## [0.6.0] - Plans, traces and waiting steps that keep every frame

- **A step that waits for a frame no longer misses it after a long run of traffic:** the buffer of the frames of a plan is cut when it holds more than 2000, and the position where a step had stopped looking was counted in the old buffer, so the frames that came right after the cut were never looked at and `expect_frame` (or a query waiting for its answer) could fail with a frame on the bus. Positions are now counted from the start of the run.

- A test plan never sends the heater PID settings (0x1B9) or the bootloader frames 0x7E9-0x7EF, whatever `plan_dangerous_ids` says.

- **The README says which identifiers a plan never sends and which it asks about:** it said both that bootloader and configuration frames are never sent and that the operator is asked before them.

- **The compatibility table is current:** `docs/COMPATIBILITY.md` is the current copy of URTC-COMMON; the old one named versions of long ago.

- **A trace with a damaged line is still replayed:** a time that is not a number, or a last line cut in the middle of a byte, ended the load with an error (the command line with `--transport replay` stopped, the replay of the window did not handle a bad time). The line is now left out, and a trace saved with a byte-order mark keeps its first frame. Checked by host tests.

## [0.5.9] - Readable safety labels and clear messages for cut downloads and damaged files

- **A check or a download of an update cut in the middle is reported:** an incomplete answer ended the worker with an error nobody handled and the window stayed busy. A damaged `current.txt` or history of the updates no longer raises (the copy of the common library follows).
- **The list of tool profiles gives way in a short window:** at the smallest height it ran out of its panel and the note under it could not be seen.
- **The labels of the safety switch and of many check boxes are readable again:** the style of the window wrote them in black on the dark panels, so the listen-only switch, the laser interlock, the optional functions of a head, the replay and monitor options and the check boxes of the generic tool panel could barely be seen. A test loads the window and refuses a dark label.

- **A hand-edited or damaged file is a message and not a crash:** a test plan whose step has a list where a word or a tool number is expected, or an identifier written with a leading zero such as `010`, used to end in a traceback; so did a saved safety record whose CSV cannot be read. A tool number that is not a whole number is now refused.
- **Files saved with a byte-order mark are read:** test plans, `config.json`, the custom identifier names and the language files, as some Windows editors write them. Before, a plan was refused and the settings were silently ignored.

## [0.5.8] - Version rule command, configurable master silence and window layout fixes

- **The pictures of the window are taken again** for the README and for the window guide in the eight languages, on the current window.

- **No control of the window ends beyond its right edge:** rows that could not wrap (the optional functions of a tool head and the silence of the master of the emergency stop) made the whole column wider than the window even on a full screen, so buttons such as STOP were partly or wholly out of sight. They wrap now, and a headless test loads the window in the eight languages and fails when a control is cut off.

- **The picture tool writes where it is told:** a relative `--out` of `tools/capture_screens.py` was read inside the temporary folder of the run, so the run passed and the folder of the caller stayed empty.

- **A headless command reads and changes the stored version rule of a main bootloader:** `--headless version-rule` asks how an image without a patch number is read; `version-rule FILE` sends a signed command made elsewhere (the tester holds no key). A bootloader without the feature, the default of the firmware, answers nothing and the command says so. Nothing else of the tester changes. Not tried on a board.

- **The optional functions panel reads and writes the silence of the master of the emergency stop:** a field for the milliseconds (0 for the default of 100 ms, otherwise 40 to 500) with a button that reads the silence in force and the stored one (it writes nothing) and a button that writes it after the usual confirmation. The write uses the eight-byte form of `0x1AE`, asks the head for its stored state first and carries over the switches of both bytes; a value outside the limits is refused before anything is sent, a head that does not keep the value is reported, and a head with an older firmware is told so and left alone. The texts are in the eight languages and the copy of the shared library follows the current one. Nothing of it has run on a real board.

- **The copy of the stop following knows the configurable silence of the master:** `estop_follow.Node(alive_timeout_ms)`, `resolve_timeout` and `effective_timeout` and the limits 40 and 500 ms come with the refreshed copy of the shared library; the default stays 100 ms, a value outside the limits is rejected and the master can only lower the timeout. The virtual board takes `estop_alive_timeout_ms`.

## [0.5.7] - Plan safety choice, optional-function switches, repeated-command failures and shared update fixes

- **The copy of the shared update module refuses a rollback to a damaged release:** going back to the previous version first checks that release (its `app_info.json` and the file it names to run); a missing or unusable one is refused with a clear message, in the eight languages, and nothing is changed.
- **The stated test count is corrected:** the badge, the table and the testing section of the README in the eight languages give the number the suite has now.
- **The deck offers the switch that lets the end of an update of a slave board be accepted while a tool is active:** the box shows only for a head that says it has the bit, starts unticked, goes through the usual confirmation of a write to the board and writes a line to the session log when it is turned on. Unlike the host-only switch it does not need the communication watchdog. Tests cover the frame, the names, the box and the texts in the eight languages.
- **The copy of the common library moves to 0.2.9 and the texts of the catalog are regenerated:** the shared CAN modules and the language files follow the current URTC-COMMON.
- **The copy of URTC-COMMON brings the switch that lets an update of a slave board end while a tool is active (the switch stays off):** the generated protocol now names the extended feature bit `ALLOW_UPDATE_ACTIVE_ACTUATOR` (0x02) and its description. Nothing changes on the bus: the tester never sets the bit.

- **The choice of what a plan does with a dangerous identifier is in the tester deck and asks first by default:** a list under the signing box changes `plan_dangerous_ids` (send it, ask me first, refuse it) and takes effect at once; the label and the three words are in the eight languages. A plan that sends the persistent PID setting, the clearing of an error or the bootloader selection with nobody to ask now stops with the message that a person has to confirm. Tested with the three words, an unknown word that is ignored, and the texts in the eight languages.

- **A test plan can ask before it sends an identifier that changes what the board is, or refuse it:** the setting `plan_dangerous_ids` in `urtc_config.json` (`confirm` by default, which asks the operator first; `allow` sends it as plans used to and `refuse` never sends it; any other word counts as `refuse`) applies the same rule as the gateway to the `send` steps of a plan (the bootloader, the update of the expansion slave, the erase of the saved state, the settings that are kept). The two texts are in the eight languages. Tested with the three values, a question that is never judged, the answer of the operator and nobody to ask.

- **The launcher can require a minimum duration of a first start:** the copy of the shared launcher is brought up to date; with `URTC_UPDATE_FIRST_START_MIN_S` set to a number of seconds above zero, a newly installed release that ends with code 0 before that time is not taken as a good first start. Zero (the default) keeps the behaviour as it was.

- **A repeated command that stops being sent is counted and named in the log:** the scheduler keeps a failure count per key and the `KEEPALIVE_FAILED` line carries the identifier and the count, so the error a head latches after its watchdog can be tied to the command that stopped. Tested with a transport that fails.

- **The optional functions have the second byte of the switch map, with the switch that makes the communication watchdog count only frames of the host side (off, as every switch):** the query asks for the six-byte answer; a head that answers with six bytes shows the new box (enabled only with the communication watchdog) and is written with the six-byte form, an older head with three bytes is written with the five-byte form as before. The text of the switch is in the eight languages.
- **The security note of the README describes the Ed25519 bootloader:** the main bootloader checks the image against a table of public keys and holds no secret, official releases are signed with the release image-signing key and bench builds trust the public development key; the note no longer speaks of a shared-key HMAC. The eight languages follow.

- **A switch for the head to follow the emergency stop of the stack sits with the other optional functions (off, as every switch):** the panel of optional functions has a check box for `ESTOP_FOLLOW` (bit 128 of the mask written with `0x1AE`; the mask can now reach `0xFF`), it is not ticked on opening, and a head that was never written has it off. With it on, a head stops on the stop frame `0x001` and when the master of the stop falls silent; the two new reasons of an error, `ESTOP` and `ESTOP_SILENCE`, have their text in the eight languages and the clear-error button never lifts them. The copy of URTC-COMMON now brings the stop-following logic of the virtual board, so the simulated head obeys the frame when the switch is on. Tested against the virtual board; not tried on a board.
- **The texts of the heater PID and of the board version follow the shared catalog:** German now says "Heizungs-PID" and "Heizungsausgang" (the catalog and the glossary said "Heizer" in four texts and "Heizung" everywhere else), French says "firmware" in the board version line (as in the other 100 texts), and the Chinese README writes the firmware image as "镜像" like the program.

## [0.5.6] - Clear-error button, bus speed shown, closed-loop repeated commands and README readings

- **The Spanish README carries the current wording of the shared sections:** one sentence of the shared block was behind the corrected text of the common repository.

- **The Spanish, German, French and European Portuguese README were read sentence by sentence:** words left from English (exerciser, payload, setpoint, widget, jumper, watchdog, driver) are worded in the language of the page and the program is called a tester in every language.

- **The Spanish, German, French and European Portuguese README were read for register and wording:** the programs are called the same way in every language (tester, updater, Web Studio), calques, straight quotes and words of another language were corrected, and the Related Projects section follows the shared texts.

- **A button lifts the latched error of a head, and the three new switches are next to the other optional functions:** "Clear error" sends the command `0x1B2` and writes what the head answers: that it lifted the error, or why it did not (the switch is off, there was no error, the error cannot be lifted by command, the tool is not below 50 C or its temperature is unknown, an actuator is not at zero), and, while the error stays, why it was latched (thermal, sensor, no valid tool, communication watchdog, fan stall, stepper silence, electromagnet release). The panel of optional functions gained the switches of the clear-error command, of the communication watchdog of the steppers and the electromagnet, and of the electromagnet release (it needs the watchdog); all three are off on a head that was never written, and a change acts after the next power-up. The button asks before it sends unless `clear_error.confirm` of `config.json` is exactly `false`. Tested against the virtual board, which answers with the decisions of the firmware; not tried on a board.

- **The Chinese texts say "flashing" with one word:** the texts of the program and the README use 刷写 for flashing a firmware image, over the bus or with a probe, instead of mixing it with 烧录 and 烧写; the texts come from the shared catalog.

- **The window fits the screen it opens on and stays resizable:** the Qt Quick window used to open at a fixed 1440 x 900 with a minimum of 1080 x 680, which hung off the edge of a small laptop screen. It now opens at the configured size but never larger than a fraction (95 % by default) of the free area of its screen, and its minimum is lowered to that size when the screen is smaller; it can still be made larger or smaller by hand. The sizes are the `window` section of `config.json` (`width`, `height`, `min_width`, `min_height`, `screen_fraction`; a value outside its bounds keeps its default). Tested on the settings and the geometry, and with the real deck loaded offscreen on a 1024 x 600 screen (opens inside it, grows, shrinks, draws at the size it has).

- **The keepalive of the printer heater can use the frame of 2 bytes of 0x170, which leaves the extruder alone:** the frame of 6 bytes with 0 steps stops the extruder, so the keepalive of a heater that is on cancelled every move of the extruder every 150 ms. With `keepalive.printer_heater_only_frame` set to true in `config.json` the keepalive sends the setpoint alone; the default is off, because a head whose firmware does not know the short frame would let its watchdog cut the heater. The safe-off frame stays the long one, which also stops the extruder.

- **The repeated commands are tested in a closed loop with a simulated iron whose watchdog is 250 ms:** every interval the settings accept (20 to 200 ms) is run on a virtual clock with one to eight commands sharing the one thread and a generous bus time per frame; the iron never loses its target and no command is silent for the watchdog time. A period above 200 ms is run as a control and does lose the target, so the green result is not an artefact of the model. The load of the bus at the fastest interval is also checked. Simulation only: a bench run with a real head is still the proof.

- **The long narrative comments of the tester are shortened:** the comment blocks and docstrings that told the history of a decision in ten or twenty lines (the separate waiter table of the bus monitor, the bus-load estimate, the custom frame flag, the telemetry watch, the direction check of the motion command, the built-in names of the identifiers) now say what the code does and why in two or three lines. No behaviour changes.

## [0.5.5] - The tester opens the bus at 1 Mbit/s, recognises mixed speeds by their symptoms and asks again before a tool that is on goes up too far

- **The black box record is tested over generated inputs with a fixed seed:** what the firmware builds is read back with every count and write index, a flipped bit anywhere in a record is refused, random bytes are never a record, a saved JSON or CSV file reads back exactly, and a damaged or cut file is refused with the error of the module and never another.

- **A bus that mixes speeds is recognised by its symptoms:** a head at another speed cannot be heard, so the protocol gains nothing from it declaring its speed; the tester warns when the heads that are heard show error counters or a bus-off (health frame `0x1B8`), when a search at every speed finds nobody, or when a head known to be built for 500 kbit/s is on the bus. `bus_health` in `config.json` sets the thresholds (`tec_warn`, `rec_warn`, `bus_off_warn`, `legacy_heads`). The four texts are in the eight languages. The window judges the health frames that go by while it polls the board, so the warning appears by itself. Tested with the virtual bus; nothing has run on a real one.

- **The tester opens the bus at 1 Mbit/s, the speed of the tool heads:** the default speed of the adapter, of the bus load and of the command line is the `BITRATE` of the shared specification, the search for the speed of a bus tries 1 Mbit/s first and 500 kbit/s second, and an unknown label gives the default. **Compatibility note:** every board and adapter of one bus must run at the same speed (the default is now 1 Mbit/s; early boards run at 500 kbit/s), the trunk should stay under about 25 m at 1 Mbit/s with short stubs and a 120 ohm termination at each end.

- **The title of the advanced flying probe panel is translated in German, French and Italian:** it was left in English ("Advanced") in those three languages.

- **The shared document policy check is refreshed:** `tools/_doc_policy.py` and `tools/ci_validate.py` are the current copies, which also fail when a build script changes a version and when a script switches into a virtual environment instead of running its python directly. The run scripts run the python of the virtual environment directly.

- **A tool that is on asks again before it goes up too far:** a tool whose command repeats (a heater, a drill, the laser) takes the value confirmed when it was switched on; raising it by more than 20 % over that value goes through the deck's confirmation first (lowering never asks, and a drag in small steps cannot creep past the limit). `power_guard` in `config.json` sets the percentage (`rise_percent`, a whole number from 0 to 500) and the switch (`enabled`, on by default). Tested with the fake host; nothing has run against a real board.

- **The package tool signs the package the Windows build makes:** `tools/make_update_package.py sign PACKAGE` (the copy of URTC-COMMON's tool, refreshed) signs the very bytes of the `.zip` that the manual Windows build in Actions packs without a key, after checking that the `app_info.json` inside agrees with the name of the file, and writes `PACKAGE.sha256` and `PACKAGE.sig` next to it; it then runs the same check the program runs. The package is never rewritten, so the attestation of the build still describes the bytes that are signed. A test checks that the companions are byte for byte the ones a signed build writes.

- **`--headless image-info FILE` reads the header inside a firmware image:** it prints the hardware, version, length and CRC-32 the image states and what the compatibility switch decides (`--policy accept|warn|require`, default `warn`; `--hardware` names the board it must be for; `--json`); a header that does not hold, an unsealed slot and a stamped `.urimg` file are refused whatever the switch says. It opens no bus.

- **The coverage of the continuous check is the coverage of the own code:** the copies of the shared module (`urtc_can` and `urtc_ui`, whose locks list every file) are measured where they come from and no longer here, and the floor goes from 73 to the value that is measured, 85.
- **The search for the bit rate of a bus is tested against modelled buses:** the order of the rates, a live bus found while listening, a live bus that does not answer (nothing is transmitted at any other rate), an idle bus found by asking, an adapter that fails to open or to close, rates that are not known, and the callbacks.

- **The tester reads and shows the bus speed that the heads declare:** heads of protocol version 2 state in their identity frame (`0x1BB`) the bit rate they were built for; the window keeps the last identity frames that go by while it polls the board, shows the declared speed next to the bus status (or says that the head declares nothing, as the heads of older firmware do) and writes it to the log. Two different declared speeds are a mixed bus for certain and are warned first; for a head that declares nothing the warnings by symptoms stay as they were. The shared copies (`urtc_can`, the vectors and the language files) are refreshed from the new specification, with three texts in the eight languages. Tested with the virtual frames and the poll of the window; not tried against a bus with real heads.

- **The file of settings is tested at its edges:** a missing, broken or foreign file reads as empty, saving merges and leaves no temporary file, a failed write keeps the old file, every number read from it (self-test limits, keepalive interval, power guard) takes its bounds and nothing outside them, also over inputs generated with a fixed seed.

- **A tool that is on asks again after a change of more than 10 %, up or down:** the percentage of `power_guard` in `config.json` (`rise_percent`) is 10 by default instead of 20; a smaller change goes through, a bigger one, rise or fall, asks for confirmation first, switching off never asks, and the file can set another value. Tested with the fake host; nothing has run against a real board.

## [0.5.4] - The Spanish texts say "grabar" and "velocidad de bus": the calques "flashear", "flasheo" and "bitrate" are replaced in the window, the guide, the Spanish README and the shared sections, with the gender of the sentence... (and 7 more changes)

- **The Spanish texts say "grabar" and "velocidad de bus":** the calques "flashear", "flasheo" and "bitrate" are replaced in the window, the guide, the Spanish README and the shared sections, with the gender of the sentence corrected, so the README names what the window shows.

- **The manifest says which version of the shared contracts it needs:** `min_common` in `urtc.project.json` is the oldest version of URTC-COMMON among the copies this repository carries, the value the updater compares with what is installed (a warning only). `tools/min_common.py` of URTC-COMMON checks it and a new copy brings it up to date.

- **The Portuguese README names the screens as the application does:** the section and button names that were left in English (Detect, Tool Controls, Global Controls, Expansion Board, Persistence F-RAM, SPI passthrough, DIAG0 level, MLX9064x sensor variant, Run Self-Test, Export Debug Bundle, Custom CAN Frame, Raw Bus Monitor, Query, Connect, Export .trc/.asc) now use the words of the Portuguese language file.

- **The deck reads the registers a HardFault left:** a new button asks the board (`0x1BC`) for the crash record that a firmware built with the crash capture keeps across the watchdog reset (`0x1BD`, six frames, 48 bytes with a CRC-32) and saves it as JSON in the logs folder with the registers in hexadecimal and the causes in words (precise data bus error, invalid state, forced hard fault, the cause of the reset). A firmware without the capture does not answer, which the deck reports as an error; a record with a wrong checksum, version or size is refused, never completed with guessed bytes. The texts are in the eight languages and the shared module `crash_dump` is a copy of URTC-COMMON.

- **The Portuguese README uses "trama" for a CAN frame everywhere,** as the application's own Portuguese texts do (it mixed "frame" and "trama").

- **The repeated commands are configurable:** `keepalive` in `config.json` takes `interval_ms` (a whole number from 20 to 200, one period for every command the firmware drops again if it is not refreshed) and `single_io_thread` (true repeats all of them from one shared thread, one frame at a time, instead of one thread each; off by default). A value outside those limits keeps the default of its field. New tests cover the limits, the scheduler (order, periods, a failing command, replacement, cancel, the thread) and the deck in both modes.
- **The bytes of a frame are separated by a space in the exported `.trc` and `.asc`:** `01 02 FF` instead of `0102FF`, as PCAN-View and CANalyzer write them; an empty frame has no trailing space and a text that is not whole bytes is kept as it came.
- **The copies of the shared repository are refreshed:** the generated protocol module, the user-interface helpers, the vectors and the signature file name table (`.imgsig`) are at the current version again.

## [0.5.3] - A trace that runs past midnight keeps counting forward: the time offsets of an exported .trc or .asc no longer turn negative when the clock of the monitor goes from 23:59 to 00:00 between two frames. The copy of the shared... (and 3 more changes)

- **A trace that runs past midnight keeps counting forward:** the time offsets of an exported `.trc` or `.asc` no longer turn negative when the clock of the monitor goes from 23:59 to 00:00 between two frames. The copy of the shared transports also holds the simulated bootloader's handling of a start frame cut short.

- **Refreshed copy of the shared protocol and virtual bootloader:** the notes on the signed rotation command and the virtual bootloader that announces its signing keys.

- **The copy of the CAN protocol (generated module and conformance vectors) is refreshed:** it now includes the key rotation status frames (operation `05` of `0x7EA` and its seven-byte answer on `0x7EB`). Nothing in this program sends or needs them yet.

- **The repository check compares the manifest with what can be computed:** `tools/ci_validate.py` now also runs the shared `tools/sync_manifests.py` offline, which compares the shipped version, the newest released heading of this changelog, the presence of tests and the claimed level of evidence with the manifest. It is part of the shared set of tools, so the copy is pinned by the lock.

## [0.5.2] - The deck can draw the panel of the selected tool from its profile: a switch under the advanced controls shows ToolPanelView.qml, one generic view for the controls (number, range, list, check box, hexadecimal word), the... (and 3 more changes)

- **The deck can draw the panel of the selected tool from its profile:** a switch under the advanced controls shows `ToolPanelView.qml`, one generic view for the controls (number, range, list, check box, hexadecimal word), the buttons, the commands that repeat while they are on (through the same watchdog that sends the stop frame), the latched outputs, the questions to the board, the picture pulled in chunks and the live readings. `qt_tool_panel.py` holds the values and the gates (the profile gate for a command, a free bus for a question) on top of the model without a screen that was already tested. The confirmation of the deck stands in front of every command that asks for one.
- **The texts of the generic panel are in the eight languages:** the panel texts of the shared catalog (`PANEL_*`) and the labels of the view are generated into the language files.
- **Tests of the panel:** 13 new tests (values held to their ranges, refused without the gate, frames of the commands, the repeat that follows its control, the readings, a question and a picture over a fake bus) and a load of the view offscreen for every kind of panel without a QML error.
- **The text helpers and the simulated soldering iron are tested:** 87 new tests cover the identifier, frame, bitrate, size, duration and uptime text (every spelling it reads, every value it refuses) and the iron of the virtual board (the parameter file and its fall-backs, the heating curve, the ceiling of the target, the watchdog that lets the target lapse, the anti-windup and the telemetry frame); the coverage floor of the CI follows the measurement (74 %), from 65 % to 73 %.

## [0.5.1] - The full build check compiles only on CI or when allowed: tools/buildtest.py prints BUILDTEST=SKIPPED (exit status 2) for the stacks that compile unless it runs on a CI runner or ALLOWLOCALBUILD=1 says so; the light check is... (and 7 more changes)

- **The full build check compiles only on CI or when allowed:** `tools/build_test.py` prints `BUILD_TEST=SKIPPED` (exit status 2) for the stacks that compile unless it runs on a CI runner or `ALLOW_LOCAL_BUILD=1` says so; the light check is not locked.

- **The virtual board refuses to compile on a plain PC:** the copy of the shared virtual board carries the lock on local builds (a CI runner, or `ALLOW_LOCAL_BUILD=1`, may build).

- **The copy of the shared protocol and vectors is refreshed again:** the identifiers follow the new frames of the bootloader (`0x7EE`, `0x7EF`), so the comparison of the copies passes.
- **The build check of the repository is one text for the whole family, with a light mode that CI runs:** `tools/build_test.py` is the same file in every repository of the family (taken from the shared set); what used to differ between its seven variants is data in an optional `tools/build_test.json`. `python tools/build_test.py --check` looks at the manifest, the stack and the files the full check needs and compiles the Python sources, builds and runs nothing, and the baseline step of the workflow now runs it.
- **The panel of every tool is available as a model without a screen:** the copy of `tool_panel_model.py` and `tool_panels.py` from URTC-COMMON gives the program the frame builders of the panels, the first value and the range of every control, the readings of telemetry frames, the answer of a query and the thermal picture, with three tests of its own on this program's bus view. The window that draws it from the data is not part of this change. The conformance vectors and the protocol copy are refreshed (the digest register of the expansion slave and the new `0x1BB` frame of the board).
- **The copy of the shared protocol knows the new expansion slave and bootloader frames:** URTC-COMMON's tables are refreshed (the Ed25519 record frames `0x7EC` and `0x21A`, the slave bootloader registers `COUNTER_FLOOR` and `RECORD_COUNTER`, and the confirmation that now includes the signed rollback counter). The tester does not send those frames.
- **The test count in the "At a glance" table of the README is the real one:** the number was counted by collecting the tests of the suite and written into the eight READMEs.
- **The screenshots of the README are listed in `docs/screenshots.json`:** each picture has a short name and a caption in the eight languages, the README section is written from that file, and `tools/capture_screenshots.py` takes the pictures again without opening a window on the desktop.

## [0.5.0] - The raw bus monitor follows the nodes of a bus with several tool heads and the virtual board can be the receive path of the firmware itself

- **The raw bus monitor follows the nodes of a bus with several tool heads:** every row carries the node it belongs to (`N03`; the node is in the identifier of the frames of the extension, and a single-head frame belongs to the node whose status says it is selected), the filter takes node addresses (`n3 n12`) next to the identifiers, and a summary under the table gives the frames per second, the share of the bus and the kinds of frame of each node (it appears only when a frame of the extension was seen). Every frame counts for its node whatever the filter hides. The helpers are the copy of `node_monitor` from URTC-COMMON; tried against the model of the bus only.
- **The virtual board can be the firmware's own receive path:** the copy of the virtual board from URTC-COMMON 0.1.6 takes `--firmware-repo DIR` (`python -m urtc_can.virtual_board --firmware-repo ../URTC`, with a checkout of the URTC repository and a host C compiler, or WSL on Windows), builds the firmware's `tests/virtual_board.c` and bridges the SLCAN port to it; the port URL it prints goes in `URTC_VIRTUAL_PORT` or `--port` as before.

## [0.4.9] - The self-test says pass, fail or unknown by what each answer means, with its limits in the configuration file, and a plan, its result and its evidence can be unknown

- **The self-test says pass, fail or unknown by what each answer means:** it no longer passes because a frame arrived. A pass needs an answer that can be read and says what a healthy tool at rest says (the right tool, the application running and not the boot-loader, no fault flag, every field inside the range of the protocol, a temperature under its limit and cold after the order to switch the heater off, a drill that is stopped). No answer, another tool, a fault flag, the boot-loader or a value out of range fails. An answer too short to read, a board that is still starting, a heater that is still warm, a drill that is still turning and the tools that have nothing to measure (plain motion, the scan probe) are unknown, never a pass. The run takes the worst result and ends with a line that names it and the counts; the limits are in `config.json` under `selftest_limits`.
- **A plan, its result record and its evidence record can be unknown:** a plan whose self-test cannot decide ends as `unknown` when nothing failed (a failure still wins, an error wins over both), the command line exits with status 4, and the result record, the evidence record, the history and the report know the outcome in the eight languages (Portuguese of Portugal). The deck shows the lines of an undecided check in amber.
- **The judging of the answers lives in one place:** the deck, the plans and the command line use the same checks of `tester_selftest.py`, one per kind of answer, and the tests run them over a fake bus, over every simulated head and in every language.

## [0.4.8] - The History window is in the pictures of the README in the eight languages

- **The History window is in the pictures of the README:** the Screenshots section also shows the window of the history of operations (every record checked on its own, with the Signature column that says whether it is signed, by which of your keys, or not valid), in the eight languages of the README. The picture is taken over sample records, on a bench, with no real installation behind.

## [0.4.7] - A switch in the window to sign the evidence records, a Signature column in the history, the store of trusted keys and a screenshot of the history in the eight languages

- **The deck can turn on the signature of the evidence:** a check box in the menu of the deck, "Sign the evidence records of this tester with my Ed25519 key", turns the `sign_evidence` setting on and off (off by default; it is saved in `config.json`), in the eight languages (Portuguese of Portugal).
- **The History window shows the state of each signature** in a new column, and the history and the report say who signed: a `trusted_keys` object in `config.json` lists public keys by alias (public keys only, never a seed), and a good signature by one of them is "Signed by <alias>", one by another key is "Valid signature, unknown key" (shown, it does not fail the status) and one that fails stays "SIGNATURE NOT VALID". `--public-key` still works and wins over the store. The shared copy and its lock files are synchronized.
- **Pictures of the History window:** `tools/capture_screens.py` now also takes the History window (over four sample records and one trusted key, so the Signature column shows each state) in the eight languages, `docs/WINDOW_GUIDE.md` shows it, and the other pictures were taken again. The window's columns were narrowed so the Signature column is not cut off.
- **The PDF report prints more Chinese and Japanese names:** the shared font data now holds both levels of GB 2312 and of JIS X 0208 (6763 hanzi and 6355 kanji) besides the text of the catalogs; Traditional Chinese forms and rare kanji still print as the visible square with the note that counts them. A PDF with Chinese or Japanese text grows from about 0.6-0.74 MB to about 1.2-1.3 MB (a report without such text embeds no font) and the module of the font data from 1.97 MB to 3.71 MB; the shared copy and its lock file are synchronized.

## [0.4.6] - The evidence record can be signed with Ed25519 with a switch that is off by default and a public key to check it, shown in the history and the report

- **The evidence record can be signed with Ed25519:** with `"sign_evidence": true` in `config.json` (off by default) or `--sign-evidence` for one run, the evidence a run writes carries a signature made with the key of the user (file named by `"record_key_file"`, else the default of the family), so it shows who wrote it as well as that it was not edited; the key is made on first use and is never printed or put in a record, and a signature that cannot be made writes no evidence file. `history` and `report` check every signature and show its state and the id of its key in the eight languages (Portuguese of Portugal); `--public-key HEX` tells a signature by another key apart, and a signature that does not match fails the exit status. The shared copy carries the signing module and the new report texts. `docs/HEADLESS.md` says what the signature proves and what it does not.

## [0.4.5] - The reply of the tool rack has a fixed CAN identifier, the PDF of the evidence report prints Chinese and Japanese, the history no longer lists other files as not valid and a plan can run against a faulty simulated bus

- **The reply of the tool rack has a fixed CAN identifier, `0x261`:** the shared protocol copy has the rack frames (the pre-heat order `0x260` and the reply `0x261`, three bytes: the command answered, the tool byte and the reason), the simulated rack answers a CAN order with that reply, and the bus scenario `reject` no longer needs `reply_id` (it sends the reply on `0x261`; another identifier can still be named). The conformance fixtures cover both frames and the nine reasons.
- **The PDF of the evidence report prints Chinese and Japanese:** the file embeds a subset of Noto Sans CJK (SIL Open Font License 1.1, see `NOTICE`) as a Type0 / CIDFontType2 font, so the text can be selected and searched; Western reports still use Courier. A character the subset lacks is printed as a hollow square and the report says how many were replaced (no more silent `?`). Copies of the shared report module and its font data are synchronized.
- **The history and the report of the tester no longer lists the files that are not evidence as NOT VALID:** The result record (`<name>_<time>.json`) shares the folder with its evidence record and was counted as a record that fails its check; `report` prints the number of other records. The shared history recognizes them by their shape (never by the file name), counts them apart as "other records" and lists them by name and type in the text, in the JSON (`others`), in the History window (a counter and a list) and in the report, in the eight languages; the exit status of the history is 0 when there is only valid evidence and other records, and JSON of any other shape stays NOT VALID. The copies of the shared code were synchronized (`history_qt`, `history_qml` and `report`, with their locks).
- **A report of the evidence records, in HTML and PDF:** `python urtc_tester.py --headless report --evidence-dir DIR --out FILE [--format html|pdf] [--language NAME]` and the new **Report** button of the History window write the `urtc-evidence/1` records of a folder as one self-contained HTML page (no script, no external resource, every text of a record escaped) or a PDF the tool writes itself, with a summary, a row and a section per record, the result of checking each one and a mark that says SIMULATED, REPLAY OF A TRACE, REAL ADAPTER or NOT STATED (so the evidence of a `--scenario` run reads as a simulation). A record that fails its check is shown as NOT VALID with the reason and is never left out (exit status 1, the report is still written); the same records give the same bytes; an empty folder gives a report that says so. The texts are in the eight languages (Portuguese of Portugal); the PDF holds Western text only. `docs/HEADLESS.md` describes it, and the quick guide and the README say how to use it.
- **Run a plan against a faulty simulated bus:** `--scenario FILE` (and `--seed N`) with `--transport simulate` puts the bus scenario of `urtc_can/bus_scenario.py` between the plan and the simulated head, on a clock of its own, so a lost, repeated, reordered, delayed or cut frame, a silent head or a refusal is felt by the plan the same way every time. It is off unless given and is refused with a real adapter or a recorded trace; a scenario that is not valid runs nothing. The result record and the `urtc-evidence/1` record say that the bus was a simulation, with the scenario, its seed and what it did. The quick guide says so in the eight languages.

- **The Help window has a History step and the README describes the History window:** the quick guide (eight languages) says what the History button shows, the Interfaces section of the README in the eight languages describes the window and its command line form, and `docs/WINDOW_GUIDE.md` has a History section.
- **A custom identifier file that holds a list no longer stops the program:** `urtc_custom_ids.json` with a JSON list instead of an object made the program fail on start; it is now ignored with a warning, like any other invalid file.

## [0.4.4] - A History window with the operations of the tester, the lines of a test plan in the language of the program, the evidence listed from the command line and a rack bench that reads the answer of the rack

- **A History window with the operations of the tester:** a new button next to Help opens the history of operations, the same window as in the flasher and the updater (shared from URTC-COMMON, in the eight languages): it lists the evidence records the tester wrote in its logs folder, newest first, with the kind, result, tool, board and versions, and marks as not valid a record that was edited after it was written or a file that is not a record. It can be filtered by result and text, reads only, and changes nothing on disk. The tool that prints the notes of a release (`tools/changelog_section.py`, with `--compat` it adds the compatibility table of `docs/COMPATIBILITY.md`) travels with the program.
- **The lines of a test plan appear in the language of the program:** each message a step gives (no answer, wrong tool, firmware too old, value out of range, operator confirmation...) is shown in the window in the chosen language; the log, the result record and the command line keep the English text. The copy of the shared CAN layer is refreshed to URTC-COMMON 0.1.0.

- **The lights of Project status follow the evidence of the manifest:** the manifest says how far the repository has been shown to work (`evidence`: `host-test`, `simulator`, `bench` or `field`) and the validator fails when a light is above what that evidence and the maturity allow (`tools/status_lights.py`), so a green that never ran on real hardware cannot come back.
- **The evidence of the runs can be listed from the command line:** `urtc_tester.py --headless history [FOLDER]` reads the evidence records (`urtc-evidence/1`) of a folder, checks each one and lists them newest first (`--json` for the list with its summary); a record edited after it was written is listed as not valid and the exit status is 1. It opens no bus. The shared code is the history of the common evidence.
- **The rack bench reads the answer of the rack:** the simulated rack now answers every order with its reply frame (an acknowledgement, or a refusal with the reason: wrong length, no tool in the slot, temperature above the limit, invalid tool, no heater, held for coming too soon, unknown command), the bench reads that frame back and says the reason in the language of the window (eight languages), and a second order for one tool sent sooner than the minimum interval is held back as the firmware does. The shared simulator and the vectors are the current ones of the common code.

## [0.4.3] - The evidence of every test in the common format, its own mark and the universal README

- **A run of the command line also leaves its result in the shape the other programs use:** next to the log and the result record, `urtc_evidence_<name>.json` holds the same result as a `urtc-evidence/1` record (tool, time, adapter, bus, bit rate, the log with its SHA-256, outcome and a digest of the record), the shape the flasher writes for an update and the updater can export for its install log. The log and the result record are unchanged, and a copy that cannot be written never fails a run.
- **Related Projects lists the URTC family:** the section names the repositories of URTC by group, each with one short line about what it is for, and, in one short line each, the sister projects (independent ecosystems of the same author that share the base and the tools), in the eight languages. It no longer says that URTC is part of another ecosystem.
- **The README follows the universal layout in the eight languages:** the numbered sections are now the fixed ones (Overview, Features, Security & Safety, Interfaces, Quick start, Testing, Build & Release, Roadmap & Known limits...), the Architecture and the Repository Structure are drawn from `docs/architecture.json` and `docs/structure.json`, the annotated tree of the files is `docs/SOURCE_MAP.md`, and the licenses of the code and of the documentation open the LICENSE section. The page states the number of tests (531) in At a glance and in a badge.
- **The layout of the README is checked in the CI:** the validator runs `tools/universal_readme_check.py` and lists, as a warning, what differs from the universal layout of the README.
- **Project status is the second section of the README,** right after At a glance, in the eight languages.
- **The copy of the shared CAN layer is up to date again:** the files copied from URTC-COMMON were refreshed to its latest version, and the lock file says so.
- **The full CI runs every night:** a scheduled workflow runs the complete baseline again on the default branch and opens (or updates) one issue when it fails, so a change in a runner image, a toolchain or a pinned dependency is found the next day instead of with the next unrelated change.
- **The copy of the shared update code is current:** downloads now follow a redirect only to another allowed https host, and the bytes really written while extracting a package count towards the size limit.

## [0.4.2] - Test plans in the window and the whole version of the slave application

### Firmware and protocol

- **The whole version of the slave application:** the identity probe shows `v0.2.4` for the slave application where it showed `v0.?.4`: the master sends the low byte of the minor number in a third byte of the `0x222` companion frame and the shared code joins it with the high byte of the `0x221` answer. A slave or a master from before that byte still shows the minor as `?`.
- **The probe reads what the board counts and keeps:** when the board answers the identity probe, the program also reads, read only, the CAN error counters (0x7FB, shown as `TEC n / REC n` and logged), the saved F-RAM state (0x1A3) and the thermal statistics (0x1A7), so a person does not have to press three more buttons; the label `QTLOG_ERROR_COUNTERS` exists in the eight languages.
- **The version of the slave application in the identity probe:** for a tool that has an expansion board, the probe also reads the version register of the slave application through the master (`0x221`, and the patch in its `0x222` companion) and adds a line `Slave application: v0.?.5 / HW 0x...` (the minor number is not in the answer, so it shows as `?`; no patch for a slave application from before the field). Texts in the eight languages.
- **Replay of a recorded trace in the deck:** `tester_replay.py` reads a `.trc` or `.asc` trace (the received frames only, in time order; lines that look like frames but are wrong are counted; a file over 50 MB or with no received frame is refused) and a player with no timer of its own (the clock is passed in, so the rules are tested directly) hands the frames out at 0.25x to 10x with pause, stop and repeat, shortening a silence longer than two seconds. The deck plays them into a list of their own marked REPLAY, never transmits, never answers a request, keeps them out of the bus monitor and its export, and does not play while a board is connected (it pauses itself if one connects). Same rules as the replay of the web studio.
- **A virtual board stands in for the hardware:** `urtc_can/virtual_board.py` from URTC-COMMON (a SLCAN server over TCP with a model of the board) is reached through `--transport serial --port socket://host:port`, so `info` and plans of queries run end to end with no adapter; the window lists the URLs named in `URTC_VIRTUAL_PORT` (comma separated) next to the real ports; 5 new tests, one of them over the real pyserial URL handler.
- The rack simulator speaks frame version 2 (big-endian temperature in the pre-heat command), and the shared rack vectors were refreshed.

### Programs and windows

- **Test plans in the window:** the section TEST PLANS at the bottom of the right column of the deck lists the plans of `plans/` (a plan that cannot be read is named with the reason), runs the one chosen against the connected board with the same engine as `--headless` (only on an armed connection, with no other reader of the bus and no plan already running), shows each step as soon as it ends (`run_plan` takes a `progress` callback, and a callback that fails never breaks the plan), asks the questions of a `confirm` step in a dialog (no answer in five minutes, or a Cancel, is a no) and saves the log and the result record next to the others (`tester_cli.write_report`, now public). A plan that commands outputs asks for a confirmation first and still needs `"actuation": true` in the file; every output is switched off again after it, and Cancel stops it after the step that is running. 23 texts in the eight languages and 11 tests against the simulated head (the list, the gate, a run with its saved record, the summary in the language of the deck, the answers of the person, the cancel, the refused actuation).
- **The strap line of the window and the word PROFILE are said in the eight languages** (they were fixed English text in the deck); the pictures of the window guide were taken again.
- **The bus health check runs on the connection the window holds:** with the gate of the tool heads around the adapter, the periodic check had been given the adapter itself and stopped at its first turn; it now gets the connection the window keeps, and its carrier check of a SocketCAN interface looks through the gate.
- **The status line of the window in the language of the program:** the statuses the window sets (`READY`, `CONNECTED COM3`, `CAN-OTA IN PROGRESS` ...) have texts in the eight languages in the catalog (`QTSTATUS_*`), shown by `translate_status`; what follows the words (the port, the bit rate) is kept, and a test checks that every literal status the window sets has a text in every language.
- **A window for several tool heads on one bus:** the new **Tool heads** button opens the window of `urtc_can/node_picker*.py` (copied from URTC-COMMON): **Find heads** lists every head with its address, tool and serial number and a state written in words (ready, selected, address conflict, fault latched, in its bootloader, lost), **Select** asks for a confirmation and sends nothing to the head until it has confirmed, and the connection is wrapped so that, while several heads are on the bus, a command is refused until one is selected and confirmed. The multinode extension of the firmware is off by default: with it off, or with one head, nothing is found and everything is sent as before; the window says whether the head reports the extension as on, off or saved for the next power-up. If the selected head is lost the window shows why and, by default, every head is put in its safe state (a checkbox, saved in the configuration, switches that off after asking). The window shares the bus lock of the program and keeps off the bus while an operation runs. Texts in the eight languages, a sixth step in the Help guide, a README section, a fourth picture of the window guide in each language, and tests with the offscreen Qt window against a modelled bus. Tried against that model only, not against boards.
- **The pictures of the window guide in the eight languages:** `tools/capture_screens.py --all-languages` takes the three pictures of the tester (the window, the Help window and the update window) in every language of the program, `--language NAME` one of them; the guide shows them in a table and `tests/test_window_guide.py` checks the 24 files (PNG, size of the window) and their links. The pictures use the texts of the program, not texts of the guide.
- **A guide of the window with real pictures:** `docs/WINDOW_GUIDE.md` goes through the deck, the Help window and the update window with three pictures of the real Qt Quick window, drawn without a screen (`tools/capture_screens.py`, `QT_QPA_PLATFORM=offscreen`, `grabWindow`) in `docs/screenshots/`; the eight READMEs show the first one and point to the guide, and a test checks the files and the links. Nothing was connected or sent when they were taken.
- **A Help window with a quick guide:** a button next to "Check for updates" opens five short steps for the tester in the eight languages (shared with the other program from URTC-COMMON: `urtc_can/help_text.py`, `help_qt.py` and `assets/qml/HelpDialog.qml`), in the language of the window. It promises nothing the program does not do, and says that none of it has run on a board.
- **Black box viewer in the deck:** the record read from the board and any record saved earlier (`.json` or `.csv`, opened with no board) are drawn as the measured temperature and the set-point over time with a mark at the first error flag, and listed sample by sample with the flags in words (`tester_blackbox_view.py`: every field a whole number in range, at most 67 samples, a file over 1 MB or that is not a record refused with a coded reason and the previous drawing kept; the same rules as the web studio). The texts of both are in the eight languages.
- **Check for updates:** a button of the deck opens the update dialog of URTC-COMMON (`urtc_can/update_*.py`, `assets/qml/UpdateDialog.qml`, texts in the eight languages). It asks GitHub once for the latest release and offers a package only if it is for this system and strictly newer; the download must match its SHA-256 and the Ed25519 signature of the key of the releases pinned in the program, is installed only after the person confirms, never while an output is on or an operation runs, keeps the previous release and goes back to it by itself if the new one does not start. The check when the program opens (`update_auto_check`) and the confirmation (`update_require_confirmation`) are options saved in `config.json`; the defaults are no automatic check and always ask, and the dialog warns before lowering either.

### Tests, builds and checks

- **A type check on every push, and the development lock written for the Python the CI runs:** `mypy.ini` and a step of the CI (`python -m mypy`) check the program and the copies of the shared code (the window code in `qt_tester.py` included; the Qt objects shared from URTC-COMMON are checked there); `requirements-dev.lock` is written with hashes for Python 3.12 and includes mypy.
- **The language files are generated** from the catalog of texts of URTC-COMMON (`tools/i18n_generate.py sync`), with a lock (`urtc_i18n.lock.json`) and a test of this program (`tests/test_i18n_generated.py`) that fails when a generated file is edited by hand; a text the glossary names is a reference to it. The label of the saved black box now shows what its code always passed to it, the paths of the CSV and of the JSON file, on their own lines (the two lines had lost their key in all eight files).
- **The dependencies are closed with hashes:** `requirements.lock` (the libraries the program runs with), `requirements-build.lock` (the packager of the executable, from the new `requirements-build.txt`) and `requirements-dev.lock` (what the tests and the checks run with) pin every package, PySide6 held at 6.11.2 (the version the tests run with), with the hashes of every file (`pip-compile --generate-hashes`); `build_exe.bat` and `build_exe.sh` install with `--require-hashes` from the first two, so two builds of the same tag use the same libraries, and the CI installs the third. They install on Windows with Python 3.14 and on Linux with Python 3.12 (checked with a dry run); regenerate them on purpose when a dependency is raised. The ranges of `requirements.txt` stay for running from the sources. The executable itself was not rebuilt.
- **Texts the other programs also say follow the shared glossary of URTC-COMMON:** 17 lines changed to say what the flasher and the web studio say - the German `Leeren` for Clear and `Heizungs-PID` for the heater PID (it said `Heizer-PID` in two places), `Aktivieren`/`Activer`/`Attiva` for Energize, the synchronous strobe as `Synchrones Stroboskop` and its equivalents, the Portuguese `Deteção automática` and `Falhou a ligação`, and the Italian and Japanese port search. The glossary names each shared phrase once in the eight languages and the nightly comparison checks the programs against it.
- **The update package of a release is built and signed from this repository:** `tools/make_update_package.py` (a copy of URTC-COMMON's) packs the folder the executable build leaves in `dist/` as `urtc-tester-<version>-<platform>.zip` (`.tar.gz` outside Windows) with the same bytes every time, adds `app_info.json` (name, version, platform, entry) and writes `.sha256` and `.sig`, the Ed25519 signature of the key of the releases over `urtc-pkg/1|app|version|platform|sha256|size`; it refuses to sign with a key other than the one the program trusts and `verify` checks a package with no private key. Run it as `python tools/make_update_package.py build --app urtc-tester --version X.Y.Z --platform windows-x64 --source dist/<folder> --entry URTC-Tester.exe --out out/` and attach the three files to the release.
- The CI holds the tests to a coverage floor of 65 percent (measured 73; `pytest-cov` is in `requirements-dev.txt`).

### Documentation

- **The HYDRA-UMC mark replaced by the URTC icon:** `assets/HYDRA_UMC_ICON.svg` is no longer kept; the assets hold `URTC_APP_ICON.svg` and `URTC_LOGO_TESTER.svg`, and the project tree of the README says so in the eight languages.
- **The README files carry sections written once in URTC-COMMON:** "How it updates" and "Compatibility", in the eight languages, between marker comments before the license heading (`tools/readme_sections.py` of URTC-COMMON writes and checks them; the rest of each README is hand-written as before).

## [0.4.1] - Headless tester with test plans, heater PID panel, kept-alive commands and a development requirements file

- **A plan can keep a command alive:** `keepalive_ms` (20 to 200) on a `send` repeats the command while the plan waits, also while a person is asked, because the firmware drops an order for a heater, a drill or a laser that is not refreshed within 250 ms; a new `send` with the same identifier replaces it, an order of all zeros is not repeated, and the repetition is part of the log. The simulated head now drops those orders like the firmware, so a plan that forgot the keepalive fails there instead of passing on a bench that does not exist. The example plan that heats the tip uses it.

- **A recorded trace is replayed only for what arrived:** the lines of a `.trc` marked as transmitted were played back as if they had come from the bus; only the received lines are played now.

- **The tests and the checks have a requirements file:** `requirements-dev.txt` lists pytest and ruff, and the CI installs from it.

- **Heater PID panel:** reads the state of the heater PID of the firmware (`0x1B9` / `0x1BA`: the gains in force, the state and the output of the last cycle), stores gains from 0 to 600 and starts or aborts the relay autotune, in the language of the interface (19 new keys in the eight language files). Storing gains and starting the autotune ask for the usual confirmation, aborting does not; a gain that is not a number from 0 to 600 is refused before anything is sent. The simulated head of the command line answers these frames, including an autotune that ends with new gains. 16 new tests.

- **The tester without a window:** `python urtc_tester.py --headless COMMAND` runs `info`, `selftest`, `run-plan FILE` and `validate-plan FILE` with no display and no PySide6, over the same transports as the deck (`--transport serial`, `socketcan`, `python-can`) and over two new ones: `simulate`, a simulated tool head that answers the queries, reports the telemetry of its tool and can play a fault, and `replay`, which plays the frames of a recorded `.trc` or `.asc` trace. Every run writes a log of the frames and a result record that names it by its SHA-256 (the record of the deck); the exit status says passed, failed, wrong plan or could not be carried out. See `docs/HEADLESS.md`.

- **Test plans:** a plan is a JSON file of steps (expect a tool, no faults, a minimum firmware version, the self-test, a frame whose value lies in a range, a wait, a question for the person at the bench); `plans/` has two examples. A plan sends only queries unless it says `"actuation": true` and the operator passes `--allow-actuation`; the boot-loader, update, configuration, slave-link and erase frames are never sent and a plan that has them is refused before the bus is opened; every output is switched off again after a plan that commanded something, also when it ends early. A step that cannot be carried out ends the plan as an error, never as a pass. 86 new tests.

## [0.4.0] - Fault recorder, optional functions, rack bench and thermal view

- **Fault recorder**: reads the black box (`0x1A8` / `0x1A9`), checks it and saves it as CSV and JSON in the logs folder, and reads it by itself once for each error the board reports when the option is on (it is on by default and can be switched off in the deck; it needs the active mode).
- **Optional functions**: queries and writes the optional firmware functions (`0x1AE` / `0x1AF`) after the usual confirmation.
- **Rack bench**: a simulated tool rack with the serial protocol of URTC-SMART-RACK, the identity of each head (type and serial number), the limit on pre-heat and the export of a status page as JSON and HTML.
- **Thermal view**: the image of the thermal inspection tool in false colour, read from the board or, marked as simulated, from a synthetic image.
- The tool names and kinds come from the shared tool profiles of URTC-COMMON; the copies of the shared modules follow it (`blackbox`, `rack_sim`, `rack_status`, `thermal_view`, `tools_catalog`).
- The README lists URTC-GATEWAY, the new gateway in front of the CAN bus, among the related projects.

## [0.3.9] - Shared CAN transports and a CI that names its notices like the rest

- `tools/ci_validate.py` fails when a versioned file has the name of a Windows path (a colon, the character a file system uses to store one, or a first folder named like a drive or a user profile): a path handed to WSL without translation once put build output inside a repository. The same check (`tools/_tracked_names.py`) is in every URTC repository.
- The CI workflow is named `URTC CI baseline`, like the other repositories, so that one dashboard notice can follow it.
- The `build-test` scripts use the interpreter named by `URTC_PYTHON` (which URTC-UPDATER sets to its own) and, without it, the first `python3` or `py -3` found, so a build check runs with a Python whose packages are known.
- The dashboard notice is sent only after the CI of the push finished green (`workflow_run`).
- The banner follows the animated style of the ecosystem banners, with the name, the kind and the technologies of the project.
- **The CAN transports (SLCAN, SocketCAN, python-can, the simulated board and the bitrate listen-only detection) now come from the shared module** copied into `urtc_can/` (with the framing, SLCAN codec, versioning, quick-state and conformance helpers), so a fix made once in URTC-COMMON applies here too. `tester_transports.py` keeps its name and only adds what is specific to this program: SocketCAN warnings said in the language of the window, the serial port taken from this module's `serial`, and the frame counters behind the bus-load display. The shared SLCAN keeps writes from two threads apart, clears stale input when the channel opens and turns a failed serial write into a typed error; a channel opened listen-only refuses to transmit.
- The eight copies of shared modules that sat unused at the top of the repository (they could not be imported there) are gone; the one lock file for the shared modules is `urtc_can/urtc_common.lock.json`, and the test that checks the copies are not behind URTC-COMMON now covers every file in it.
- The tests that built a transport object by hand now go through the public classes (`serial_module` for a fake port, `socket_module` for a fake kernel socket).
## [0.3.8] - Follow URTC-COMMON 0.0.5, no signature claim in the session export and only the language entries the Qt window uses

- The copies of the CAN protocol module and of the conformance vectors follow URTC-COMMON 0.0.5, so the tool carries the multinode extension of the protocol that the firmware already speaks.
- The English name of the session export no longer says "signed": the export writes a manifest with the SHA-256 of the log, not a signature, as the other seven languages already said.
- The language files no longer carry the entries that only the retired window used (247 per language); the log labels and the entries built from a prefix are kept.
- The manifest declares how far the project has been shown to work (`evidence`: simulator) and `tools/ci_validate.py` checks the value.
- Build version synchronized with `urtc.project.json` and the repository-native version source.

## [0.3.7] - The activity log speaks the interface language

- The Qt Quick deck now shows its activity log, the thermal and passive-capture summaries in the interface language (English, Spanish, German, French, Italian, Japanese, Chinese, Portuguese); every log token has a label in each language file.
- The saved log and the exported session bundle keep the English original lines, so support and the manifest hash see exactly what happened.
- A test regenerates the list of logged tokens from the source, so a new token without labels in all eight languages fails the checks.

## [0.3.6] - Follow URTC-COMMON 0.0.5 and the 0.3.8 firmware

- The shared protocol and widget copies follow URTC-COMMON 0.0.5, which adds the multinode identifiers and the two frames that read and set its switch.

## [0.3.5] - Self-test, live readouts and bus health in the Qt Quick deck; the Tkinter window is retired

- New self-test in the deck: the same safe, at-rest checks as before (the two generic queries and a zero setpoint, speed or power for the tools that have telemetry), now in `tester_selftest.py`, shared by the tests and the deck. It needs an armed connection, the detected tool to be the selected profile and a confirmation, and it switches every armed output off first. The step texts exist in the eight languages.
- New live readouts for the soldering iron, drill, AOI, laser, 3D printer, hot-air station and flying probe: temperature with a rolling graph and CSV export, RPM and endstops. The watch only listens, so it works in listen-only mode, and an output can be switched on while it runs; a command that also reads the bus is refused while it is running.
- New bus health check: while the deck is idle the active tool is queried every three seconds, one silent answer is not a verdict and two are, and the header shows the reason until the bus recovers.
- New About dialog with the Readme, the License and the GitHub page, Save Logs, and the session export now carries system diagnostics. Profiles with no command of their own say why.
- The Tkinter window is retired: `urtc_tester.py` always starts the Qt Quick deck (`--legacy` prints a note and does the same). `tester_gui_core.py`, `tester_common_panels.py`, `tester_tool_panels.py`, `tester_panel_helpers.py`, the animated-mark widgets, their frames and the startup banner are removed. The bit-rate search moved to `tester_autodetect.py`, and the tests that exercised the Tk window are replaced by tests of the deck and of the shared logic.
- The PyInstaller spec now collects the Qt Quick plugins and lists the modules like the build scripts do.
- The language list and selector, the colour of the connection state, the bit-rate parsing and the monitor's identifier and byte formatting come from the `urtc_ui` copy of URTC-COMMON; the protocol copies follow URTC-COMMON 0.0.4.
- New tests for the self-test runner and the deck's gate, the readouts and their CSV, the bus health verdicts, and the confirmation of every physical action in the QML.

## [0.3.4] - The Qt Quick deck gets the raw bus monitor

- The Qt Quick deck has a raw bus monitor: it reads every frame without transmitting, shows the newest ones, filters by CAN ID and by changed payload, keeps the last 2000 frames, and exports them as a PEAK `.trc` or a Vector `.asc` trace in the logs folder.
- The monitor holds the bus like any other read (one reader at a time), is available in listen-only mode, and ends cleanly when the adapter is disconnected.
- The trace writers are one shared module used by both the Tk window and the Qt Quick deck, with tests for the offsets, both formats and plain-ASCII output.

## [0.3.3] - The Qt Quick deck can search for the bus speed

- The Qt Quick deck has an auto-detect button for serial CAN adapters: it listens at each speed first (nothing is transmitted), asks for the active tool only when the whole bus is silent, adopts and remembers the speed found, and leaves the selection untouched when nothing answers.
- Tests cover a found speed, a silent bus, an adapter that fails, and the remembered selection.

## [0.3.2] - An explicit bump command: building never changes the version

- Building no longer changes the version: build_exe.bat and build_exe.sh only read TESTER_VERSION, and raising it is the explicit `python bump.py` step.
- Every licence statement and source header says GPL-3.0-or-later.

## [0.3.1] - Shared protocol constants, language selector and wire feeder position

- The CAN identifiers, the hardware id and the erase-memory magic bytes are now aliases of the generated protocol module (urtc_can/protocol.py, a copy of URTC-COMMON kept honest by a lock file); a new test fails when the copy is edited by hand or falls behind, and the shared conformance vectors are refreshed.
- The header of the Qt Quick deck has a language selector (the eight languages); the choice is saved and applies on the next start.
- The Qt Quick deck queries and resets the position of the soldering iron's wire feeder (open-loop estimate; the reset asks for confirmation); until now only the Tkinter window could.
- The build and run scripts read URTC_CI as their non-interactive switch.
- The identity probe of the Qt Quick deck shows the firmware patch number (v0.3.5 instead of v0.3) when the board sends the companion frame 0x7E9 right after the version answer (URTC firmware 0.3.5 and newer); older firmware keeps showing major.minor and the patch is never guessed. New function firmware_version_text with tests.
- The six translated READMEs (Spanish, German, French, Italian, Japanese, Chinese) describe the Qt Quick deck as the default and the Tkinter window as --legacy, like the English one; the flag --qtquick, which does not exist, is gone from the text and the file trees.
- The README of every language lists URTC-UPDATER among the related projects.
- The CI workflow no longer carries steps for stacks this repository does not have.
- LICENSE holds the full text of the GNU General Public License v3.0; the copyright notice and the license of the documentation moved to a new NOTICE file. The license is GPL-3.0-or-later everywhere: LICENSE.md, source headers, script banners, About texts and READMEs (eight languages).
- A test compares hydra_umc_animation.py and hydra_umc_deck_widgets.py with the copies in the other desktop tool (by syntax tree, so comments and layout do not count) and fails when one of them changes alone; it skips when the other repository is not next to this one.

## [0.3.0] - Claims aligned with what has been tested

- Maturity is functional: nothing here has been verified on real hardware yet.
- The README (all eight languages) no longer calls the SLCAN/SocketCAN transports production transports, states that STOP ALL OUTPUTS is a software command and not an emergency stop, and says that the laser lock output is a firmware output and not a hardware interlock.
- The README states that nothing here has been tried on a real board.

## [0.2.9] - Serial reader ignores line noise that looked like a frame

- **Identifiers and data digits must be real hexadecimal.** A signed, `0x`-prefixed or underscore-separated field in a received serial line used to be accepted by the number parser and delivered as a frame; the line is now ignored.
- **More of the tool is covered by tests.** The CAN protocol is checked against vectors shared with the other URTC tools (identifiers, magic payloads, serial framing, the 0x111 quick-state answer), and the serial and SocketCAN transports and the bus monitor now have their own tests (listen-only never transmits, extended/remote/error frames are dropped, one failing callback never stops the others).

## [0.2.8] - A bit rate search that stays silent on a live bus, a stop for every output, confirmations and settings that are remembered

- **The bit rate search no longer transmits on a live bus.** Each rate is first opened listen-only and is accepted only when valid frames are heard there, then confirmed with one query; asking at every rate happens only when the whole bus is silent, and the log says so. A bus that is alive but where nobody answers is never probed blind.
- **STOP ALL OUTPUTS in the classic window**, next to Detect and Self-test: it sends every known off command (heaters, laser, drill, UV lamp, layer fan, electromagnet release, plain steppers and crimper) whatever tool is fitted, stops every refresh and puts the Active boxes back to unchecked. The Qt deck button now does the same, is shown whenever the deck is connected with active checks armed, and closing the deck sends the same set. The hotend fan is left running on purpose, because the nozzle may still be hot.
- **Disconnecting ends a telemetry watch** in the Qt deck instead of leaving the app stuck until STOP WATCHING was pressed; a probe or a capture in progress still blocks it.
- **One encoder for every one-shot output of the Qt deck**: motion, drill, strobe, electromagnet, weld pulses, paste and printer commands are now built by the same functions the tests cover, and new tests compare what each sender puts on the bus with them. A paste pulse of 0 ms (a continuous pulse nothing can stop) is refused in both windows.
- **Bit rate selector in the Qt deck**, and the port and bit rate are remembered for the next session in both windows (the bus load figure follows the selected rate).
- **The classic window asks for a confirmation** before a weld pulse, a paste pulse or a crimp, as the Qt deck already did for every physical action.
- **Raw Bus Monitor filters**: show only some CAN IDs (hex, separated by spaces or commas) and/or only frames whose data changed. The counters keep counting every frame. Exported trace files are written as plain ASCII.
- **The extruder limitation is stated in both windows.** While the 3D-printer heater is held, its 150 ms refresh carries 0 extruder steps, which the firmware reads as a stop order, so an extruder move started in that state is cancelled; the help text, the log line and a note in the Qt deck say so. Moving the extruder with the heater held needs a firmware mode that leaves the extruder alone.
- **More of the interface is translated** in the eight languages: the option lists of the Qt deck (directions, strobe modes, display modes), the bus monitor title and statistics, the self-test steps, the tool tab title, the jumper message, the hardware identity note and the empty-state texts.
- The Qt deck probe shows a latched thermal fault and the reset causes, as the classic window does.
- Small fixes: the Readme menu opens the Chinese and Japanese translations, deadlines in the transports use the monotonic clock, the classic window is never taller or wider than the screen, and the unused imports and exception chaining flagged by the linter are cleaned up.
- **Builds**: a failed build puts the version files back as they were instead of leaving a version that was never built, the step numbering is coherent, Tk is only a warning for the Linux build (the default deck does not need it) and every own module is a hidden import.
- **Checks and documents**: CI now runs pytest, the linter and the three Qt deck checks (headless); the licence file lists every README translation and the guides, the guides carry the documentation licence, and the workflow, issue forms and manifest no longer carry another project name or describe the old default window.
- Tests: 102 (before 69): the bit rate scan on a live, a silent and an idle bus, the stop for everything in both windows, the confirmations, the monitor filter, the sender-versus-encoder comparison, the remembered settings, the disconnect during a watch, and the eight language files (same keys, same placeholders, every key used exists).

## [0.2.7] - Reads that no longer collide, a stop for everything, a thermal image that keeps its shape and a board that cannot go silent unnoticed

- **The queries of the classic window no longer freeze it.** F-RAM, thermal counters, DIAG0, the SPI passthrough, the expansion board, the sensor variant, the free tool configuration, the peripheral info, the F-RAM erase, the ADS1115 read and the thermal status wait for the board on a worker thread: while the window waited, the 150 ms refresh of an armed heater, laser or UV lamp stopped and the firmware latched a critical error.
- **The Qt deck reads the transport one exchange at a time.** Queries launched together used to eat each other's answers (false "no response") and corrupted the SLCAN receive buffer; they now take turns, and a query is refused while another read (probe, thermal capture, telemetry watch) owns the transport.
- **STOP ALL OUTPUTS in the Qt deck**, always enabled while an output is armed, whatever the profile or the busy state. Selecting another profile or pressing Probe also switches the armed outputs off, so a laser or a heater no longer keeps running behind a different profile.
- **The thermal image keeps its shape.** The sensor fitted is asked first (16x12 for the MLX90641, 32x24 for the others, drawn at its real size), the capture is waited for until it reports ready, the four frames of a chunk are collected together instead of losing the last three, and a lost chunk leaves blank pixels instead of shifting everything after it.
- **The ID jumper squares show the real jumper reading** (read from the board), not the resolved tool: with the jumpers on 11111 the tool kept in F-RAM was drawn as if it were the jumpers. They stay "?" on a firmware that does not answer.
- **The board health check notices a board that stops answering** (two silent polls in a row) and also reports a latched critical error and a thermal fault, instead of treating silence as healthy.
- **The strobe period is in milliseconds**, 1 to 500 (the firmware's range), default 5: it was labelled microseconds and sent 1000, which the firmware turned into a half-second flash. The label says so in the eight languages.
- **The raw bus monitor follows the connection**: it closes when the connection does, and its bus load uses the selected bit rate instead of always 500 kbit/s. The classic window's free tool configuration names all 25 tools too.
- The extruder keepalive note now says what the firmware really does with 0 steps (it stops the extruder); moving the extruder while the hotend is held still needs a firmware change.
- Tests: 69 (before 49): the strobe range, the thermal geometry and chunk assembly, the multi-frame waiter, the queries off the Tk thread, the board health verdicts, and in the Qt deck the single reader, the stop-all and the thermal capture with a mock board.

## [0.2.6] - Safe-off that really switches off, a drill that no longer trips the board, a stop for the motors and the limits of the firmware

- **Portuguese (Portugal) is a language of the interface** (`language/portuguese.lng`, in the language menu), and the Readme menu opens `README_por.md`; the README exists in Portuguese too.
- **The hotend heater's safe-off now switches the heater off.** The Qt deck had its own copy of the frames, with a 5-byte "safe off" that the firmware (which needs 6) ignores; every output of the Qt deck now uses the one encoder that the tests cover.
- **Turning the hotend heater off in the classic window sends 0 °C** instead of the setpoint of the spinbox (which re-armed the heater with nothing to keep it alive and ended in a latched critical error), and "Move extruder once" no longer heats for 250 ms when the heater is not on.
- **The drill is refreshed like the laser and the heaters** (a tick box and a 150 ms refresh in the classic window; Send starts it and speed 0 stops it in the Qt deck): the firmware cuts a drill that is not refreshed after 250 ms and latches a critical error, which a single frame always caused. Switching it off sends speed 0, the active brake, and the help text says so in the seven languages.
- **A STOP for the plain steppers and the crimping actuator** (classic window and Qt deck): 0 steps is the firmware's order to stop, and no screen offered it, so a long move could only be ended by cutting the power. It also goes out when the connection is closed, when the panel is left and when the tool is switched off.
- **Closing the window switches the tool off first** (classic window and Qt deck), instead of leaving a heater, a laser or a motor to the watchdog of the firmware, which latches an error, or to nothing at all for the outputs that have none.
- **No screen offers a setpoint above 445 °C** for the soldering iron and the hot air: the firmware refuses it and declares a latched critical error (the screens went up to 450).
- **The free tool configuration names all 25 tools** (it said "none selected" from the 13th), a paste pulse can no longer be continuous with nothing to stop it, and the exported graph data is what was measured, not what fitted the graph (and no longer grows without limit).
- Tests: 49 (before 39): the safe-off frames and the ceilings, the drill, the stop, the 25 tools and the paste pulse, in the classic encoder and in the Qt deck.

## [0.2.5] - Copy-log icon button

- **Copy-log button:** the activity log has a small copy icon (two sheets) that puts the whole log on the clipboard and flashes green when done.

## [0.2.4] - Thermal runaway guard and lifetime thermal counters (URTC firmware 0.3.2+/0.3.3+)

- `advanced_protocol.py`: `decode_quick_state()` reads `0x111` byte 4
  (thermal runaway fault code) and byte 5 (reset cause - bit0 = hardware
  watchdog); `decode_thermal_stats()` reads `0x1AB` (lifetime faults, heater-on
  seconds, last fault, F-RAM persisted); `evaluate_thermal_runaway_bench_test()`
  gives the pass/fail verdict of the bench procedure. Missing bytes from older
  firmware are "not reported", never zero.
- Detect shows `THERMAL RUNAWAY: <fault>` in the board state and logs a
  watchdog reset. New **Thermal counters** button (`0x1AA`) in the F-RAM panel
  of both the Tk UI and the Qt Quick deck.
- `docs/THERMAL_RUNAWAY_BENCH_TEST.md` (new): how to confirm the guard on a
  real board. READMEs in all 7 languages describe it; new strings in all 7
  `.lng` files.
- Tests: 4 new unit tests (`tests/test_advanced_protocol.py`) and a new
  check in `verify_qt_utility_panels.py`.

## [0.2.3] - The Qt Quick Tester can export a session that proves its log

- A new **Export session** button in the Qt Quick deck saves the activity log in `logs/` as a zip with `session_log.txt` and a `session_manifest.json` that names the log by its SHA-256 and size, with the Tester version, the port and whether it was connected, so a saved log can be shown to be unedited. It was already available in the Tk window; the label exists in the seven languages and two tests cover the bundle and the failure to create the folder.

## [0.2.2] - Session manifest in the debug bundle

- The exported debug bundle now includes session_manifest.json, which names the session log by its SHA-256 and byte count together with the tester version, transport, port, bitrate and active tool, so an edited log can be told apart from the original.

## [0.2.1] - Reproducible result records

- `tester_result_record.py`: a `ResultRecord` ties an outcome to the adapter, firmware version,
  bus, bitrate and a log file identified by its SHA-256, saves and loads as JSON, and checks
  the log against its hash when loaded so an edited log no longer matches its result.
  Seven new tests. Not yet wired into the test panels.

## [0.2.0] - Live frame-rate and bus-load readout in the deck header

The Passive Bus Window already showed a bus-load percentage for its own
short capture; nothing showed the live rate while just connected. Both
transports (SLCAN, SocketCAN) now count every frame they send or read into
a `BusStats` sliding window (`transport.stats`), so it works for every
reader in the app without touching any of them, and the Qt Quick deck
header shows `N fps | X% bus` once a second while connected. Same
estimate as the Passive Bus Window (47 framing bits + 8 per data byte
against 500 kbit/s, stuff bits not modelled). Hardware-free tests cover
the window maths and the instrumentation; not yet checked against a real
adapter.

## [0.1.9] - Qt Quick is now the real default UI

Verified, not assumed: every one of the 25 tool profiles' own commands
already had real, wired coverage in the Qt Quick deck (`qt_tester.py`/
`TesterDeck.qml`) - motion (8 profiles), drill, AOI, electromagnet,
spot/ultrasonic weld pulse, paste jetting, flying probe, thermal
inspection, the 5 watchdog-keepalive actuators (solder iron, laser, the
printer's own heater/layer fan, UV curing, hot-air rework), and vacuum/
scan-probe telemetry - each gated on identity match + explicit active
mode + a QML confirmation. Only the module docstring, in-app help text
(`QT_STAGED_LIMIT`, all 7 languages) and README still described this as
a bounded, motion-only deck. `urtc_tester.py` now launches Qt Quick by
default; `--legacy` opts into the original 25-panel Tkinter GUI instead
(kept, not removed). Neither UI has been checked against a real board
yet - this is a real default-mode change, not a claim that either path
is hardware-proven.

## [0.1.8] - Real-time bus load indicator on the Passive Bus Window

- The **Passive Bus Window** capture (Qt Quick deck) now also reports a real
  CAN bus load percentage alongside its existing frame/ID counts, plus a
  colour-coded bar (green/yellow/red at 40%/80% thresholds). The percentage
  is derived from the same real frame count and per-frame byte sizes the
  2-second capture window already collects - no separate tracking loop was
  needed. Per-frame bit cost uses the standard CAN 2.0A 11-bit-ID data-frame
  overhead (47 fixed bits) plus 8 bits per data byte actually seen, divided
  by the tester's own established 500 kbit/s SLCAN default
  (`BITRATE_500K_SLCAN_CODE`); bit stuffing is deliberately not modelled,
  so the estimate reads slightly low rather than ever overstating load.
  New `QT_BUS_LOAD` key across all 7 languages.

## [0.1.7] - Custom CAN Frame panel completes the Qt Quick migration, real About window, Chinese and Japanese added

- **Custom CAN Frame** is now available in the Qt Quick deck, completing
  its migration from the legacy Tkinter panel - the last of the
  tool-independent utility panels. Same real validation as the legacy
  panel (11-bit ID range, DLC≤8, space-separated hex bytes) and the same
  no-profile-gating semantics (only `canUseUtilityPanels`: connected,
  active-check mode, not busy - this panel can address any CAN ID,
  unlike every profile-gated action elsewhere in the deck). "Repeat
  every" periodic resend is a real QML `Timer` reading the live text
  fields each tick (not a Python thread re-checking stale copies), so an
  edit mid-run takes effect immediately without stopping/restarting,
  matching the legacy panel's own re-parse-per-tick behavior. Periodic
  ticks stay silent on an ordinary send and only log on a parse-failure
  transition (start/stop/skip/resume) - logging every tick at a fast
  interval would otherwise flood the 14-entry activity log with nothing
  else. Disconnecting force-stops any running periodic resend, the same
  real safety net `_stop_all_watchdogs()` already gives every other
  periodic send.
- **Real About window**, matching HYDRA-UMC-STUDIO's own `About.tsx` and
  URTC-FLASHER's own Tkinter AboutDialog: a tagline, a one-paragraph
  description, and a real Version/Author/Email/License info block, not
  just a banner and one line of text. New `TITLE_ABOUT`/`ABOUT_TAGLINE`/
  `ABOUT_DESCRIPTION`/`ABOUT_VERSION`/`ABOUT_AUTHOR`/`ABOUT_EMAIL`/
  `ABOUT_LICENSE`/`BTN_CLOSE` keys across all 7 languages, replacing the
  old `LBL_ABOUT_AUTHOR` - full key parity verified.

- The Qt Quick deck's own header `ToolBar` relied on the Basic style's
  implicit sizing, which collapsed to 0 height for this specific window -
  the branding/status text all overlapped at the top-left corner instead
  of laying out in a real row. The same real bug HYDRA-UMC-SUITE's own
  Qt Quick shell already found and fixed (an explicit `height: 84`,
  sized to fit the header's own 50px icon plus its Card/RowLayout
  margins) - never propagated back to this sibling app until now.
- **`QT_PASSIVE_HELP` was defined twice in every one of the 7 `.lng`
  files** (and in `qt_tester.py`'s own fallback dict) with two different
  meanings - the transport-mode explanation next to the Listen-Only
  toggle, and the Passive Bus Window capture explanation. The second
  definition silently won in every language, so the transport-mode
  toggle showed the wrong help text ("Capture live CAN traffic for two
  seconds...") instead of its own ("Passive transport mode. Probe
  commands are blocked."). Renamed the capture-window one to
  `QT_PASSIVE_WINDOW_HELP` everywhere (language files, Python fallback,
  `TesterDeck.qml`) - each now shows its own real text.

- The Qt Quick deck now exposes the complete real legacy profile catalogue
  and a deliberately bounded one-shot motion action for the existing motion
  profiles. The backend requires a connected active transport, a matching
  probed identity and an allowed profile; QML then requires a second operator
  confirmation immediately before it sends the existing 0x120 command.
  Advanced actuator and configuration flows remain in the established Tkinter
  panels pending physical validation.
- The Qt Quick deck now also migrates the real one-shot drill, AOI,
  electromagnet, weld-pulse and paste-jetting frame layouts, plus the
  established watchdog-backed solder, laser, printer heater/layer fan, UV
  and hot-air outputs. Energising actions receive a second confirmation; a
  stop/disconnect sends the matching safe-off frame. Telemetry-only,
  external-machine and multi-packet profiles remain explicitly unavailable
  rather than receiving a simulated control.
- The printer profile additionally exposes the established one-shot hotend
  fan and extruder frame paths. The watchdog heater frame always carries zero
  extruder steps, preventing temperature maintenance from repeating motion.
- Added a hardware-free control-protocol unit suite. It exercises bounded
  command payloads, crimp routing, safe-off watchdog frames and isolated
  telemetry fixtures without importing a GUI runtime or opening a CAN
  transport. The baseline CI workflow runs the suite.
- The Flying Probe profile now exposes its established ADS1115 configuration,
  conversion trigger and bounded result-read sequence in the Qt Quick deck.
- The Thermal Inspection profile now triggers and reads the established,
  bounded 48-chunk calibrated frame sequence in a worker, then renders the
  received cells in a Qt Quick grid. Missing chunks remain visibly absent;
  the operation never substitutes fixture data for a device response.
- The Qt Quick deck now includes a bounded **Passive bus window**. It is
  available only after a listen-only connection and captures two seconds of
  real received traffic, displaying frame/CAN-ID counts and a capped sample.
  It has no transmit path and is intentionally unavailable in active-check
  mode; the separately armed identity probe remains unchanged.
- The Qt Quick transport selector cannot refresh or switch ports while a
  connection is active. The same guard is enforced by the backend, not only
  by the visual control.
- The Qt Quick transport selector now uses the actual discovered SocketCAN
  interface set instead of guessing from names such as `can0`, so valid
  interfaces including `vcan0` are routed to SocketCAN correctly.
- Qt Quick worker logs are now marshalled to the GUI thread before the QML
  log model changes, avoiding a possible cross-thread UI race during
  connection and identity probes. Selecting `--qtquick` without PySide6
  now returns a clear dependency message rather than an import traceback.
- Fixed `urtc_tester.py` crashing on every launch (`NameError: name 'sys'
  is not defined`) - the `--qtquick` mode check at the top of the file
  used `sys.argv` without `sys` ever being imported. Both the default
  Tkinter mode and `--qtquick` were affected; `run.bat`/`run.sh` never
  actually got the app running.
- A staged Qt Quick desktop deck can now be launched with
  python urtc_tester.py --qtquick. It uses the real SLCAN/SocketCAN
  transports for connection and begins in real listen-only mode. Its
  explicitly armed identity check emits only the documented 0x110 and 0x7F8
  queries, then reports the active-tool and version responses. It does not
  expose actuator controls; the established Tkinter application remains the
  default while its 25 tool panels are migrated safely.
- PyInstaller scripts now collect the Qt Quick/QML runtime and the staged
  command-deck entry point.
- A full dark navy/cyan command-deck presentation now wraps the established
  live-CAN UI: product/status header, real 16px rounded canvas cards on the
  connection and session-log surfaces, 10px curved primary actions, plus
  coherent tab surfaces,
  high-contrast controls, readable tool navigation and a dark monospace
  session log. It is visual-only; monitoring, routing and safety flows are
  unchanged.
- The fixed connection panel now displays the official animated HYDRA-UMC
  mark. Tkinter plays twelve bundled PNG frames rendered from
  `assets/HYDRA_UMC_ICON.svg`, so both source and PyInstaller runs retain the
  animation without adding a heavyweight GUI runtime dependency. The
  URTC-specific native window/taskbar icon remains static and unchanged.
- `tools/render_hydra_umc_icon_frames.py` regenerates those frames with
  PySide6 when the source SVG changes. PySide6 is also the runtime
  dependency of the explicit Qt Quick deck.

- New `language/chinese.lng` (简体中文) and `language/japanese.lng` (日本語),
  full translation of all 349 keys, matching the coverage of the existing
  english/spanish/italian/french/german files. Added to `tester_config.py`'s
  own `AVAILABLE_LANGUAGES` list, which the Language menu builds from
  dynamically - no other UI code needed changing. Verified two ways: a real
  `load_language()` call for both new files confirmed all 349 keys present
  with zero gaps or extras against `english.lng`, and a real Tkinter
  `TesterGUI` instantiation confirmed both new entries render correctly in
  the actual Language menu alongside the other 5. New `README_zho.md` /
  `README_jpn.md` documentation translations, plus the 5 existing README
  files' language selectors updated to link them. Doesn't bump
  `TESTER_VERSION` on its own - this project's own versioning convention
  only advances it on a real `build_exe.bat`/`build_exe.sh` packaged build.

- SLCAN reception now discards impossible CAN 2.0 DLC values (`9`-`F`) rather
  than passing oversized frames to GUI handlers. Valid standard frames are
  unaffected.

## [0.1.6] - The protocol boundary can no longer turn invalid input into a different valid command

Found on code review:

- **`advanced_protocol.py`'s `bounded_int()`** used to silently CLAMP an
  out-of-range value into range (a garbled 9999999999-step motion
  request became the protocol's own 4294967295 maximum - a real,
  different command, not an error). Now strictly rejects anything
  malformed or out of range; a genuinely display-only clamp (the RGB
  status/ring LED color, explicitly cosmetic - see
  `global_status_frame`'s own comment) keeps the old clamping behavior
  through a new, separately-named `clamp_for_display()` instead. Also
  now rejects a bare `bool` even though `isinstance(True, int)` is true
  in Python.
- **`motion_frame`/`drill_frame`'s own `direction` ternary**
  (`0x01 if direction == "forward" else 0x00`) let ANY unrecognized
  value - a typo, wrong case, a bool, a forged/stale UI state - silently
  fall through to the `else` branch and encode as the OTHER, opposite,
  equally-valid physical direction, instead of being rejected. New
  `_direction_byte()` validates against the exact two labels a command
  actually supports. The real UI only ever offering these two labels
  through an enum control is a UI constraint, not a protocol-boundary
  guarantee against a forged call - the same class of duplicated bug was
  also found and fixed in `qt_tester.py`'s own separate inline
  encoding (`sendMotion`/`sendDrill`, plus its own separate `_bounded_int`
  static method, same clamp-to-reject fix) and in the legacy Tkinter
  `tester_tool_panels.py`'s own inline motion/drill direction checks -
  three independently duplicated copies of the same real bug, all
  fixed. `tester_tool_panels.py`'s own numeric step-count clamp (an
  explicit, documented `struct.pack` overflow guard, not a
  direction-style "different command" risk) was deliberately left as-is.
- 6 new tests in `tests/test_advanced_protocol.py` (out-of-range
  rejection across motion/weld/paste, the bool rejection, the
  deliberate display-clamp exception, and unrecognized-direction
  rejection for both `motion_frame` and `drill_frame`); 2 existing
  tests that had asserted the old clamping as correct behavior updated
  to their new, real in-range values.
- Removed 6 dangling references to two private tracking
  documents across `CHANGELOG.md` and `tester_tool_panels.py` - neither
  file is tracked in this repo.

Verified with `python tools/build_test.py` (this repo's own real CI
check - `PYTHON_COMPILE=PASS`, `UNIT_TESTS=PASS` 20/20, `QML_I18N=PASS`,
`BUILD_TEST=PASS`) and a direct load of all 7 `.lng` files confirming
the new `LOG_TOOL_MOVE_BLOCKED_DIRECTION` key.

## [0.1.5]

- **The Qt Quick deck now has real Global Controls / Expansion Board /
  F-RAM sections**, matching the 3 real Tkinter tabs of the same names -
  the last major real gap left in the deck. Unlike every tool-specific
  advanced control migrated so far, none of this is gated by which tool
  profile is selected (see tester_common_panels.py's own
  `CommonPanelsMixin`): Status LED/ring LED/OLED mode (any tool, one
  plain Send, no confirmation - low-stakes, reverts to automatic after
  10s if the override lapses); CONN_EXPANSION's generic SPI passthrough
  (1-7 raw bytes, real request/response) plus a TMC_DIAG0 level query;
  and the FM24CL64B's recovered state (query, plus a real, genuinely
  destructive **Erase** - the one action here that asks for the same
  real confirmation every other hazardous action in this deck already
  requires) alongside 3 real read-only EEPROM fields (expansion board
  type, MLX sensor variant, free tool configuration, peripheral
  info/serial - all four only ever written by the Flasher, never by
  this tool).
- New `_run_query()` in `qt_tester.py` - one real generic bounded
  request/response worker every one of the 7 queries above shares
  (send an optional request, wait up to 1s for the matching response
  CAN ID, decode, emit through one shared `_queryResult` signal keyed
  by which real query it was) - not 7 near-duplicate workers.
- New pure decoders in `advanced_protocol.py`
  (`global_status_frame`/`spi_passthrough_frame`/`decode_spi_response`/
  `decode_diag0`/`decode_fram_state`/`decode_expansion_board_type`/
  `decode_mlx_sensor_variant`/`decode_free_tool_config`/
  `decode_peripheral_info`) - 9 new hardware-free unit tests.
- The right-hand card **now scrolls** - real content no longer reliably
  fit the window's own `minimumHeight: 680` once these 3 new sections
  were added; the Activity Log's own real height, previously
  `Layout.fillHeight: true` against a fixed-height parent, is now a
  real fixed 220px viewport instead (meaningless inside a now-scrolling
  container).
- New `verify_qt_utility_panels.py` (repo root, not `tests/` - same
  real reason as `verify_qt_telemetry_watch.py`): a fake transport
  answers each real request/response pair from a separate thread: real
  Global Status frame shape (and a real invalid-mode rejection), real
  SPI round trip, a real F-RAM erase (verified against the real
  documented magic payload), the 3 read-only EEPROM queries, a genuine
  timeout producing its own real "no response" text rather than
  hanging or reusing a stale value, listen-only correctly blocking
  every one of these (unlike telemetry watching, all of them genuinely
  transmit), and a final real QML load with zero warnings.
- **Custom CAN Frame - the one remaining Tkinter tab - was deliberately
  NOT migrated in this pass.** Every other advanced control in this
  deck (including the ones added here) is a specific, documented,
  bounded protocol for a known real register; Custom CAN Frame is a
  genuinely open-ended raw-frame sender (any CAN ID, any 0-8 data
  bytes, with an optional unattended periodic repeat) - a real,
  qualitatively different risk profile from everything else this deck
  has ever exposed, and porting it deserves its own explicit decision
  rather than folding it into this same pass.

## [0.1.4]

- **The Qt Quick deck now watches real, continuous telemetry for Vacuum
  Pickup and Scan Probe** - the last 2 real tool profiles with no
  advanced-control panel at all in the deck (both are telemetry-only:
  neither has a single command to send). A new `watchTelemetry()`/
  `stopTelemetryWatch()` pair starts/stops a real background read loop
  (the same `threading.Event`-per-key shape `_start_watchdog`/
  `_stop_watchdog` already use for a periodic send, adapted for a
  continuous read instead), holding the same `busy` gate every other
  read operation already does - this transport can only be read from one
  thread at a time - except `stopTelemetryWatch()` itself, which (like
  `_stop_watchdog`) is deliberately not busy-gated, so a running watch
  can always be stopped. Unlike every other advanced control, watching
  telemetry is available in listen-only mode too, since it never
  transmits a single frame - confirmed with a real assertion that
  `canWatchTelemetry` stays true while `canActuateSelectedProfile`
  (the general command gate) is correctly false.
- New pure decoders `decode_vacuum_frame()`/`is_scan_probe_impact()` in
  `advanced_protocol.py` - the one real place either shape is decoded;
  `decode_telemetry_fixture()`'s own vacuum case and the live Qt Quick
  watch both now call the same function rather than duplicating it.
- New `verify_qt_telemetry_watch.py` (repo root, not `tests/` - needs a
  real PySide6 event loop, kept out of the hardware-free suite on
  purpose): a fake transport feeds real frames through a real
  `queue.Queue` from the test thread, and real assertions cover the
  full watch lifecycle - start, live value updates via the real
  cross-thread Signal path, an unrelated frame on the wire correctly
  ignored, double-start blocked, stop-while-busy working, a real
  identity mismatch refusing to start a watch at all, and listen-only
  mode correctly still allowed.

## [0.1.3]

- **Converted every remaining `ttk.Button` in the tool-specific panels to
  the app's own `RoundedDeckButton`** (`tester_common_panels.py`,
  `tester_tool_panels.py`, `tester_panel_helpers.py` - 31 call sites) -
  the real, larger follow-up v0.1.2's own changelog entry named. Both
  files are real mixins into `TesterGUI` (per their own module
  docstrings), so `self._new_deck_button` was already reachable at every
  one of these call sites without any further plumbing - a mechanical,
  low-risk change verified with a real launch plus a real syntax check
  of all 3 files.

## [0.1.2]

- **Real user feedback: button shapes and the header didn't fully match
  HYDRA-UMC-UPDATER's own visual language, despite `RoundedDeckCard`/
  `RoundedDeckButton` already existing for exactly that purpose.**
  Found the real, concrete gap: several genuinely visible buttons
  (Refresh, Auto-Detect, Export Debug Bundle, and both the License/About
  dialogs' own Accept/Close) were still plain `ttk.Button` instead of
  the app's own `RoundedDeckButton` - now consistent. Separately, the
  animated HYDRA-UMC mark used to live inside the Connect card, nowhere
  near the app name/slogan - moved into the header row itself
  (`_build_command_deck_header`), directly left of the "URTC Tester"
  wordmark, matching UPDATER's own icon-left header layout. Many more
  `ttk.Button` calls remain in the individual tool panels
  (`tester_common_panels.py`/`tester_tool_panels.py`) - not converted
  in this pass, a real, larger follow-up (those are standalone
  functions without direct access to the app's own
  `_new_deck_button` factory today).

## [0.1.1] - Export live graphs to CSV

- `_create_live_graph()` (`tester_panel_helpers.py`) now keeps its own
  unbounded history alongside the rolling display window it already had,
  and a new "Export CSV" button under each graph (solder iron, hotend
  nozzle, hot-air nozzle temperature) writes that full history to a
  file the operator picks. The live canvas stays a short rolling window
  on purpose (that's for watching a trend, not logging one) - the
  export is deliberately backed by its own separate, never-trimmed list,
  since exporting only the last 60 rolling points "for external
  analysis" would defeat the point.
- Verified with a real Tk instantiation (no display needed via the
  offscreen-safe test itself creating a real, if hidden, root window):
  fed 4 real values through `add_point`, invoked the real export button,
  and confirmed the written CSV has the correct header and all 4 rows
  with the right values.

## [0.1.0]

- **Versioning policy adopted (ecosystem-wide).** `TESTER_VERSION`
  normalized from the 2-part `"0.1"` to the 3-part `"0.1.0"`. Added
  `bump_version.py`, invoked by both `build_exe.bat` and `build_exe.sh`
  right before the PyInstaller step, which auto-increments the version
  with a base-10 carry rule (e.g. `0.1.9` → `0.2.0`). Running from source
  never bumps it - only an actual packaged build does. `README.md` and its
  4 translations updated to document the scheme; this `CHANGELOG.md`
  created as the seed of the version history going forward. The
  `;$FILEVERSION=1.1` line in `tester_common_panels.py` was checked and
  left untouched - it's a fixed literal inside the PEAK PCAN-View `.trc`
  export format (an external trace-file convention), unrelated to this
  tool's own version number.
- Both build scripts now also print a startup banner (project name, what
  the script does, author, license) and pause before closing on both
  success and failure, so a window opened by double-clicking the script
  never disappears before its output can be read.

## Earlier history

### [0.1]

Work done across several passes while `TESTER_VERSION` was `"0.1"`,
newest first.

- **Known-issues review, 2 rounds:** completed translation
  coverage in `tester_common_panels.py` - 11 new strings across all 5
  languages (DIAG0 level text, "no response" branches for
  expansion/MLX/free-config/peripheral-info queries, and the F-RAM state
  readout, including embedded `on`/`off`/`YES`/`no` values that used to be
  hardcoded English), verified with a real Tkinter build of the full GUI
  in each language plus a simulated CAN bus exercising every modified
  query branch. Separately, added `grid_columnconfigure` weights to
  `conn_frame` (the top connection bar) so its columns share extra window
  width sensibly instead of leaving it blank on the right, verified with a
  real `Tk()` window. Left untouched, by design: power/speed
  re-confirmation policy for an already-active laser/drill, main-thread
  serial I/O blocking in keepalives, "soft" SocketCAN listen-only, Bus-Off
  vs Error-Passive distinction, and firmware mailbox starvation (out of
  scope for this repository).
- **Fixes found on code review:** fixed a real race between `clear_all()`
  (run on every panel rebuild / Detect) and `wait_for_one()` (used by
  background health polling, Self-Test, and query buttons) silently
  dropping in-flight waiters - split into a separate waiter registry from
  the persistent panel-handler registry. `_bus_health_worker` no longer
  dies silently for the rest of the session if the CAN adapter disconnects
  mid-poll. `_clear_tool_panel()` no longer cancels the global "custom
  frame" periodic-send keepalive when a tool panel rebuilds. Synchronized
  all 5 READMEs (2 missing sections, 1 missing Known Limitations bullet).
- **Hardware/protocol catch-up:** corrected inverted DIAG0 polarity
  readout after the diode-OR + pull-down hardware topology change (was
  showing HIGH/LOW backwards). `_detect_active_tool_worker` hardened with
  the same try/finally pattern already used elsewhere, so a mid-detection
  disconnect can no longer leave the Detect button permanently disabled.
  Added the MLX9064x sensor-variant query control (`0x1A7`). Version
  migrated project-wide from `0.0` to `0.1`; splash/banner assets,
  screenshots and README version references updated to match (found and
  fixed in 3 separate follow-up passes after the initial migration missed
  a duplicated `/images/` copy, real screenshots, and a bare "0.0" without
  a leading "v").

### [0.0]

Work done across several passes while `TESTER_VERSION` was `"0.0"`,
newest first.

- **Full tool/expansion-board coverage, restructuring:** built the tool
  panels for all remaining tool profiles so the Tester genuinely supports
  the full 25-tool, 6-expansion-board lineup (was previously silently
  unsupported for 13 of them). Split the single-file tool into 8 modules
  by responsibility (mixin-based architecture: `CommonPanelsMixin`,
  `PanelHelpersMixin`, `ToolPanelsMixin` combined into `TesterGUI`).
  Restructured the main window from a 3-column layout into a fixed
  connection bar plus a 5-tab notebook, with window size verified
  quantitatively (`winfo_reqheight()` vs `winfo_height()`), not just by
  eye. Added a full menu bar (File / Language / Help). README translated
  into Spanish, Italian, French and German (English already existed).
- **Internationalization:** added the `language/` `.lng` file system and
  the `_()` lookup helper, English and Spanish first, then Italian, French
  and German - a 5-language selector replacing the original
  English/Spanish checkbox. Designed a safe pattern
  (`_translated_combobox`) for the 5 comboboxes whose selected value is
  compared directly against an English string in the CAN-send logic, so
  translating the display text couldn't silently break what actually gets
  sent - verified by checking the real CAN bytes sent after a simulated
  language-translated selection, not just the displayed text.
- **External audits (5th and 6th rounds):** 5th audit (25 findings) - 17
  real fixes (thread-safety races, unvalidated Spinbox input, TRC/ASC
  export timestamp corruption, an independent copy of the SLCAN code that
  had drifted from earlier fixes elsewhere), 4 confirmed false positives,
  4 documented/known limitations. 6th audit (27 findings) - 13 real fixes
  (missing `HAVE_SERIAL` checks, a write lock missing around the actual
  port/socket write, event-queue flooding under high CAN traffic batched
  into a 50ms flush, a real bug where a failed frame send in a tuple
  silently skipped the remaining sends), 10 confirmed false positives
  (several verified empirically rather than taken on faith), 3 more
  attributable to the auditor reading a truncated view of the file.

---

Earlier work (initial feature set: CAN frame injector, raw bus monitor,
live telemetry graphs, `.trc`/`.asc` log export, Pass/Fail self-test, and
the original single-file `V0.0` tool) predates this changelog's level of
detail.
