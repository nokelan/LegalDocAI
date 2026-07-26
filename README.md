# LawBot (AI 법률문서 도우미)

법률 문서 작성, 문서 분석, 법령·판례 검색, 법률 Q&A를 지원하는 웹 앱입니다.

## 주요 기능

- 문서 생성: 소장, 내용증명, 임대차계약서, 용역(프리랜서)계약서, 근로계약서, 합의서, 고소장, 차용증
- 문서 분석: 업로드한 법률 문서의 위험 조항·누락 조항 분석
- 법령·판례 검색: 법제처 Open API 연동
- 문서 기반 Q&A / 법령 챗봇

## AI 공급자

Claude(Anthropic), OpenAI, Gemini(Google) 중 하나를 설정 화면에서 선택해 사용합니다. 각 공급자의 API 키는 사용자가 직접 발급받아 입력하며, Windows DPAPI로 로컬에 암호화 저장됩니다.

## 실행 방법

```bash
pip install -r requirements.txt
python main.py
```

최초 실행 시 `config.json`이 자동 생성됩니다. 브라우저에서 설정 화면에 진입해 Claude/OpenAI/Gemini 중 하나와 법제처 API 키를 입력하세요.

## 주의사항 (host 설정)

`config.json`의 `host`는 기본값 `127.0.0.1`(로컬 전용)입니다. 모든 API에 별도 인증이 없으므로, `host`를 `0.0.0.0` 등으로 변경해 외부에 노출하면 저장된 AI API 키와 문서 생성 기능이 같은 네트워크의 누구에게나 인증 없이 접근 가능해집니다. 로컬 PC에서만 사용하고, `host` 값은 변경하지 마세요.

## 참고

법률 문서 생성/분석 결과는 참고용이며 법적 효력이 없습니다. 실제 법적 판단은 전문 법률가(변호사)에게 문의하세요.

## License

MIT License. See [LICENSE](LICENSE).

---
Created by LawBot (KJH)
