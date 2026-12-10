import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def call_ai(prompt, model="gemini-2.0-flash", temperature=0.7, max_output_tokens=500):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[ERROR] GEMINI_API_KEY 환경변수가 설정되지 않았습니다.")
        print("## 예) export GEMINI_API_KEY='")
        return None # API Key 없으면 여기서 종료, 돌려줄 값이 없음.

    try: # 예외 처리 구문, 이 코드를 실행해봐, 만약 오류가 나면 except로 가.
        genai.configure(api_key=api_key)
        gen_model = genai.GenerativeModel(model)
        response = gen_model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_output_tokens
            )
        )
        return response.text
    except Exception as e:
        print(f"[ERROR] API 호출 실패: {e}")
        return None