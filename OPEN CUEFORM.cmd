@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "OPT="
set "PYTHONDONTWRITEBYTECODE=1"
for %%F in (qstudio.py advisor.py spectral.py CUEFORM.html) do if not exist "Engine\%%F" goto missing
if exist "Runtime\Scripts\python.exe" (
  set "PY=%CD%\Runtime\Scripts\python.exe"
  set "BG=%CD%\Runtime\Scripts\pythonw.exe"
  goto verify
)
set "PY=python.exe"
set "BG=pythonw.exe"
where py.exe >nul 2>nul
if not errorlevel 1 (
  set "PY=py.exe"
  set "BG=pyw.exe"
  set "OPT=-3"
)
:verify
"%PY%" %OPT% -B -c "import sys,struct; sys.exit(int(sys.version_info[:2] < (3,11) or struct.calcsize('P') != 8))" >nul 2>nul
if errorlevel 1 goto setup
if not exist "Runtime\Scripts\python.exe" (
  echo Setting up CUEFORM in this folder. The first launch needs internet access.
  "%PY%" %OPT% -B "Install.py"
  if errorlevel 1 goto setup
  set "PY=%CD%\Runtime\Scripts\python.exe"
  set "BG=%CD%\Runtime\Scripts\pythonw.exe"
  set "OPT="
)
if exist "%BG%" goto launch
where "%BG%" >nul 2>nul
if errorlevel 1 goto console
:launch
start "" "%BG%" %OPT% -B "Engine\qstudio.py"
if not errorlevel 1 exit /b
:console
"%PY%" %OPT% -B "Engine\qstudio.py"
if errorlevel 1 pause
exit /b
:setup
echo CUEFORM needs 64-bit Python 3.11 or newer. See START HERE.txt or https://www.python.org/downloads/
pause
exit /b 1
:missing
echo Extract the entire CUEFORM release before starting it.
pause
exit /b 1
