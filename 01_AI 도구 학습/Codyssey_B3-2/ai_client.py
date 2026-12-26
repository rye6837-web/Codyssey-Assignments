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
    except (ConnectionError, TimeoutError) as e:
        print(f"[ERROR] 네트워크 연결/시간 초과 오류: {e}")
        print("## 인터넷 연결 상태를 확인한 뒤 다시 실행하세요.")
        return None
    except Exception as e:
        err_msg = str(e)
        lower_msg = err_msg.lower()
        if any(k in lower_msg for k in ("connection", "timeout", "dns", "network")):
            print(f"[ERROR] 네트워크 오류로 API에 연결하지 못했습니다: {err_msg}")
            print("## 네트워크/방화벽 상태를 확인한 뒤 다시 시도하세요.")
        elif "503" in err_msg or "unavailable" in lower_msg:
            print(f"[ERROR] 서버 일시 혼잡(503 UNAVAILABLE): {err_msg}")
            print("## 잠시 후 재시도하거나 --model gemini-3.5-flash-lite 옵션을 사용하세요.")
        elif any(k in lower_msg for k in ("401", "403", "api_key_invalid", "permission")):
            print(f"[ERROR] API 인증 오류: {err_msg}")
            print("## GEMINI_API_KEY 값을 다시 확인하고 재설정한 뒤 재실행하세요.")
        elif "429" in err_msg or "resource_exhausted" in lower_msg:
            print(f"[ERROR] API 호출 한도 초과(429): {err_msg}")
            print("## 잠시 후 재시도하거나 요청 빈도를 줄이세요.")
        else:
            print(f"[ERROR] API 호출 실패: {err_msg}")
        return None
