@echo off
REM Run this file while connected to the internet.
set "WHEELS=D:\Python_Offline_Setup\packages\wheels"
if not exist "%WHEELS%" mkdir "%WHEELS%"
python -m pip download --only-binary=:all: --dest "%WHEELS%" opencv-python numpy pillow
python -m pip download --only-binary=:all: --dest "%WHEELS%" PySide6
python -m pip download --only-binary=:all: --dest "%WHEELS%" pandas matplotlib scipy scikit-learn
python -m pip download --only-binary=:all: --dest "%WHEELS%" pytest requests PyYAML tqdm
echo.
echo Review any pip errors before using the repository offline.
pause
