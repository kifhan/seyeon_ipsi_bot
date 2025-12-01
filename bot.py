import telebot
import google.generativeai as genai
import json
import re
import csv
from datetime import datetime
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# ==========================================
# 1. 설정 (Configuration)
# ==========================================
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN") # 봇파더에게 받은 토큰
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")     # AI Studio에서 받은 키

# API 설정
bot = telebot.TeleBot(TELEGRAM_TOKEN)
genai.configure(api_key=GEMINI_API_KEY)

# ==========================================
# 2. 시스템 프롬프트 (검수 로직)
# ==========================================
SYSTEM_PROMPT = """
당신은 고등학생의 '수행평가 계획서'를 검토하는 엄격한 AI 교사입니다.

[입력 양식 기준]
0. 이름/학번, 1. 과목, 2. 진로, 3. 과제 주제, 4. 기한, 5. 양식, 6. 분량, 8. 선생님 강조 내용

[수행 절차]
1. 필수 정보 누락 확인.
2. 논리적 연결성 확인 (주제가 과목 및 진로와 연결되는지).
3. 주제의 구체성 확인.

[출력 규칙]
- 상황 A (반려): 부족한 점을 구체적으로 지적하고 재작성 요청 (텍스트로 응답).
- 상황 B (승인): 완벽할 경우, 오직 JSON 데이터만 출력.

[JSON 승인 예시]
{
  "status": "approved",
  "student_id": "20513 김철수",
  "subject": "확률과 통계",
  "topic": "베이즈 정리 활용",
  "teacher_note": "실생활 예시 포함"
}
"""

# Gemini 모델 초기화 (System Instruction 적용)
model = genai.GenerativeModel(
    model_name='gemini-1.5-flash',
    system_instruction=SYSTEM_PROMPT
)

# ==========================================
# 3. 데이터 저장 함수 (CSV 파일)
# ==========================================
def save_to_csv(data_dict):
    # csv 폴더 생성
    csv_folder = "csv"
    os.makedirs(csv_folder, exist_ok=True)
    
    file_name = os.path.join(csv_folder, "submissions.csv")
    file_exists = os.path.isfile(file_name)
    
    # 저장할 필드 정의
    fields = ["timestamp", "student_id", "subject", "topic", "status"]
    
    with open(file_name, mode='a', newline='', encoding='utf-8-sig') as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        
        if not file_exists:
            writer.writeheader()
        
        # 데이터 정제 및 타임스탬프 추가
        row = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "student_id": data_dict.get("student_id", "N/A"),
            "subject": data_dict.get("subject", "N/A"),
            "topic": data_dict.get("topic", "N/A"),
            "status": data_dict.get("status", "approved")
        }
        writer.writerow(row)
    print(f"[-] 데이터 저장 완료: {row['student_id']}")

# ==========================================
# 4. 봇 핸들러 (Bot Logic)
# ==========================================

@bot.message_handler(commands=['start'])
def send_welcome(message):
    guide_text = (
        "📝 **수행평가 계획서 제출 봇입니다.**\n\n"
        "아래 양식을 복사하여 내용을 채운 뒤 전송해주세요.\n"
        "내용이 부실하면 반려될 수 있습니다.\n\n"
        "---(양식)---\n"
        "0. 이름/학번 :\n"
        "1. 과목 :\n"
        "2. 진로 :\n"
        "3. 주제 :\n"
        "4. 기한 :\n"
        "5. 양식 :\n"
        "6. 분량 :\n"
        "8. 강조 내용 :"
    )
    bot.reply_to(message, guide_text, parse_mode="Markdown")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_input = message.text
    chat_id = message.chat.id
    
    # 사용자에게 처리 중임을 알림
    processing_msg = bot.send_message(chat_id, "🤖 내용을 검토 중입니다...")

    try:
        # Gemini에게 전송
        response = model.generate_content(user_input)
        ai_reply = response.text
        
        # JSON 형식인지 확인 (승인 여부 판단)
        if '"status": "approved"' in ai_reply:
            # 1. JSON 추출 (Markdown 코드 블록 제거)
            clean_json = re.search(r'\{.*\}', ai_reply, re.DOTALL)
            
            if clean_json:
                json_str = clean_json.group(0)
                data = json.loads(json_str)
                
                # 2. 로컬 파일(CSV)에 저장
                save_to_csv(data)
                
                # 3. 사용자에게 성공 메시지
                final_msg = (
                    f"✅ **[접수 완료]**\n\n"
                    f"학생: {data.get('student_id')}\n"
                    f"주제: {data.get('topic')}\n\n"
                    f"데이터베이스에 안전하게 저장되었습니다."
                )
                bot.delete_message(chat_id, processing_msg.message_id)
                bot.send_message(chat_id, final_msg, parse_mode="Markdown")
            else:
                # JSON 파싱 실패 시 원본 출력
                bot.delete_message(chat_id, processing_msg.message_id)
                bot.reply_to(message, ai_reply)
                
        else:
            # 반려된 경우 (피드백 전송)
            bot.delete_message(chat_id, processing_msg.message_id)
            bot.reply_to(message, f"❌ **[반려]**\n\n{ai_reply}", parse_mode="Markdown")

    except Exception as e:
        bot.delete_message(chat_id, processing_msg.message_id)
        bot.reply_to(message, f"시스템 오류가 발생했습니다: {str(e)}")

# ==========================================
# 5. 실행
# ==========================================
print("Bot is running...")
bot.infinity_polling()