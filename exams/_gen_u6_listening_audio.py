# -*- coding: utf-8 -*-
"""U6 paper listening TTS — roles must match buildPaperListenCards lookup keys."""
from __future__ import annotations

import asyncio
import hashlib
import json
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "audio" / "manifest.json"

VOICES = {
    "adultMale": ("en-US-GuyNeural", "+0Hz", "-18%"),
    "adultFemale": ("en-US-JennyNeural", "+0Hz", "-18%"),
    "boyChild": ("en-US-AndrewNeural", "+0Hz", "-20%"),
    "girlChild": ("en-US-AnaNeural", "+0Hz", "-18%"),
}

# Roles follow data.js / buildPaperListenCards (一默认 boyChild；二 boyChild；三 reply.role；四 passage.role)
CLIPS: list[tuple[str, str]] = [
    # 一 pictureSentences
    ("boyChild", "I see flowers around me. They are so beautiful."),
    ("boyChild", "I milk the cows on the farm every day. It's interesting."),
    ("boyChild", "Look! There is ice on the window. It's really cold."),
    ("boyChild", "The elephants walk into the forest. They are huge."),
    ("boyChild", "Plants can't live without water."),
    ("boyChild", "I like to look at the stars at night. They shine brightly."),
    ("boyChild", "It's 10 degrees below zero. It's very cold."),
    ("boyChild", "It doesn't rain in winter. Because it's cold and the water becomes snow."),
    ("boyChild", "Almost everything is nature—air, trees, lakes, animals... It's all around us."),
    ("boyChild", "The sun has come out. Snow turns into water."),
    # 二 orderDialogues（播放端固定 boyChild）
    (
        "boyChild",
        "Mike, what is nature? Let's find out on the Internet. Almost everything is nature—plants, animals, and the sun. I see. Nature is all around us.",
    ),
    (
        "boyChild",
        'Listen! "Ba..." Can you hear that? Yes. It\'s the sheep. They\'re calling you to feed them. I\'m coming.',
    ),
    (
        "boyChild",
        "Look! It's snowing outside. I love snow. Me, too. Let's go out and have fun.",
    ),
    (
        "boyChild",
        "Junjun has a high fever! Oh, it's too bad. Let's put an ice bag on his head. It will help cool his body.",
    ),
    (
        "boyChild",
        "Where do we go, Dad? The world is so big. Let's start this trip from Xishuangbanna, Yunnan. I'm excited about everything on the way.",
    ),
    # 三 paper replies
    (
        "adultFemale",
        "Mum, what is nature? Almost everything is nature—plants, animals, air and the sun. Oh, I see. It's all around us.",
    ),
    (
        "girlChild",
        "I'm on my uncle's farm. It's so much fun. What do you do there every day? I milk the cows, collect eggs, feed the pigs and eat fruit. Sounds great!",
    ),
    (
        "adultFemale",
        "It's so cold today. Look! There's ice on the window. Why does the water in the air turn into ice? When the water in the air meets the cold glass, it turns into ice. Oh, I understand.",
    ),
    (
        "boyChild",
        "Dad, where do we start this trip? We start this trip from Xishuangbanna, Yunnan. Wow, I'm so excited!",
    ),
    (
        "adultFemale",
        "Let's make a magic windmill. Good idea! What do we need? We need two cards, some colour pencils and a straw. OK, let's get prepared.",
    ),
    # 四 passage
    (
        "adultFemale",
        "Water is very important for everything. And it has different forms in the world. "
        "Water vapour, rain, snow and ice, they are all different forms of water. "
        "When it's warm and hot, snow and ice can turn into water. Water can become water vapour. "
        "When it's cool and cold, water vapour becomes rain, and water can turn into ice. "
        "That's why it doesn't snow in summer or it doesn't rain in winter.",
    ),
]


def file_id(accent: str, role: str, text: str) -> str:
    return hashlib.sha1(f"{accent}|{role}|{text}".encode("utf-8")).hexdigest()[:20]


async def synth_one(path: Path, text: str, voice: str, pitch: str, rate: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    await edge_tts.Communicate(text, voice, pitch=pitch, rate=rate).save(str(path))


async def main() -> None:
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    else:
        man = {"version": 2, "engine": "edge-tts-neural", "clips": {}}
    clips = man.setdefault("clips", {})
    accent = "en-US"
    fail = 0
    for role, text in CLIPS:
        voice, pitch, rate = VOICES[role]
        fid = file_id(accent, role, text)
        rel = f"audio/{accent}/{role}/{fid}.mp3"
        abs_path = ROOT / rel
        key = f"{accent}|{role}|{text}"
        if key in clips and abs_path.exists() and abs_path.stat().st_size > 800:
            print("skip", role, text[:52])
            continue
        for attempt in range(4):
            try:
                await synth_one(abs_path, text, voice, pitch, rate)
                if abs_path.exists() and abs_path.stat().st_size > 800:
                    clips[key] = rel.replace("\\", "/")
                    print("ok", role, text[:52])
                    break
            except Exception as e:
                print("retry", attempt + 1, role, type(e).__name__)
                await asyncio.sleep(1.2 * (attempt + 1))
        else:
            fail += 1
            print("FAIL", role, text[:52])
        await asyncio.sleep(0.25)
    MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    print("done fail", fail, "u6 clips", len(CLIPS))


if __name__ == "__main__":
    asyncio.run(main())
