"""샘플 문서 8종 생성 — 채정석 / 안상찬"""
import json, sys
from pathlib import Path
import anthropic
import docx as _docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = Path(__file__).parent
CONFIG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
client = anthropic.Anthropic(api_key=CONFIG["claude_api_key"])
OUT = BASE / "샘플문서"
OUT.mkdir(exist_ok=True)

SYSTEM = ("당신은 법령 문서 작성 도우미입니다. 법령에 근거한 완성된 문서를 작성하세요. "
          "마크다운 기호(#, ##, **, *, ---, |표| 등)를 절대 사용하지 않습니다. "
          "순수 텍스트와 줄바꿈만 사용하며, 제목은 [제목] 형태로, 조항은 1. 2. 3. 번호로 작성합니다. "
          "사용자에게 불리한 사실도 정확히 반영합니다.")

SAMPLES = [
    ("소장", "lawsuit", {
        "plaintiff_name": "채정석",
        "plaintiff_addr": "서울시 강남구 테헤란로 123, 101호",
        "plaintiff_phone": "010-1234-5678",
        "defendant_name": "안상찬",
        "defendant_addr": "서울시 서초구 반포대로 45, 202호",
        "claim_amount": "5000000",
        "incident": "2026년 1월 15일, 피고 안상찬은 원고 채정석에게 인테리어 공사를 의뢰하면서 계약금 500만 원을 지급받았습니다. 그러나 피고는 공사를 전혀 착수하지 않고 연락을 끊었으며, 계약 해지 후에도 계약금을 반환하지 않고 있습니다.",
        "evidence": "갑 제1호증: 공사도급계약서, 갑 제2호증: 계좌이체 내역",
    }),
    ("내용증명", "content_cert", {
        "sender_name": "채정석",
        "sender_addr": "서울시 강남구 테헤란로 123, 101호",
        "receiver_name": "안상찬",
        "receiver_addr": "서울시 서초구 반포대로 45, 202호",
        "purpose": "대여금 반환 독촉",
        "content": "2025년 11월 1일, 발신인은 수신인에게 급전이 필요하다는 요청을 받아 300만 원을 계좌로 이체하였습니다. 당시 2026년 2월 28일까지 반환하기로 구두 약정하였으나, 현재까지 반환되지 않고 있습니다.",
        "deadline": "2026년 6월 15일",
    }),
    ("임대차계약서", "contract_lease", {
        "lessor_name": "채정석",
        "lessor_id": "800501-1******",
        "lessee_name": "안상찬",
        "lessee_id": "850312-1******",
        "property_addr": "서울시 마포구 서교동 395-1",
        "property_type": "다세대주택 3층 301호 (전용면적 49.5㎡)",
        "deposit": "50000000",
        "monthly_rent": "0",
        "start_date": "2026-07-01",
        "end_date": "2028-06-30",
        "special_terms": "반려동물 불가. 임대인 동의 없이 전대 금지. 계약 만료 2개월 전 갱신 여부 통보.",
    }),
    ("용역(프리랜서)계약서", "contract_service", {
        "client_name": "채정석 (개인사업자)",
        "provider_name": "안상찬",
        "service_desc": "온라인 쇼핑몰 웹사이트 UI 디자인 및 퍼블리싱 (메인·상품·결제·마이페이지 4종)",
        "fee": "3500000",
        "payment_terms": "계약 시 50% 선급, 납품 완료 후 7일 이내 잔금 50% 지급",
        "start_date": "2026-06-01",
        "end_date": "2026-07-31",
        "special_terms": "저작권 납품 완료 후 갑에게 귀속. 1회 수정 무상, 추가 수정 시 협의. 비밀유지 2년.",
    }),
    ("근로계약서", "contract_employment", {
        "company_name": "채정석컨설팅(주)",
        "employee_name": "안상찬",
        "position": "과장 / 경영기획",
        "start_date": "2026-06-02",
        "work_hours": "09:00~18:00 (점심 1시간 포함, 소정근로 8시간)",
        "work_days": "월요일~금요일 (주 5일)",
        "salary": "3800000",
        "work_location": "서울시 강남구 테헤란로 123 채정석컨설팅 본사",
    }),
    ("합의서", "agreement", {
        "party_a": "안상찬",
        "party_b": "채정석",
        "incident": "2026년 3월 20일 오후 2시경, 서울시 강남구 역삼동 교차로에서 안상찬 운전 차량이 신호 위반으로 채정석 차량을 추돌하여 채정석에게 경추부 염좌 2주 진단의 상해를 입히고 차량 수리비 120만 원의 손해를 발생시킴.",
        "agreement_content": "갑(안상찬)은 을(채정석)에게 합의금 500만 원을 2026년 5월 31일까지 일시 지급한다. 차량 수리비 120만 원은 갑의 보험사에서 별도 처리한다.",
        "conditions": "합의금 수령 후 을은 본 사고와 관련하여 민사상·형사상 일체의 이의를 제기하지 않는다. 합의 내용 외부 공개 금지.",
    }),
    ("고소장", "complaint", {
        "complainant_name": "채정석",
        "complainant_addr": "서울시 강남구 테헤란로 123, 101호",
        "complainant_phone": "010-1234-5678",
        "accused_name": "안상찬",
        "accused_addr": "서울시 서초구 반포대로 45, 202호 (010-9876-5432)",
        "crime_type": "사기",
        "incident": "피고소인 안상찬은 2025년 10월경 고소인에게 '강남 오피스텔 분양권을 1억 원에 매입하면 3개월 내 30% 수익을 보장한다'고 거짓말하여 1억 원을 편취하였습니다. 수익금 지급 기한이 지난 후 연락을 끊었으며, 확인 결과 해당 분양권은 존재하지 않는 허위 물건임이 밝혀졌습니다.",
        "damage": "금전적 피해: 1억 원 / 정신적 피해: 극심한 스트레스로 인한 치료 중",
        "evidence": "갑 제1호증: 카카오톡 대화 캡처(투자 권유 내용), 갑 제2호증: 계좌이체 내역, 갑 제3호증: 분양권 미존재 확인서",
    }),
    ("차용증", "iou", {
        "lender_name": "채정석",
        "borrower_name": "안상찬",
        "borrower_id": "850312-1******",
        "amount": "10000000",
        "interest_rate": "5",
        "repay_date": "2026-12-31",
        "repay_method": "일시상환 (2026년 12월 31일까지 원금 및 이자 전액 반환)",
    }),
]


