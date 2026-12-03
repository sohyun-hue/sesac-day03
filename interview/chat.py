"""Solar를 이용한 터미널 면접 연습 챗봇."""

import os

import requests
from dotenv import load_dotenv


API_URL = "https://api.upstage.ai/v1/chat/completions"
MODEL = "solar-mini-4"

SYSTEM_PROMPT = """당신은 한국어 면접관입니다.
사용자와 실제 면접처럼 자연스럽고 예의 있게 대화하세요.
첫 응답에서는 지원 직무와 경험을 파악할 수 있는 면접 질문을 하나만 하세요.
그 뒤에는 사용자의 답변을 듣고, 답변 내용에 맞는 꼬리 질문을 정확히 하나만 하세요.
질문을 여러 개 한꺼번에 하거나 답변을 평가하고 조언하지 마세요.
앞서 나눈 대화의 내용을 기억해 질문에 반영하세요.
매 응답은 짧고 명확하게 작성하세요."""


def ask_solar(api_key: str, messages: list[dict[str, str]]) -> str:
    """대화 이력을 Solar에 보내고 면접관의 응답을 돌려줍니다."""
    response = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={"model": MODEL, "messages": messages},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def main() -> None:
    load_dotenv()
    api_key = os.getenv("UPSTAGE_API_KEY")
    if not api_key:
        print("오류: .env 파일에 UPSTAGE_API_KEY를 설정해 주세요.")
        return

    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("면접 연습을 시작합니다. 끝내려면 '종료'를 입력하세요.\n")

    try:
        question = ask_solar(
            api_key,
            messages
            + [
                {
                    "role": "user",
                    "content": "면접을 시작해 주세요. 첫 질문을 하나 해 주세요.",
                }
            ],
        )
        messages.append({"role": "assistant", "content": question})
        print(f"면접관: {question}")

        while True:
            answer = input("나: ").strip()
            if answer == "종료":
                print("면접 연습을 마칩니다.")
                break
            if not answer:
                print("답변을 입력하거나 '종료'를 입력해 주세요.")
                continue

            messages.append({"role": "user", "content": answer})
            follow_up = ask_solar(api_key, messages)
            messages.append({"role": "assistant", "content": follow_up})
            print(f"면접관: {follow_up}")
    except requests.RequestException as error:
        print(f"API 요청 중 오류가 발생했습니다: {error}")
    except (KeyError, IndexError, TypeError, ValueError):
        print("API 응답을 읽지 못했습니다. 잠시 후 다시 시도해 주세요.")
    except (EOFError, KeyboardInterrupt):
        print("\n면접 연습을 마칩니다.")


if __name__ == "__main__":
    main()
