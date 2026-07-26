"""포트폴리오용 스크린샷 자동 캡처"""
import subprocess, time, sys
from pathlib import Path
from PIL import ImageGrab, Image

SAVE_DIR = Path("D:/D_Project/LegalDocAI/포트폴리오스크린샷")
SAVE_DIR.mkdir(exist_ok=True)
BASE_URL = "http://127.0.0.1:8500"

def open_browser(url):
    subprocess.Popen(f'start "" "{url}"', shell=True)
    time.sleep(3)

def capture(name, crop_1x1=False):
    time.sleep(1)
    img = ImageGrab.grab()
    if crop_1x1:
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side))
        img = img.resize((800, 800), Image.LANCZOS)
    path = SAVE_DIR / f"{name}.png"
    img.save(path)
    print(f"저장: {path}")
    return path

pages = [
    ("01_메인화면", BASE_URL, True),
    ("02_문서생성_내용증명", BASE_URL + "/#", False),
    ("03_법률채팅", BASE_URL + "/#chat", False),
    ("04_문서분석", BASE_URL + "/#qa", False),
]

print("브라우저를 열고 캡처를 시작합니다. 마우스를 움직이지 마세요.")
print("각 화면마다 5초 대기합니다.\n")

for name, url, is_main in pages:
    print(f"캡처 중: {name}")
    open_browser(url)
    time.sleep(5)
    capture(name, crop_1x1=is_main)
    print(f"완료: {name}\n")

print(f"\n모든 캡처 완료. 저장 위치: {SAVE_DIR}")
