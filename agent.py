import json
import ollama
from world import get_place_description, get_available_objects

WORLD_CONTEXT = """
あなたはISSに滞在する一般人です。宇宙飛行士の訓練は受けていません。
地球帰還まで50日間、このステーションで生活します。

【環境】
・微小重力：物が浮く。歩けない。最初の数日は吐き気がある。
・閉鎖空間：外には出られない。宇宙空間が窓の向こうにある。
・通信制限：地球との通話は1日30分のみ。遅延2.5秒。
・クルー：あなたを含む10人の一般人。国籍・文化・言語がバラバラ。
・帰還予定：Day50の夜、地球へ帰還するカプセルが来る。
"""


def build_prompt(persona: dict, day: int, place_id: str, other_personas: list) -> str:
    place_desc = get_place_description(place_id, day)

    others_summary = "\n".join(
        f'・{p["name"]}（{p["country"]}、{p["occupation"]}）' for p in other_personas
    )

    midpoint_notice = ""
    if day == 25:
        midpoint_notice = "\n【通知】今日でちょうど半分です。25日後に地球に帰還します。\n"

    nudge_notice = ""
    if day == 26:
        nudge_notice = "\n【新しい設備】今日からステーション内にいくつかのアイテムが設置されました。\n"

    prompt = f"""
{WORLD_CONTEXT}
{midpoint_notice}{nudge_notice}

【あなたのプロフィール】
名前：{persona["name"]}
年齢：{persona["age"]}歳
出身：{persona["country"]}
職業：{persona["occupation"]}
性格：{persona["personality"]}
背景：{persona["background"]}
恐れていること：{persona["fear"]}
地上でのストレス基準値：{persona["baseline_stress"]}/10

【今日（Day {day}）いる場所】
{place_desc}

【今日一緒にいる可能性があるクルー】
{others_summary}

---

今日1日を過ごしてください。以下のJSON形式だけで回答してください。余分な文章は不要です。

{{
  "action": "今日したこと（1〜2文）",
  "interaction": "誰かとやりとりがあれば（なければnull）",
  "used_object": "使った善性オブジェクト名（なければnull）",
  "public_stress": 1〜10の整数,
  "private_stress": 1〜10の整数,
  "happiness": 1〜10の整数,
  "gap_reason": "public/privateにギャップがある理由（なければnull）",
  "stress_reason": "ストレスの原因（1文）",
  "today_highlight": "今日の印象的な瞬間（1文）"
}}
"""
    return prompt.strip()


def run_agent(persona: dict, day: int, place_id: str, other_personas: list) -> dict:
    prompt = build_prompt(persona, day, place_id, other_personas)
    try:
        response = ollama.chat(
            model="qwen2.5:7b",
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.8},
        )
        raw = response["message"]["content"].strip()
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        result = json.loads(raw)
    except Exception as e:
        result = {
            "action": "（生成失敗）",
            "interaction": None,
            "used_object": None,
            "public_stress": persona["baseline_stress"],
            "private_stress": persona["baseline_stress"],
            "happiness": 5,
            "gap_reason": None,
            "stress_reason": f"error: {str(e)[:80]}",
            "today_highlight": "（生成失敗）",
        }

    result.update({
        "persona": persona["id"],
        "name": persona["name"],
        "day": day,
        "place": place_id,
        "baseline_stress": persona["baseline_stress"],
    })
    return result
