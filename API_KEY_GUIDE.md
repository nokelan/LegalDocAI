# Claude API 키 발급 매뉴얼

## 1단계: Anthropic 계정 생성
1. https://console.anthropic.com 접속
2. "Sign Up" 클릭 → 이메일/구글 계정으로 가입

## 2단계: API 키 발급
1. 로그인 후 좌측 메뉴 "API Keys" 클릭
2. "Create Key" 버튼 클릭
3. 키 이름 입력 (예: legal-doc) → "Create Key"
4. 생성된 키(sk-ant-api03-...) 복사 — 한 번만 표시됨

## 3단계: config.json 설정
프로그램 폴더의 config.json 파일 열기:
```json
{
    "claude_api_key": "여기에_발급받은_키_붙여넣기",
    ...
}
```

## 4단계: 크레딧 충전
1. Anthropic Console → "Billing" 메뉴
2. 카드 등록 후 충전 (최소 $5)
3. 사용량: 문서 1건당 약 $0.003~0.01 수준

## 5단계: 프로그램 실행
- run.bat 더블클릭
- 브라우저에서 http://127.0.0.1:8500 접속
