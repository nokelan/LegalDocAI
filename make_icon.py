"""
저울 아이콘 생성 — icon.ico 출력
실행: python make_icon.py
필요: pip install pillow
"""
from PIL import Image, ImageDraw
import math


def draw_scale(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    cx = s // 2
    navy = (26, 54, 93, 255)
    white = (255, 255, 255, 255)

    # 배경 원
    margin = s * 0.04
    d.ellipse([margin, margin, s - margin, s - margin], fill=navy)

    lw = max(2, s // 32)

    # 중앙 기둥
    post_w = max(2, s // 28)
    d.rectangle([cx - post_w, int(s * 0.22), cx + post_w, int(s * 0.78)], fill=white)

    # 가로 빔
    bw = int(s * 0.36)
    bh = max(2, s // 28)
    d.rectangle([cx - bw, int(s * 0.28) - bh, cx + bw, int(s * 0.28) + bh], fill=white)

    # 왼쪽 접시
    lx = cx - bw
    # 줄
    plate_y = int(s * 0.52)
    d.line([lx, int(s * 0.28), lx, plate_y], fill=white, width=lw)
    # 접시 호
    pr = int(s * 0.14)
    d.arc([lx - pr, plate_y - pr // 3, lx + pr, plate_y + pr // 3 * 2],
          start=0, end=180, fill=white, width=lw)
    d.line([lx - pr, plate_y - pr // 3, lx + pr, plate_y - pr // 3], fill=white, width=lw)

    # 오른쪽 접시
    rx = cx + bw
    d.line([rx, int(s * 0.28), rx, plate_y], fill=white, width=lw)
    pr2 = int(s * 0.14)
    d.arc([rx - pr2, plate_y - pr2 // 3, rx + pr2, plate_y + pr2 // 3 * 2],
          start=0, end=180, fill=white, width=lw)
    d.line([rx - pr2, plate_y - pr2 // 3, rx + pr2, plate_y - pr2 // 3], fill=white, width=lw)

    # 받침대 삼각형
    bx1, bx2 = cx - int(s * 0.14), cx + int(s * 0.14)
    by1 = int(s * 0.78)
    by2 = int(s * 0.86)
    d.polygon([cx, by1, bx1, by2, bx2, by2], fill=white)

    return img


def main():
    sizes = [256, 128, 64, 48, 32, 16]
    images = [draw_scale(sz) for sz in sizes]
    images[0].save(
        "icon.ico",
        format="ICO",
        sizes=[(sz, sz) for sz in sizes],
        append_images=images[1:],
    )
    print("icon.ico 생성 완료")


if __name__ == "__main__":
    main()