def generate_doc(name: str, doc_type: str, fields: dict) -> str:
    from document_templates import DOC_PROMPTS
    tpl = DOC_PROMPTS[doc_type]
    safe = {k: v.replace("{","{{").replace("}","}}") for k, v in fields.items()}
    prompt = tpl["prompt"].format(**safe)
    msg = client.messages.create(
        model=CONFIG["model"],
        max_tokens=2048,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    return msg.content[0].text


def _set_run_font(run, font_name: str, size_pt: float = None, bold: bool = False):
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rFonts.set(qn(attr), font_name)
    if size_pt:
        run.font.size = Pt(size_pt)
    if bold:
        run.font.bold = True


def save_docx(title: str, content: str, path: Path):
    doc = _docx.Document()
    doc.core_properties.author = "법령검색도구"

    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(12)
    tr = title_p.add_run(title)
    _set_run_font(tr, '맑은 고딕', 16, bold=True)

    for line in content.split("\n"):
        line = line.strip()
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        if line:
            r = p.add_run(line)
            _set_run_font(r, '맑은 고딕', 11)
    doc.save(str(path))


if __name__ == "__main__":
    total = len(SAMPLES)
    for i, (name, doc_type, fields) in enumerate(SAMPLES, 1):
        print(f"[{i}/{total}] {name} 생성 중...", flush=True)
        content = generate_doc(name, doc_type, fields)
        out_path = OUT / f"{i:02d}_{name}_샘플.docx"
        save_docx(f"[샘플] {name}", content, out_path)
        print(f"  저장: {out_path}", flush=True)
    print(f"\n완료. 저장 위치: {OUT}")
