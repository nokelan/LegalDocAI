@echo off
cd /d %~dp0
set DIST=dist\AI법률문서도우미

if not exist "%DIST%" (
  echo 먼저 build.bat을 실행하세요.
  pause
  exit /b
)

copy config.json "%DIST%\config.json" >nul
copy API_KEY_GUIDE.md "%DIST%\API_KEY_GUIDE.md" >nul

echo 배포 준비 완료: %DIST%
echo 폴더 전체를 고객에게 전달하세요.
pause
