@echo off
setlocal

echo ====================================================================
echo  CESCT Telugu Concordance and Chandas Workbench -- Windows EXE Build
echo ====================================================================

cd /d "%~dp0"

echo [1/4] Initializing pre-populated SQLite lexicon database...
python db\init_db.py
if errorlevel 1 (
    echo ERROR: Failed to initialize db\lexicon.db
    exit /b 1
)

echo [2/4] Verifying bundled Noto Telugu fonts...
if not exist "assets\fonts\NotoSansTelugu-Regular.ttf" (
    echo ERROR: Missing assets\fonts\NotoSansTelugu-Regular.ttf
    exit /b 1
)
if not exist "assets\fonts\NotoSerifTelugu-Regular.ttf" (
    echo ERROR: Missing assets\fonts\NotoSerifTelugu-Regular.ttf
    exit /b 1
)

echo [3/4] Running PyInstaller (--onefile --windowed via build.spec)...
python -m PyInstaller --noconfirm --clean build.spec
if errorlevel 1 (
    echo ERROR: PyInstaller build failed!
    exit /b 1
)

echo [4/4] Build complete!
if exist "dist\TeluguConcordance.exe" (
    echo Standalone executable created at:
    echo   %CD%\dist\TeluguConcordance.exe
) else (
    echo ERROR: dist\TeluguConcordance.exe not found!
    exit /b 1
)

endlocal
