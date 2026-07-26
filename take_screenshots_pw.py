"""Playwright로 포트폴리오 스크린샷 자동 캡처"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import time

SAVE_DIR = Path("D:/D_Project/LegalDocAI/포트폴리오스크린샷")
SAVE_DIR.mkdir(exist_ok=True)
LICENSE_KEY = "91BEACE12AEA46629135"
BASE = "http://127.0.0.1:8500"

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()

        # 라이선스 키 localStorage에 미리 설정
        page.goto(BASE)
        page.evaluate(f"localStorage.setItem('legal_license_key', '{LICENSE_KEY}')")
        page.reload()
        page.wait_for_load_state("networkidle")
        time.sleep(2)

        # 1. 메인 화면 (1:1 메인 이미지용)
        page.screenshot(path=str(SAVE_DIR / "01_메인화면.png"), full_page=False)
        # 1:1 크롭 (800x800)
        from PIL import Image
        img = Image.open(SAVE_DIR / "01_메인화면.png")
        w, h = img.size
        side = min(w, h)
        img_sq = img.crop(((w-side)//2, 0, (w-side)//2+side, side)).resize((800, 800))
        img_sq.save(SAVE_DIR / "00_메인_1x1.png")
        print("저장: 00_메인_1x1.png (메인 이미지용)")

        # 2. 내용증명 폼
        page.click("text=내용증명")
        page.wait_for_load_state("networkidle")
        time.sleep(1)
        page.screenshot(path=str(SAVE_DIR / "02_내용증명_폼.png"), full_page=True)
        print("저장: 02_내용증명_폼.png")

        # 3. 문서 생성 결과 (임대차계약서)
        page.goto(BASE)
        page.evaluate(f"localStorage.setItem('legal_license_key', '{LICENSE_KEY}')")
        page.reload()
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        page.click("text=임대차계약서")
        page.wait_for_load_state("networkidle")
        time.sleep(1)
        # 기본값으로 생성 시도
        gen_btn = page.query_selector("#btnGenerate")
        if gen_btn:
            gen_btn.click()
            page.wait_for_load_state("networkidle")
            time.sleep(8)
            page.screenshot(path=str(SAVE_DIR / "03_문서생성결과.png"), full_page=True)
            print("저장: 03_문서생성결과.png")

        # 4. 채팅 탭
        page.goto(BASE)
        page.evaluate(f"localStorage.setItem('legal_license_key', '{LICENSE_KEY}')")
        page.reload()
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        chat_tab = page.query_selector("[onclick*='chat']") or page.query_selector("text=법률 상담")
        if chat_tab:
            chat_tab.click()
            time.sleep(1)
        page.screenshot(path=str(SAVE_DIR / "04_법률채팅.png"), full_page=False)
        print("저장: 04_법률채팅.png")

        # 5. 문서 분석 탭
        qa_tab = page.query_selector("[onclick*='qa']") or page.query_selector("text=문서 분석")
        if qa_tab:
            qa_tab.click()
            time.sleep(1)
        page.screenshot(path=str(SAVE_DIR / "05_문서분석.png"), full_page=False)
        print("저장: 05_문서분석.png")

        # 6. 법령 검색 탭
        search_tab = page.query_selector("[onclick*='search']") or page.query_selector("text=법령 검색")
        if search_tab:
            search_tab.click()
            time.sleep(1)
        page.screenshot(path=str(SAVE_DIR / "06_법령검색.png"), full_page=False)
        print("저장: 06_법령검색.png")

        browser.close()

    print(f"\n완료. 저장 위치: {SAVE_DIR}")

if __name__ == "__main__":
    run()
