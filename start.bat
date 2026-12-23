@echo off
echo.
echo ============================================================
echo 👻 GHOST IMPERIUM PRO - Quick Start
echo ============================================================
echo.

REM Check if EXE exists
if exist "dist\GHOST_IMPERIUM_PRO\GHOST_IMPERIUM_PRO.exe" (
    echo ✅ Starting GHOST IMPERIUM PRO...
    start "" "dist\GHOST_IMPERIUM_PRO\GHOST_IMPERIUM_PRO.exe"
) else (
    echo ❌ EXE not found! Run build_exe.py first
    echo.
    echo Building now...
    python build_exe.py
    if exist "dist\GHOST_IMPERIUM_PRO\GHOST_IMPERIUM_PRO.exe" (
        echo ✅ Build complete! Starting...
        start "" "dist\GHOST_IMPERIUM_PRO\GHOST_IMPERIUM_PRO.exe"
    ) else (
        echo ❌ Build failed. Check errors above.
    )
)

pause
