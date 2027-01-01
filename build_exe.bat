@echo off
REM HYDRA_UMC_SCRIPT_STANDARD_HEADER_BEGIN
REM *****************************************************************************
REM Project   : URTC-TESTER
REM Script    : build_exe.bat
REM Purpose   : Incremental standalone executable build and packaging workflow.
REM Author    : JuanenRac (Electro Hobby 3D)
REM Email     : electrohobby3d@gmail.com
REM Copyright : (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
REM License   : GPL-3.0-or-later - see LICENSE
REM *****************************************************************************
REM HYDRA_UMC_SCRIPT_STANDARD_HEADER_END
REM HYDRA_UMC_SCRIPT_STANDARD_BANNER_BEGIN
echo.
echo *****************************************************************************
echo * URTC-TESTER - build_exe.bat
echo * Mode      : BUILD (no version change)
echo * Author    : JuanenRac (Electro Hobby 3D)
echo * Email     : electrohobby3d@gmail.com
echo * Copyright : (C) 2026 JuanenRac
echo * License   : GPL-3.0-or-later - see LICENSE
echo * ------------------------------------------------------------------------- *
echo * 1. Read the project version (compiling never changes it; run bump.py to raise it).
echo * 2. Run this project's declared build, verification and packaging commands.
echo * 3. Report the result and keep an interactive terminal open.
echo *****************************************************************************
echo.
REM HYDRA_UMC_SCRIPT_STANDARD_BANNER_END
setlocal EnableDelayedExpansion
rem Keep the window open for people, never in automation (CI / URTC_CI).
set "KEEP_OPEN=pause"
if defined CI set "KEEP_OPEN=ver >nul"
if "%URTC_CI%"=="1" set "KEEP_OPEN=ver >nul"
python -m pip install --upgrade pip >nul
python -m pip install --require-hashes -r requirements.lock
python -m pip install --require-hashes -r requirements-build.lock
echo       Done.
echo.

echo [2/6] Cleaning previous build...
REM Clean slate before compiling - see build_exe.sh for the reasoning.
if exist build rmdir /s /q build
REM Only what this script writes goes: dist\ also keeps prepared releases.
if exist dist\language rmdir /s /q dist\language
if exist dist\plans rmdir /s /q dist\plans
if exist dist\URTC_Tester.exe (
    del /f /q dist\URTC_Tester.exe
    if exist dist\URTC_Tester.exe (
        echo       ERROR: couldn't remove dist\URTC_Tester.exe - is it currently running?
        echo       Close it first, then run this script again.
        %KEEP_OPEN%
        exit /b 1
    )
)
echo       Done.
echo.

echo [3/6] Reading TESTER_VERSION (compiling never changes it; raise it with bump.py first)...
REM Versioning policy: compiling never changes TESTER_VERSION. Raise it
REM explicitly with bump.py (see bump_version.py for the base-10 odometer
REM carry, e.g. 1.1.9 -> 1.2.0) BEFORE building.
REM The bump happens before the compilation (the .exe must carry the new
REM number), so a build that fails afterwards puts the files the bump
REM touched back as they were: a failed build must not leave the tree on a
REM version that was never built.
set "BUMP_BACKUP=%TEMP%\urtc_tester_bump_backup"
if exist "%BUMP_BACKUP%" rmdir /s /q "%BUMP_BACKUP%"
mkdir "%BUMP_BACKUP%"
for %%f in (tester_config.py urtc.project.json CHANGELOG.md README*.md) do (
    if exist "%%f" copy /Y "%%f" "%BUMP_BACKUP%\%%f" >nul
)
REM HYDRA_UMC_SCRIPT_STANDARD_VERSION_STEP
echo       Reading the project version (compiling never changes it; raise it with bump.py first)...
REM HYDRA_UMC_SCRIPT_STANDARD_VERSION_CAPTURE_BEFORE
for /f "usebackq delims=" %%V in (`python -c "import json; print(json.load(open(r'%~dp0urtc.project.json', encoding='utf-8'))['version'])"`) do set "HYDRA_UMC_VERSION_BEFORE=%%V"
REM HYDRA_UMC_SCRIPT_STANDARD_VERSION_CAPTURE_AFTER
for /f "usebackq delims=" %%V in (`python -c "import json; print(json.load(open(r'%~dp0urtc.project.json', encoding='utf-8'))['version'])"`) do set "HYDRA_UMC_VERSION_AFTER=%%V"
if not defined HYDRA_UMC_VERSION_BEFORE set "HYDRA_UMC_VERSION_BEFORE=unknown"
if not defined HYDRA_UMC_VERSION_AFTER set "HYDRA_UMC_VERSION_AFTER=unknown"
echo.
echo *****************************************************************************
echo * VERSION UNCHANGED BY THIS BUILD
echo * v%HYDRA_UMC_VERSION_BEFORE% ^> v%HYDRA_UMC_VERSION_AFTER%
echo * Raise the version explicitly with bump.py before a release build.
echo *****************************************************************************
echo.
echo.

echo [4/6] Compiling URTC_Tester.exe with PyInstaller...
REM --icon sets what Explorer/the taskbar shows for the .exe file itself -
REM separate from root.iconphoto() in the code, which sets the title-bar/
REM Alt-Tab icon of the running window. Both need setting for a consistent
REM icon everywhere.
REM --hidden-import for each of this project's own modules - see the
REM Linux build script's identical comment for the full reasoning.
python -m PyInstaller --onefile --windowed --noconfirm --name "URTC_Tester" ^
    --icon "assets\urtc_icon.ico" ^
    --add-data "assets;assets" ^
    --hidden-import tester_config ^
    --hidden-import tester_transports ^
    --hidden-import tester_bus_monitor ^
    --hidden-import advanced_protocol ^
    --hidden-import tester_result_record ^
    --hidden-import tester_selftest ^
    --hidden-import tester_telemetry ^
    --hidden-import tester_autodetect ^
    --hidden-import tester_trace_export ^
    --hidden-import urtc_ui ^
    --hidden-import qt_tester ^
    --hidden-import PySide6.QtQml ^
    --hidden-import PySide6.QtQuick ^
    --hidden-import PySide6.QtQuickControls2 ^
    --collect-all PySide6.QtQuick ^
    --collect-all PySide6.QtQuickControls2 ^
    urtc_tester.py
if not exist dist\URTC_Tester.exe (
    echo       ERROR: PyInstaller did not produce dist\URTC_Tester.exe - see the output above.
    echo       Restoring the files the version bump changed.
    for %%f in ("%BUMP_BACKUP%\*") do copy /Y "%%f" "%%~nxf" >nul
    %KEEP_OPEN%
    exit /b 1
)
echo       Done.
echo.

echo [5/6] Copying files that must sit next to the .exe, not inside it...
REM language/ is deliberately NOT bundled into the .exe itself (unlike
REM assets above) - it's meant to stay editable without a rebuild, same
REM reasoning as the flasher's own firmware\ folder. Without this, the
REM built .exe would have nowhere to find its translation files, since
REM LANGUAGE_FOLDER resolves next to the executable, not inside
REM PyInstaller's bundled data.
if exist language (
    if not exist dist\language mkdir dist\language
    xcopy /e /i /y language dist\language >nul
    echo       Copied language\ into dist\language\
)
if exist plans (
    if not exist dist\plans mkdir dist\plans
    xcopy /e /i /y plans dist\plans >nul
    echo       Copied plans\ into dist\plans\
)
REM README.md and LICENSE: read directly by the Help menu's Readme/License
REM entries (tester_config.base_dir - next to the .exe, same reasoning as
REM language above). Missing from dist/ meant those menu entries had
REM nothing to open in a built .exe, even though they worked fine running
REM from source. README_*.md (README_spa.md, README_ita.md, etc.) are the
REM per-language versions the Readme menu entry picks up automatically
REM based on the active language - copied via a for loop rather than
REM listing each language explicitly, so a new translation added later is
REM picked up without editing this script again.
if exist README.md (
    copy /Y README.md dist\README.md >nul
    echo       Copied README.md into dist\
)
for %%f in (README_*.md) do (
    copy /Y "%%f" "dist\%%f" >nul
    echo       Copied %%f into dist\
)
if exist LICENSE (
    copy /Y LICENSE dist\LICENSE >nul
    echo       Copied LICENSE into dist\
)
echo       Done.
echo.

echo [6/6] Build complete.
echo  ===============================================================
echo   dist\URTC_Tester.exe is ready to run - no Python needed.
echo  ===============================================================
echo.
%KEEP_OPEN%
