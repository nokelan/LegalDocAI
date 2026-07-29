"""LegalDocAI 사용설명서 PDF 생성"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, PageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path

font_name = "Helvetica"
font_bold = "Helvetica-Bold"
for path, name, bold in [
    ("C:/Windows/Fonts/malgun.ttf", "Malgun", False),
    ("C:/Windows/Fonts/malgunbd.ttf", "MalgunBold", True),
]:
    if Path(path).exists():
        try:
            pdfmetrics.registerFont(TTFont(name, path))
            if not bold: font_name = name
            else: font_bold = name
        except Exception: pass

def sty(name, **kw):
    return ParagraphStyle(name, fontName=kw.pop("font", font_name), **kw)

H1 = sty("H1", font=font_bold, fontSize=20, textColor=colors.HexColor("#1a1a1a"),
          spaceAfter=6*mm, spaceBefore=4*mm)
H2 = sty("H2", font=font_bold, fontSize=14, textColor=colors.HexColor("#333333"),
          spaceAfter=4*mm, spaceBefore=6*mm)
H3 = sty("H3", font=font_bold, fontSize=11, textColor=colors.HexColor("#333333"),
          spaceAfter=3*mm, spaceBefore=4*mm)
BODY = sty("BODY", fontSize=10, leading=16, spaceAfter=2*mm,
           textColor=colors.HexColor("#1a1a1a"))
TIP = sty("TIP", font=font_bold, fontSize=9, leading=14,
          textColor=colors.HexColor("#333333"),
          backColor=colors.HexColor("#f5f5f5"),
          borderPad=4, spaceAfter=3*mm, leftIndent=6, rightIndent=6)

def hr():
    return HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e0e0e0"),
                      spaceAfter=4*mm, spaceBefore=2*mm)

def tbl(data, col_widths):
    t = Table(data, colWidths=col_widths)
    style = [
        ("FONTNAME", (0,0), (-1,-1), font_name),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#e0e0e0")),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#333333")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), font_bold),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f8f8f8")]),
    ]
    t.setStyle(TableStyle(style))
    return t

story = []

# 표지
story.append(Spacer(1, 30*mm))
story.append(Paragraph("법령 검색 도구", sty("ct", font=font_bold, fontSize=28,
                                              textColor=colors.HexColor("#1a1a1a"), alignment=1)))
story.append(Paragraph("LegalDocAI", sty("cs", fontSize=16,
                                          textColor=colors.HexColor("#666666"), alignment=1, spaceAfter=4*mm)))
story.append(Spacer(1, 8*mm))
story.append(HRFlowable(width="60%", thickness=2, color=colors.HexColor("#333333"),
                         hAlign="CENTER", spaceAfter=8*mm))
story.append(Paragraph("사용설명서 v1.0", sty("ver", fontSize=12,
                                           textColor=colors.HexColor("#888888"), alignment=1)))
story.append(Spacer(1, 40*mm))
story.append(Paragraph("2024 © LegalDocAI", sty("foot", fontSize=9,
                                                 textColor=colors.HexColor("#aaaaaa"), alignment=1)))
story.append(PageBreak())

# 목차
story.append(Paragraph("목차", H1))
story.append(tbl([["장", "내용"],
                   ["1장", "프로그램 소개 및 실행"],
                   ["2장", "라이선스 키 입력"],
                   ["3장", "법령 검색"],
                   ["4장", "판례 검색"],
                   ["5장", "법령 질의 응답"],
                   ["6장", "계약서/문서 분석"],
                   ["7장", "법률 문서 작성"],
                   ["8장", "자주 묻는 질문"]],
                  [25*mm, 130*mm]))
story.append(PageBreak())

# 1장
story.append(Paragraph("1장. 프로그램 소개 및 실행", H1))
story.append(hr())
story.append(Paragraph(
    "법령 검색 도구(LegalDocAI)는 법제처 법령정보와 AI를 결합하여 법령 검색, "
    "판례 검색, 계약서 분석, 법률 문서 초안 생성을 지원하는 솔루션입니다.", BODY))
story.append(Paragraph("주요 기능", H3))
story.append(tbl([["기능", "설명"],
                   ["법령 검색", "법제처 DB에서 법령명 또는 키워드로 조문 검색"],
                   ["판례 검색", "키워드로 대법원 판례 검색 및 요약"],
                   ["법령 질의 응답", "AI와 법령·판례·절차 관련 채팅형 검색"],
                   ["계약서 분석", "PDF/DOCX 파일 업로드 → 위험 조항 자동 분석"],
                   ["문서 작성", "근로계약서, 임대차계약서, 내용증명 등 초안 자동 생성"]],
                  [40*mm, 115*mm]))
story.append(Paragraph("실행 방법", H3))
story.append(Paragraph("1. LegalDocAI.exe를 더블클릭합니다.", BODY))
story.append(Paragraph("2. 브라우저가 자동으로 열리고 라이선스 키 입력 화면이 표시됩니다.", BODY))
story.append(Paragraph("3. 브라우저가 자동으로 열리지 않으면 주소창에 http://127.0.0.1:8500 을 입력하세요.", TIP))
story.append(PageBreak())

# 2장
story.append(Paragraph("2장. 라이선스 키 입력", H1))
story.append(hr())
story.append(Paragraph("첫 실행 시 라이선스 키 입력 모달이 표시됩니다. 발급받은 키를 입력하고 [인증] 버튼을 클릭합니다.", BODY))
story.append(Paragraph("인증 완료 후 메인 화면으로 이동합니다. 키는 자동 저장됩니다.", BODY))
story.append(PageBreak())

# 3장
story.append(Paragraph("3장. 법령 검색", H1))
story.append(hr())
story.append(Paragraph("좌측 메뉴에서 [법령 검색]을 선택합니다.", BODY))
story.append(Paragraph("사용 방법", H3))
story.append(Paragraph("1. 검색창에 법령명 또는 키워드를 입력합니다. (예: 근로기준법, 임대차, 상속)", BODY))
story.append(Paragraph("2. 검색 결과에서 법령을 클릭하면 법제처 원문 페이지로 이동합니다.", BODY))
story.append(Paragraph("3. 조문 클릭 시 해당 조문의 상세 내용을 확인할 수 있습니다.", BODY))
story.append(Paragraph("※ 검색 결과는 법제처 실시간 데이터를 기반으로 합니다.", TIP))
story.append(PageBreak())

# 4장
story.append(Paragraph("4장. 판례 검색", H1))
story.append(hr())
story.append(Paragraph("좌측 메뉴에서 [판례 검색]을 선택합니다.", BODY))
story.append(Paragraph("사용 방법", H3))
story.append(Paragraph("1. 사건 유형(민사/형사/행정 등)을 선택합니다.", BODY))
story.append(Paragraph("2. 키워드를 입력합니다. (예: 해고, 손해배상, 임금체불)", BODY))
story.append(Paragraph("3. 검색된 판례 목록에서 선택하면 요약 및 원문 링크를 확인합니다.", BODY))
story.append(PageBreak())

# 5장
story.append(Paragraph("5장. 법령 질의 응답", H1))
story.append(hr())
story.append(Paragraph("좌측 메뉴에서 [법령 질의 응답]을 선택합니다.", BODY))
story.append(Paragraph("법령, 판례, 법적 절차에 관한 질문을 자유롭게 할 수 있습니다. 법률 상담이 아닌 법령 정보 검색 기능입니다.", BODY))
story.append(Paragraph("사용 예시", H3))
story.append(tbl([["질문 유형", "예시"],
                   ["법령 해석", "근로기준법에서 연장근로 한도는?"],
                   ["권리 확인", "집주인이 월세를 올려달라는데 거부할 수 있나요?"],
                   ["절차 문의", "내용증명을 보내는 방법을 알려주세요."],
                   ["서류 검토", "이 계약서에 불리한 조항이 있나요?"]],
                  [40*mm, 115*mm]))
story.append(Paragraph("※ AI 답변은 참고용이며 실제 법적 판단은 전문 법률가에게 문의하세요.", TIP))
story.append(PageBreak())

# 6장
story.append(Paragraph("6장. 계약서/문서 분석", H1))
story.append(hr())
story.append(Paragraph("좌측 메뉴에서 [문서 분석]을 선택합니다.", BODY))
story.append(Paragraph("사용 방법", H3))
story.append(Paragraph("1. PDF 또는 DOCX 형식의 계약서 파일을 업로드합니다.", BODY))
story.append(Paragraph("2. AI가 자동으로 문서를 분석하여 주요 조항과 위험 요소를 정리합니다.", BODY))
story.append(Paragraph("3. 분석 결과를 PDF로 저장할 수 있습니다.", BODY))
story.append(tbl([["지원 형식", "비고"],
                   ["PDF (.pdf)", "스캔 문서도 텍스트 추출 가능"],
                   ["DOCX (.docx)", "Word 문서"]],
                  [40*mm, 115*mm]))
story.append(PageBreak())

# 7장
story.append(Paragraph("7장. 법률 문서 작성", H1))
story.append(hr())
story.append(Paragraph("좌측 메뉴에서 [문서 작성]을 선택합니다.", BODY))
story.append(Paragraph("지원 문서 유형", H3))
story.append(tbl([["문서 유형", "주요 포함 항목"],
                   ["근로계약서", "근로시간, 임금, 휴가, 퇴직금 조항"],
                   ["임대차계약서", "보증금, 월세, 계약기간, 원상복구 조항"],
                   ["내용증명", "발신인/수신인 정보, 요구사항, 기한"],
                   ["합의서", "당사자, 합의 내용, 이행 조건"]],
                  [40*mm, 115*mm]))
story.append(Paragraph("사용 방법", H3))
story.append(Paragraph("1. 문서 유형을 선택합니다.", BODY))
story.append(Paragraph("2. 안내에 따라 당사자 정보와 주요 조건을 입력합니다.", BODY))
story.append(Paragraph("3. AI가 초안을 생성하면 내용을 확인하고 DOCX로 저장합니다.", BODY))
story.append(PageBreak())

# 8장
story.append(Paragraph("8장. 자주 묻는 질문", H1))
story.append(hr())
faq = [
    ("Q. 프로그램이 실행되지 않습니다.",
     "LegalDocAI.exe, config.json, licenses.db 세 파일이 같은 폴더에 있는지 확인하세요."),
    ("Q. 브라우저가 자동으로 열리지 않습니다.",
     "http://127.0.0.1:8500 을 브라우저 주소창에 직접 입력하세요."),
    ("Q. AI 상담 답변이 느립니다.",
     "Claude AI API를 사용하므로 인터넷 연결 상태에 따라 속도가 달라집니다."),
    ("Q. 검색 결과가 없습니다.",
     "법령명을 정확히 입력하거나 핵심 키워드만 입력해보세요."),
    ("Q. 생성된 문서를 수정할 수 있나요?",
     "DOCX 형식으로 저장 후 Word에서 자유롭게 수정 가능합니다."),
]
for q, a in faq:
    story.append(Paragraph(q, H3))
    story.append(Paragraph(a, BODY))
    story.append(Spacer(1, 2*mm))

out = Path("D:/D_Project/LegalDocAI/매뉴얼_LegalDocAI.pdf")
doc = SimpleDocTemplate(str(out), pagesize=A4,
                         leftMargin=20*mm, rightMargin=20*mm,
                         topMargin=20*mm, bottomMargin=20*mm)
doc.build(story)
print(f"생성 완료: {out}")
