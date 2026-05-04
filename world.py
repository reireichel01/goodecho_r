PHASES = {
    "A": {"start": 1, "end": 25, "nudge": False},
    "B": {"start": 26, "end": 50, "nudge": True},
}

PLACES = {
    "private_room": {
        "name": "個室ブース",
        "role": "睡眠・内省",
        "privacy": 3,
        "description": "小さな個室。カーテン一枚で仕切られた自分だけの空間。何もない。それだけで救われることがある。",
        "nudge_objects": [],
    },
    "harmony": {
        "name": "Harmony共用部",
        "role": "食事・交流",
        "privacy": 1,
        "description": "食事・会話・休憩の中心地。常に誰かがいる。",
        "nudge_objects": [
            {
                "name": "共有レシピノート",
                "description": "誰でも書き込める手書きノート。故郷の料理を書いた人がいる。",
            },
            {
                "name": "ミニライブラリ",
                "description": "10冊ほどの文庫本と、クルーが持ち込んだ雑誌。",
            },
        ],
    },
    "cupola": {
        "name": "キューポラ",
        "role": "地球観察・瞑想",
        "privacy": 2,
        "description": "直径90cmのドーム型窓。地球が見える。言葉にならない気持ちになる場所。",
        "nudge_objects": [
            {
                "name": "地球ビュー窓",
                "description": "青い地球が眼下に広がる。ホームシックが和らぐ人もいれば、逆に遠さを感じる人もいる。",
            },
        ],
    },
    "corridor_corner": {
        "name": "通路の隅",
        "role": "ひとりになれる場所",
        "privacy": 3,
        "description": "誰も来ない通路の端。照明が少し暗い。",
        "nudge_objects": [
            {
                "name": "落書きスペース（匿名）",
                "description": "壁の一角にホワイトボードシート。名前を書かなくていい。感情を置いていける。",
            },
        ],
    },
    "lab_kibo": {
        "name": "きぼう実験棟",
        "role": "作業・研究補助",
        "privacy": 1,
        "description": "JAXAの実験モジュール。専門的な作業が行われる。集中できる反面、孤独になりやすい。",
        "nudge_objects": [],
    },
    "exercise": {
        "name": "運動エリア",
        "role": "体力維持",
        "privacy": 2,
        "description": "トレッドミルと筋力トレーニング機器。1日2時間の運動が義務づけられている。",
        "nudge_objects": [],
    },
}


def get_available_objects(day: int) -> list[str]:
    """Day25以降にナッジオブジェクトが利用可能になる"""
    if day < 26:
        return []
    objects = []
    for place in PLACES.values():
        for obj in place["nudge_objects"]:
            objects.append(obj["name"])
    return objects


def get_place_description(place_id: str, day: int) -> str:
    place = PLACES[place_id]
    desc = place["description"]
    if day >= 26 and place["nudge_objects"]:
        obj_desc = "\n".join(
            f'・{o["name"]}：{o["description"]}' for o in place["nudge_objects"]
        )
        desc += f"\n\n【今日から設置されたもの】\n{obj_desc}"
    return desc
