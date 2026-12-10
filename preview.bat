@echo off
rem Build the Dentsu Japan portfolio on this computer and open it in the browser.
rem Needs Python 3.11 or newer (python.org). First run installs everything (a few minutes).
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Setting up, first run only...
  python -m venv .venv || goto :nopython
  .venv\Scripts\python -m pip install -q -r requirements.txt || goto :fail
)
.venv\Scripts\python -m engine.build editions\dentsu-japan.yaml || goto :fail
.venv\Scripts\python -c "import glob,os,webbrowser;f=max(glob.glob('output/dentsu-japan-2*.pdf'),key=os.path.getmtime);webbrowser.open('file:///'+os.path.abspath(f).replace(os.sep,'/'))"
goto :eof
:nopython
echo Python was not found. Install it from https://www.python.org/downloads/ and tick "Add to PATH".
pause
goto :eof
:fail
echo The build stopped. Read the message above.
pause
