@echo off
cd /d %~dp0
echo PyInstaller 설치 확인 중...
python -m pip install pyinstaller -q

echo.
echo 아이콘 생성 중...
python make_icon.py

echo.
echo 빌드 시작...
python -m PyInstaller ^
  --noconfirm ^
  --onedir ^
  --windowed ^
  --icon "icon.ico" ^
  --name "LegalDocAI" ^
  --contents-directory "." ^
  --add-data "templates;templates" ^
  --add-data "static;static" ^
  --add-data "document_templates.py;." ^
  --add-data "law_api.py;." ^
  --add-data "license_db.py;." ^
  --hidden-import "uvicorn.logging" ^
  --hidden-import "uvicorn.loops" ^
  --hidden-import "uvicorn.loops.auto" ^
  --hidden-import "uvicorn.protocols" ^
  --hidden-import "uvicorn.protocols.http" ^
  --hidden-import "uvicorn.protocols.http.auto" ^
  --hidden-import "uvicorn.lifespan" ^
  --hidden-import "uvicorn.lifespan.on" ^
  --hidden-import "anthropic" ^
  --hidden-import "reportlab" ^
  --hidden-import "pypdf" ^
  --hidden-import "docx" ^
  --hidden-import "httpx" ^
  main.py

echo.
echo 빌드 완료 — dist\LegalDocAI\ 폴더 확인
echo config.json, licenses.db 를 dist\LegalDocAI\ 폴더에 복사하세요
pause
