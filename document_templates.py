DOC_PROMPTS = {
    "lawsuit": {
        "name": "소장",
        "fields": [
            {"id": "plaintiff_name", "label": "원고 이름", "hint": "소송을 제기하는 사람 (피해를 입어 배상을 요구하는 쪽)"},
            {"id": "plaintiff_addr", "label": "원고 주소", "hint": "주민등록상 주소 또는 실거주지"},
            {"id": "plaintiff_phone", "label": "원고 연락처", "hint": "법원에서 연락할 수 있는 전화번호"},
            {"id": "defendant_name", "label": "피고 이름", "hint": "소송 상대방 (피해를 준 사람, 배상 의무가 있는 쪽)"},
            {"id": "defendant_addr", "label": "피고 주소", "hint": "피고의 주소 (불명확하면 마지막으로 아는 주소)"},
            {"id": "claim_amount", "label": "청구금액 (원)", "hint": "상대방에게 요구하는 금액 (숫자만, 예: 5000000)"},
            {"id": "incident", "label": "사건 경위 (자유롭게 입력)", "hint": "언제, 어디서, 무슨 일이 있었는지 시간순으로 구체적으로 작성"},
            {"id": "evidence", "label": "증거 (갑 제1호증 등, 없으면 생략)", "hint": "계약서, 카카오톡 대화, 영수증 등. 없으면 비워두세요"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보를 바탕으로 민사 소장을 작성하세요.

원고: {plaintiff_name} ({plaintiff_addr}, {plaintiff_phone})
피고: {defendant_name} ({defendant_addr})
청구금액: {claim_amount}원
사건 경위: {incident}
증거: {evidence}

작성 형식:
1. 소 장 (제목)
2. 원고/피고 정보
3. 청구 취지 (구체적 금액 포함)
4. 청구 원인 (시간순 사실관계)
5. 입증방법
6. 첨부서류
7. 작성일 / 원고 서명란

법원에 실제 제출 가능한 수준의 완성된 소장을 작성하세요. 한국 민사소송법 기준.""",
    },

    "content_cert": {
        "name": "내용증명",
        "fields": [
            {"id": "sender_name", "label": "발신인 이름", "hint": "편지를 보내는 사람 (요구하는 쪽)"},
            {"id": "sender_addr", "label": "발신인 주소", "hint": "발신인의 주소 (우체국 발송 시 필요)"},
            {"id": "receiver_name", "label": "수신인 이름", "hint": "편지를 받는 상대방"},
            {"id": "receiver_addr", "label": "수신인 주소", "hint": "상대방의 주소 (등기 발송 필요)"},
            {"id": "purpose", "label": "목적", "hint": "무엇을 요구하는 편지인지 선택하거나 직접 입력하세요", "type": "select", "options": [
                "임대차 보증금 반환 요청",
                "대여금(빌려준 돈) 상환 독촉",
                "물품대금 및 공사대금 청구",
                "계약 해지 및 해제 통보",
                "지식재산권 침해 중지 요청",
                "명예훼손 및 모욕 게시물 삭제 요청",
                "소멸시효 완성을 방지하기 위한 최고",
                "부동산 계약 갱신 거절",
                "하자보수 및 손해배상 청구",
                "폭행 또는 불법행위에 대한 사과 및 합의 요청",
            ]},
            {"id": "content", "label": "내용 (사실관계 및 요구사항)", "hint": "어떤 일이 있었고, 무엇을 요구하는지 구체적으로"},
            {"id": "deadline", "label": "이행 기한", "hint": "상대방이 이행해야 할 날짜 (예: 2025년 1월 31일까지)"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보를 바탕으로 내용증명 우편을 작성하세요.

발신인: {sender_name} ({sender_addr})
수신인: {receiver_name} ({receiver_addr})
목적: {purpose}
내용: {content}
이행 기한: {deadline}

형식:
1. 내용증명 (제목)
2. 발신인/수신인 정보
3. 본문 (사실관계 명시 → 법적 근거 → 요구사항 → 미이행 시 법적 조치 예고)
4. 작성일 / 발신인 서명란

법적 효력이 있는 공식적 어투로 작성하세요.""",
    },

    "contract_lease": {
        "name": "임대차계약서",
        "fields": [
            {"id": "lessor_name", "label": "임대인 이름", "hint": "집/건물을 빌려주는 사람 (집주인)"},
            {"id": "lessor_id", "label": "임대인 주민번호 (뒷자리 생략 가능)", "hint": "뒷자리는 * 처리 가능 (예: 800101-1******)"},
            {"id": "lessee_name", "label": "임차인 이름", "hint": "집/건물을 빌리는 사람 (세입자)"},
            {"id": "lessee_id", "label": "임차인 주민번호", "hint": "뒷자리는 * 처리 가능"},
            {"id": "property_addr", "label": "임대 목적물 주소", "hint": "계약 대상 부동산의 전체 주소"},
            {"id": "property_type", "label": "목적물 종류 (예: 아파트 101동 101호)", "hint": "아파트/빌라/상가 등 종류와 호수"},
            {"id": "deposit", "label": "보증금 (원)", "hint": "전세금 또는 월세 보증금 (숫자만, 예: 50000000)"},
            {"id": "monthly_rent", "label": "월세 (원, 없으면 0)", "hint": "매달 내는 금액. 전세이면 0 입력"},
            {"id": "start_date", "label": "임대 시작일", "hint": "입주일 (예: 2025-03-01)"},
            {"id": "end_date", "label": "임대 종료일", "hint": "계약 만료일 (예: 2027-02-28)"},
            {"id": "special_terms", "label": "특약사항 (없으면 생략)", "hint": "반려동물 허용, 시설 수리 조건 등 별도 합의사항"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 임대차계약서를 작성하세요.

임대인: {lessor_name} ({lessor_id})
임차인: {lessee_name} ({lessee_id})
목적물: {property_addr} {property_type}
보증금: {deposit}원
월세: {monthly_rent}원
기간: {start_date} ~ {end_date}
특약: {special_terms}

표준 주택임대차계약서 형식으로 작성하세요.
주택임대차보호법 기준 필수 조항 모두 포함.""",
    },

    "contract_service": {
        "name": "용역계약서",
        "fields": [
            {"id": "client_name", "label": "발주자(갑) 이름/회사명", "hint": "일을 맡기는 사람 또는 회사 (갑 = 돈 주는 쪽)"},
            {"id": "provider_name", "label": "수주자(을) 이름", "hint": "일을 받아서 수행하는 사람 (을 = 프리랜서)"},
            {"id": "service_desc", "label": "용역 내용", "hint": "어떤 업무를 수행하는지 구체적으로 (예: 웹사이트 디자인 및 개발)"},
            {"id": "fee", "label": "계약금액 (원)", "hint": "총 용역 대금 (숫자만)"},
            {"id": "payment_terms", "label": "지급 조건 (예: 완료 후 7일 이내)", "hint": "언제, 어떻게 대금을 지급하는지"},
            {"id": "start_date", "label": "시작일", "hint": "용역 시작 날짜"},
            {"id": "end_date", "label": "납품/완료일", "hint": "결과물 제출 또는 업무 완료 날짜"},
            {"id": "special_terms", "label": "특약 (없으면 생략)", "hint": "저작권 귀속, 비밀유지, 수정 횟수 등 추가 합의사항"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 용역계약서를 작성하세요.

갑(발주자): {client_name}
을(수주자): {provider_name}
용역내용: {service_desc}
계약금액: {fee}원
지급조건: {payment_terms}
기간: {start_date} ~ {end_date}
특약: {special_terms}

민법 및 상관습에 따른 용역계약서 형식으로 작성하세요.
저작권, 비밀유지, 계약해지, 손해배상 조항 포함.""",
    },

    "contract_freelance": {
        "name": "프리랜서계약서",
        "fields": [
            {"id": "client_name", "label": "발주자(갑) 이름/회사명", "hint": "일을 맡기는 사람 또는 회사 (갑 = 돈 주는 쪽)"},
            {"id": "provider_name", "label": "수주자(을) 이름", "hint": "일을 받아서 수행하는 사람 (을 = 프리랜서)"},
            {"id": "service_desc", "label": "용역 내용", "hint": "어떤 업무를 수행하는지 구체적으로 (예: 웹사이트 디자인 및 개발)"},
            {"id": "fee", "label": "계약금액 (원)", "hint": "총 용역 대금 (숫자만)"},
            {"id": "payment_terms", "label": "지급 조건 (예: 완료 후 7일 이내)", "hint": "언제, 어떻게 대금을 지급하는지"},
            {"id": "start_date", "label": "시작일", "hint": "용역 시작 날짜"},
            {"id": "end_date", "label": "납품/완료일", "hint": "결과물 제출 또는 업무 완료 날짜"},
            {"id": "special_terms", "label": "특약 (없으면 생략)", "hint": "저작권 귀속, 비밀유지, 수정 횟수 등 추가 합의사항"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 용역계약서를 작성하세요.

갑(발주자): {client_name}
을(수주자): {provider_name}
용역내용: {service_desc}
계약금액: {fee}원
지급조건: {payment_terms}
기간: {start_date} ~ {end_date}
특약: {special_terms}

민법 및 상관습에 따른 용역계약서 형식으로 작성하세요.
저작권, 비밀유지, 계약해지, 손해배상 조항 포함.""",
    },

    "contract_employment": {
        "name": "근로계약서",
        "fields": [
            {"id": "company_name", "label": "회사명", "hint": "사업주/고용주의 상호 (개인사업자이면 성명)"},
            {"id": "employee_name", "label": "근로자 이름", "hint": "고용되는 직원 이름"},
            {"id": "position", "label": "직위/직무", "hint": "예: 사원, 팀장 / 영업, 개발, 디자인 등"},
            {"id": "start_date", "label": "입사일", "hint": "근로 시작일 (예: 2025-03-01)"},
            {"id": "work_hours", "label": "근무시간 (예: 09:00~18:00)", "hint": "1일 소정근로시간 (점심 포함 8시간 기준)"},
            {"id": "work_days", "label": "근무일 (예: 월~금)", "hint": "주 몇 일 근무하는지"},
            {"id": "salary", "label": "월급여 (원)", "hint": "세전 월 급여액 (숫자만, 최저임금 이상이어야 함)"},
            {"id": "work_location", "label": "근무장소", "hint": "주 근무지 주소 또는 장소명"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 근로계약서를 작성하세요.

사용자: {company_name}
근로자: {employee_name}
직위: {position}
입사일: {start_date}
근무시간: {work_hours}, {work_days}
월급여: {salary}원
근무장소: {work_location}

근로기준법 기준 필수 조항(임금, 근로시간, 휴일, 연차유급휴가 등) 모두 포함.""",
    },

    "agreement": {
        "name": "합의서",
        "fields": [
            {"id": "party_a", "label": "갑 (이름)", "hint": "합의 당사자 중 한 명 (보통 배상하는 쪽, 가해자)"},
            {"id": "party_b", "label": "을 (이름)", "hint": "합의 당사자 중 한 명 (보통 배상받는 쪽, 피해자)"},
            {"id": "incident", "label": "합의 배경 (사건 개요)", "hint": "어떤 사건으로 인해 합의를 하게 됐는지"},
            {"id": "agreement_content", "label": "합의 내용 (금액, 조건 등)", "hint": "합의금, 지급 방법, 민형사상 처벌 불원 등 구체적 조건"},
            {"id": "conditions", "label": "추가 조건 (없으면 생략)", "hint": "비밀유지, 공개 금지, 향후 이의 제기 금지 등"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 합의서를 작성하세요.

갑: {party_a}
을: {party_b}
배경: {incident}
합의 내용: {agreement_content}
조건: {conditions}

법적 효력이 있는 합의서 형식으로 작성하세요.
향후 이의 제기 불가 조항 포함.""",
    },

    "complaint": {
        "name": "고소장",
        "fields": [
            {"id": "complainant_name", "label": "고소인 이름", "hint": "피해를 입어 신고하는 사람 (피해자 본인)"},
            {"id": "complainant_addr", "label": "고소인 주소", "hint": "수사기관에서 연락 가능한 주소"},
            {"id": "complainant_phone", "label": "고소인 연락처", "hint": "수사관이 연락할 전화번호"},
            {"id": "accused_name", "label": "피고소인 이름", "hint": "신고 대상이 되는 사람 (가해자 혐의자). 모르면 '불상'"},
            {"id": "accused_addr", "label": "피고소인 주소/연락처 (아는 경우)", "hint": "아는 경우만 입력. 모르면 비워두세요"},
            {"id": "crime_type", "label": "죄명 (예: 사기, 횡령, 명예훼손 등)", "hint": "어떤 범죄인지. 잘 모르면 '사기 등'으로 입력해도 됩니다"},
            {"id": "incident", "label": "범죄 사실 (시간순, 구체적으로)", "hint": "언제, 어디서, 어떻게 피해를 입었는지 날짜와 함께 상세히"},
            {"id": "damage", "label": "피해 내용 (금액, 피해 정도)", "hint": "금전적 피해 금액, 정신적 피해 등"},
            {"id": "evidence", "label": "증거 (있는 경우)", "hint": "카카오톡, 계좌이체 내역, 녹취, 문자 등. 없으면 비워두세요"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 고소장을 작성하세요.

고소인: {complainant_name} ({complainant_addr}, {complainant_phone})
피고소인: {accused_name} ({accused_addr})
죄명: {crime_type}
범죄 사실: {incident}
피해: {damage}
증거: {evidence}

형사소송법 기준 고소장 형식으로 작성하세요.
죄명별 형법 조항 명시, 수사기관 제출 가능 수준으로 작성.""",
    },

    "iou": {
        "name": "차용증",
        "fields": [
            {"id": "lender_name", "label": "채권자(빌려주는 사람)", "hint": "돈을 빌려주는 사람 (나중에 돌려받을 사람)"},
            {"id": "borrower_name", "label": "채무자(빌리는 사람)", "hint": "돈을 빌리는 사람 (갚을 의무가 있는 사람)"},
            {"id": "borrower_id", "label": "채무자 주민번호", "hint": "법적 효력을 위해 필요. 뒷자리는 * 처리 가능"},
            {"id": "amount", "label": "차용 금액 (원)", "hint": "빌리는 금액 (숫자만, 예: 3000000)"},
            {"id": "interest_rate", "label": "이자율 (%, 없으면 0)", "hint": "연 이자율. 법정 최고 20% 초과 불가. 무이자이면 0"},
            {"id": "repay_date", "label": "상환일", "hint": "돈을 갚기로 한 날짜 (예: 2025-12-31)"},
            {"id": "repay_method", "label": "상환 방법 (일시/분할)", "hint": "한 번에 갚으면 '일시상환', 나눠서 갚으면 '분할상환 (월 N만원씩)'"},
        ],
        "prompt": """당신은 법률 전문가입니다. 아래 정보로 차용증을 작성하세요.

채권자: {lender_name}
채무자: {borrower_name} ({borrower_id})
금액: {amount}원
이자율: 연 {interest_rate}%
상환일: {repay_date}
상환방법: {repay_method}

법적 효력이 있는 차용증으로 작성하세요.
이자제한법(연 20% 초과 불가) 적용, 공증 안내 문구 포함.""",
    },
}
