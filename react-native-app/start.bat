@echo off
echo Installing dependencies...
call npm install

echo.
echo Starting Expo...
call npx expo start

pause
