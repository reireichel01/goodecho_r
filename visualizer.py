import json
import matplotlib
import matplotlib.font_manager as fm

# ヒラギノ角ゴシックを登録して日本語フォントとして使用
_JP_FONT_PATH = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
fm.fontManager.addfont(_JP_FONT_PATH)
_jp_prop = fm.FontProperties(fname=_JP_FONT_PATH)
matplotlib.rcParams['font.family'] = _jp_prop.get_name()

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path
from collections import defaultdict

INPUT_PATH = Path("output/daily_report.jsonl")
OUTPUT_VIDEO = Path("output/simulation.mp4")

PERSONA_COLORS = {
    "sofia":  "#E74C3C",
    "amara":  "#E67E22",
    "linh":   "#F1C40F",
    "tanaka": "#2ECC71",
    "chen":   "#1ABC9C",
    "henri":  "#3498DB",
    "jake":   "#9B59B6",
    "karim":  "#34495E",
    "dawit":  "#E91E63",
    "arjun":  "#00BCD4",
}

PERSONA_LABELS = {
    "sofia": "Sofia", "amara": "Amara", "linh": "Linh", "tanaka": "田中",
    "chen": "陳偉", "henri": "Henri", "jake": "Jake",
    "karim": "Karim", "dawit": "Dawit", "arjun": "Arjun",
}


def load_data():
    records = []
    with INPUT_PATH.open() as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def build_daily_stats(records):
    """day → persona → record のマップを作成"""
    day_map = defaultdict(dict)
    for r in records:
        day_map[r["day"]][r["persona"]] = r
    return day_map


