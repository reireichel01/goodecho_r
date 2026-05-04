import json
import random
from pathlib import Path
from agent import run_agent
from personas import PERSONAS
from world import PLACES

OUTPUT_PATH = Path(__file__).parent / "output/daily_report.jsonl"
TOTAL_DAYS = 50
PLACE_IDS = list(PLACES.keys())


def assign_places(personas: list) -> dict:
    """各エージェントにランダムで場所を割り当てる（1日1場所）"""
    assignment = {}
    shuffled = PLACE_IDS[:]
    for i, p in enumerate(personas):
        assignment[p["id"]] = shuffled[i % len(shuffled)]
    random.shuffle(shuffled)
    return assignment


def run_simulation():
    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    OUTPUT_PATH.write_text("")  # クリア

    print(f"=== ISS シミュレーション開始（{TOTAL_DAYS}日間 × {len(PERSONAS)}人）===\n")

    for day in range(1, TOTAL_DAYS + 1):
        phase = "フェーズA：ナッジなし" if day <= 25 else "フェーズB：ナッジあり"
        print(f"--- {day:02d}日目 / {TOTAL_DAYS}日  [{phase}] ---")

        place_assignment = assign_places(PERSONAS)

        for persona in PERSONAS:
            place_id = place_assignment[persona["id"]]
            others = [p for p in PERSONAS if p["id"] != persona["id"]]

            result = run_agent(persona, day, place_id, others)

            with OUTPUT_PATH.open("a") as f:
                f.write(json.dumps(result, ensure_ascii=False) + "\n")

            gap = result["private_stress"] - result["public_stress"]
            gap_str = f"（乖離+{gap}）" if gap > 0 else ""
            print(
                f"  {result['name']:<10} "
                f"表向き:{result['public_stress']} 内心:{result['private_stress']} {gap_str:<12} "
                f"幸福度:{result['happiness']}  "
                f"使用:{result.get('used_object') or 'なし'}"
            )

        print()

    print(f"=== 完了。出力先: {OUTPUT_PATH} ===")


if __name__ == "__main__":
    run_simulation()
