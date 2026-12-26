import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"


def validate_api_key():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[ERROR] GEMINI_API_KEY 환경변수가 설정되지 않았습니다.")
        print("## 예) export GEMINI_API_KEY='YOUR_KEY'")
        return None
    return api_key


def call_ai(
    prompt,
    model=DEFAULT_MODEL,
    temperature=0.7,
    max_output_tokens=500,
    call_count=1,
):
    api_key = validate_api_key()
    if not api_key:
        return None

    print(
        f"[INFO] Gemini API 요청 중... "
        f"(호출 {call_count}회 | model={model}, temperature={temperature}, max_output_tokens={max_output_tokens})"
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
            ),
        )
        return response.text
    except Exception as e:
        print(f"[ERROR] API 호출 실패: {e}")
        return None