def make_video(records):
    day_map = build_daily_stats(records)
    all_days = sorted(day_map.keys())
    personas = list(PERSONA_COLORS.keys())

    # ストレス履歴を蓄積
    history_private = defaultdict(list)
    history_public = defaultdict(list)
    history_happy = defaultdict(list)

    fig = plt.figure(figsize=(16, 9), facecolor="#0D1117")
    fig.suptitle("ISS 一般人滞在シミュレーション", color="white", fontsize=16, fontweight="bold", y=0.98)

    # レイアウト
    gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.35,
                          left=0.06, right=0.97, top=0.92, bottom=0.06)
    ax_stress  = fig.add_subplot(gs[0, :2])   # ストレス推移（上左）
    ax_happy   = fig.add_subplot(gs[1, :2])   # 幸福度推移（中左）
    ax_gap     = fig.add_subplot(gs[2, :2])   # public/privateギャップ（下左）
    ax_bar     = fig.add_subplot(gs[:, 2])    # 今日のバー（右）

    for ax in [ax_stress, ax_happy, ax_gap, ax_bar]:
        ax.set_facecolor("#161B22")
        for spine in ax.spines.values():
            spine.set_color("#30363D")
        ax.tick_params(colors="#8B949E")
        ax.xaxis.label.set_color("#8B949E")
        ax.yaxis.label.set_color("#8B949E")
        ax.title.set_color("#C9D1D9")

    ax_stress.set_title("内心ストレス推移", fontsize=11)
    ax_happy.set_title("幸福度推移", fontsize=11)
    ax_gap.set_title("ストレス乖離（内心 − 表向き）", fontsize=11)
    ax_bar.set_title("本日のストレス", fontsize=11)

    def update(frame_idx):
        frame_idx = min(frame_idx, len(all_days) - 1)
        day = all_days[frame_idx]
        today = day_map[day]

        # 既に記録済みなら追加しない（2重呼び出し対策）
        if len(history_private[personas[0]]) <= frame_idx:
            for pid in personas:
                rec = today.get(pid, {})
                history_private[pid].append(rec.get("private_stress", np.nan))
                history_public[pid].append(rec.get("public_stress", np.nan))
                history_happy[pid].append(rec.get("happiness", np.nan))

        n = frame_idx + 1
        days_so_far = all_days[:n]

        for ax in [ax_stress, ax_happy, ax_gap]:
            ax.cla()
            ax.set_facecolor("#161B22")
            for spine in ax.spines.values():
                spine.set_color("#30363D")
            ax.tick_params(colors="#8B949E")

        # Phase境界線
        for ax in [ax_stress, ax_happy, ax_gap]:
            ax.axvline(x=25, color="#F0A500", linewidth=1.2, linestyle="--", alpha=0.7, label="ナッジ投入")

        # ストレス推移
        ax_stress.set_title("内心ストレス推移", fontsize=11, color="#C9D1D9")
        for pid in personas:
            vals = history_private[pid][:n]
            ax_stress.plot(days_so_far, vals, color=PERSONA_COLORS[pid], linewidth=1.4, alpha=0.85)
        ax_stress.set_ylim(0, 10.5)
        ax_stress.set_xlim(1, 50)
        ax_stress.set_ylabel("ストレス", color="#8B949E")
        ax_stress.axhspan(7, 10.5, alpha=0.08, color="red")

        # 幸福度推移
        ax_happy.set_title("幸福度推移", fontsize=11, color="#C9D1D9")
        for pid in personas:
            vals = history_happy[pid][:n]
            ax_happy.plot(days_so_far, vals, color=PERSONA_COLORS[pid], linewidth=1.4, alpha=0.85)
        ax_happy.set_ylim(0, 10.5)
        ax_happy.set_xlim(1, 50)
        ax_happy.set_ylabel("幸福度", color="#8B949E")
        ax_happy.axhspan(7, 10.5, alpha=0.06, color="#2ECC71")

        # ギャップ
        ax_gap.set_title("ストレス乖離（内心 − 表向き）", fontsize=11, color="#C9D1D9")
        for pid in personas:
            gaps = [
                (p - u) if not (np.isnan(p) or np.isnan(u)) else np.nan
                for p, u in zip(history_private[pid][:n], history_public[pid][:n])
            ]
            ax_gap.plot(days_so_far, gaps, color=PERSONA_COLORS[pid], linewidth=1.4, alpha=0.85)
        ax_gap.set_ylim(-2, 8)
        ax_gap.set_xlim(1, 50)
        ax_gap.set_ylabel("乖離値", color="#8B949E")
        ax_gap.axhline(0, color="#30363D", linewidth=0.8)
        ax_gap.set_xlabel("経過日数", color="#8B949E")

        # 今日のバーチャート
        ax_bar.cla()
        ax_bar.set_facecolor("#161B22")
        for spine in ax_bar.spines.values():
            spine.set_color("#30363D")
        ax_bar.tick_params(colors="#8B949E")
        ax_bar.set_title(f"{day:02d}日目  {'🔴 ナッジなし' if day <= 25 else '🟢 ナッジあり'}", fontsize=11, color="#C9D1D9")

        y_pos = np.arange(len(personas))
        priv_vals = [today.get(pid, {}).get("private_stress", 5) for pid in personas]
        pub_vals  = [today.get(pid, {}).get("public_stress", 5) for pid in personas]
        colors    = [PERSONA_COLORS[pid] for pid in personas]
        labels    = [PERSONA_LABELS[pid] for pid in personas]

        ax_bar.barh(y_pos + 0.18, priv_vals, height=0.32, color=colors, alpha=0.9, label="private")
        ax_bar.barh(y_pos - 0.18, pub_vals,  height=0.32, color=colors, alpha=0.4, label="public")
        ax_bar.set_yticks(y_pos)
        ax_bar.set_yticklabels(labels, color="#C9D1D9", fontsize=9)
        ax_bar.set_xlim(0, 10.5)
        ax_bar.set_xlabel("ストレス（濃色=内心 / 薄色=表向き）", color="#8B949E", fontsize=8)
        ax_bar.axvline(7, color="red", linewidth=0.8, alpha=0.5)

        # 凡例（初回のみ）
        if frame_idx == 0:
            patches = [mpatches.Patch(color=PERSONA_COLORS[pid], label=PERSONA_LABELS[pid])
                       for pid in personas]
            ax_stress.legend(handles=patches, loc="upper right", fontsize=6,
                             facecolor="#0D1117", labelcolor="#C9D1D9", framealpha=0.6)

        # 平均ストレスを fig タイトルに
        avg_priv = np.nanmean([today.get(pid, {}).get("private_stress", np.nan) for pid in personas])
        avg_hap  = np.nanmean([today.get(pid, {}).get("happiness", np.nan) for pid in personas])
        fig.suptitle(
            f"ISS 一般人滞在シミュレーション  |  {day:02d}日目 / 50日  "
            f"平均ストレス（内心）: {avg_priv:.1f}  平均幸福度: {avg_hap:.1f}",
            color="white", fontsize=14, fontweight="bold", y=0.98
        )

    ani = animation.FuncAnimation(
        fig, update, frames=len(all_days), interval=400, repeat=False
    )

    output_gif = OUTPUT_VIDEO.with_suffix(".gif")
    writer = animation.PillowWriter(fps=2)
    print(f"GIF保存中: {output_gif}")
    ani.save(str(output_gif), writer=writer)
    print("完了")
    plt.close()


if __name__ == "__main__":
    records = load_data()
    if not records:
        print("データがありません。先に simulation.py を実行してください。")
    else:
        make_video(records)
