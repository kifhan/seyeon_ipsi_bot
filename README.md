# 수행평가 계획서 제출 봇

고등학생의 수행평가 계획서를 검토하고 접수하는 텔레그램 봇입니다.

## 기능

- 📝 수행평가 계획서 양식 제공
- 🤖 AI 기반 계획서 검토 (Gemini API)
- ✅ 승인/반려 자동 판정
- 💾 승인된 계획서 CSV 파일 저장

## 설치 방법

1. 저장소 클론
```bash
git clone <repository-url>
cd seyeon_ipsi_bot
```

2. 가상환경 생성 및 활성화
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

3. 필요한 패키지 설치
```bash
pip install pytelegrambotapi google-generativeai python-dotenv
```

## 환경 설정

`.env` 파일을 생성하고 다음 내용을 입력하세요:

```env
TELEGRAM_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### API 키 발급 방법

- **Telegram Bot Token**: [@BotFather](https://t.me/botfather)에게 `/newbot` 명령어로 봇 생성
- **Gemini API Key**: [Google AI Studio](https://aistudio.google.com/app/apikey)에서 발급

## 사용 방법

1. 봇 실행
```bash
python bot.py
```

2. 텔레그램에서 봇 찾기 및 `/start` 명령어 입력

3. 제공된 양식에 따라 계획서 작성 후 전송

## 제출 양식

```
0. 이름/학번 :
1. 과목 :
2. 진로 :
3. 주제 :
4. 기한 :
5. 양식 :
6. 분량 :
8. 강조 내용 :
```

## 파일 구조

```
seyeon_ipsi_bot/
├── bot.py              # 메인 봇 코드
├── .env                # 환경 변수 (git에 포함 안 됨)
├── .gitignore          # Git 제외 파일 목록
├── csv/                # 승인된 계획서 저장 폴더
│   └── submissions.csv
└── README.md           # 프로젝트 설명서
```

## 검토 기준

AI는 다음 항목을 검토합니다:

1. **필수 정보 누락 확인**
2. **논리적 연결성 확인** (주제가 과목 및 진로와 연결되는지)
3. **주제의 구체성 확인**

## 출력 결과

- ✅ **승인**: 완벽한 계획서는 자동으로 데이터베이스에 저장
- ❌ **반려**: 부족한 점을 구체적으로 지적하고 재작성 요청

## 라이센스

MIT License
