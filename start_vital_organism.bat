@echo off
REM Launch DAS-Vital-AGI Always-On Local Goal-Driven Infinite-Polling Organism & Dashboard (:8795)
cd /d "%~dp0"
echo Starting DAS-Vital-AGI Autopoietic Organism on http://127.0.0.1:8795/ ...
python das_vital\vital_daemon.py --port 8795 --pause-sec 16 --target-hours 24.0
