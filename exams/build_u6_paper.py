# -*- coding: utf-8 -*-
"""Build U6 practice Word/PDF — same layout rules as U5 (宋体/黑体/Times, tight footer, real crops)."""
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent
CROPS = ROOT / "source" / "crops" / "u6"
OUT = ROOT

BODY = 11
STEM = 11
OPT = 11
SEC = 12
TITLE = 15


def font(run, name="宋体", size=BODY, bold=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def font_en(run, size=BODY, bold=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    run.bold = bold


def P(doc, text, *, size=BODY, bold=False, center=False, before=0, after=2, indent=None, en=False, name=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.paragraph_format.line_spacing = 1.15
    if indent is not None:
        p.paragraph_format.first_line_indent = Cm(indent)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    if en:
        font_en(r, size=size, bold=bold)
    else:
        font(r, name=name or ("黑体" if bold and size >= SEC else "宋体"), size=size, bold=bold)
    return p


def blank(n=14):
    return "_" * n


def S(doc, text):
    P(doc, text, size=SEC, bold=True, before=6, after=3, name="黑体")


def add_pic(doc, path: Path | None, width_cm=13.0):
    if not path or not path.exists():
        P(doc, "【图缺失】", size=11, center=True)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))


def set_page_footer(section, page: int, total: int = 4):
    footer = section.footer
    footer.is_linked_to_previous = False
    for p in list(footer.paragraphs):
        p.clear()
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(f"英语 · 四上 · 第六单元  第 {page} 页（共 {total} 页）")
    font(r, size=8)


def apply_section_margins(section):
    section.top_margin = Cm(1.1)
    section.bottom_margin = Cm(0.55)
    section.left_margin = Cm(1.5)
    section.right_margin = Cm(1.5)
    section.footer_distance = Cm(0.25)


def build_paper() -> Path:
    doc = Document()
    sec = doc.sections[0]
    apply_section_margins(sec)
    set_page_footer(sec, 1)

    # —— Page 1：听力 一 / 二 / 三(1–2) ——
    P(doc, "英语 · 四上 · 第六单元练习", size=TITLE, bold=True, center=True, after=3, name="黑体")
    P(doc, "小学________ 四年级____班  姓名____________  成绩________", size=BODY, center=True, after=3)
    P(doc, "听力部分", size=13, bold=True, center=True, after=4, name="黑体")

    S(doc, "一、听句子，判断图片与所听内容是否相符，相符的写“T”，不相符的写“F”。")
    add_pic(doc, CROPS / "sec1.jpg", 15.0)

    S(doc, "二、听对话，根据听到的顺序，用字母 A—E 给下列图片排序。")
    add_pic(doc, CROPS / "sec2.jpg", 14.2)

    S(doc, "三、听对话，选择正确答案，将序号写在题前括号内。")
    q3 = [
        [
            ("A", "Only plants."),
            ("B", "Almost everything is nature."),
            ("C", "Just animals."),
        ],
        [
            ("A", "Feed the sheep."),
            ("B", "Go fishing."),
            ("C", "Eat fruit."),
        ],
    ]
    stems = [
        "What is nature?",
        "What does the girl do on the farm every day?",
    ]
    for i, (stem, opts) in enumerate(zip(stems, q3), 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(f"(  ) {i}. {stem}")
        font_en(r, size=OPT)
        line = "     ".join(f"{lab}. {t}" for lab, t in opts)
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(6)
        p2.paragraph_format.line_spacing = 1.2
        r = p2.add_run(line)
        font_en(r, size=OPT)

    # —— Page 2：三(3–5) / 四 / 五 ——
    sec2 = doc.add_section()
    apply_section_margins(sec2)
    set_page_footer(sec2, 2)

    more = [
        (
            "Why does the water in the air turn into ice on the window?",
            [
                ("A", "Because the room is warm."),
                ("B", "Because the water is cold."),
                ("C", "Because the water in the air meets the cold glass."),
            ],
        ),
        (
            "Where do they start the trip?",
            [("A", "Yuxi."), ("B", "Xishuangbanna."), ("C", "Kunming.")],
        ),
        (
            "What do they need to make a magic windmill?",
            [
                ("A", "Two cards, a pencil and a straw."),
                ("B", "Two cards, some colour pencils and a straw."),
                ("C", "One card, some colour pencils and a stick."),
            ],
        ),
    ]
    for i, (stem, opts) in enumerate(more, 3):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"(  ) {i}. {stem}")
        font_en(r, size=OPT)
        line = "     ".join(f"{lab}. {t}" for lab, t in opts)
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(6)
        r = p2.add_run(line)
        font_en(r, size=OPT)

    S(doc, "四、听短文，根据内容填空。")
    passage4 = (
        f"Water is very important for everything. And it has different forms in the world. "
        f"Water vapour (水蒸气), 1. {blank(10)}, 2. {blank(10)} and 3. {blank(10)}, "
        f"they are all different forms of water. When it's 4. {blank(14)}, snow and ice can "
        f"5. {blank(10)} water. Water can become water vapour. When it's 6. {blank(14)}, "
        f"water vapour becomes rain, and water can turn into ice. That's why it doesn't snow "
        f"in summer or it doesn't rain in winter."
    )
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.45
    r = p.add_run(passage4)
    font_en(r, size=BODY)

    P(doc, "笔试部分", size=13, bold=True, center=True, before=6, after=4, name="黑体")

    S(doc, "五、判断下列单词画线部分发音是否相同，相同的写“T”，不同的写“F”。")
    pairs = [
        ("warm", "farm", "ar", "ar"),
        ("garden", "party", "ar", "ar"),
        ("morning", "sports", "or", "or"),
        ("doctor", "shorts", "or", "or"),
        ("far", "war", "ar", "ar"),
        ("pork", "story", "or", "or"),
        ("horse", "house", "or", "ou"),
        ("card", "star", "ar", "ar"),
    ]
    # two columns via table without heavy borders
    table = doc.add_table(rows=4, cols=2)
    for i, (a, b, ua, ub) in enumerate(pairs):
        r_i, c_i = i // 2, i % 2
        cell = table.rows[r_i].cells[c_i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(f"(  ) {i + 1}.  ")
        font_en(r, size=OPT)
        i0 = a.find(ua)
        if i0 < 0:
            r = p.add_run(a)
            font_en(r, size=OPT)
        else:
            r = p.add_run(a[:i0])
            font_en(r, size=OPT)
            r = p.add_run(a[i0 : i0 + len(ua)])
            font_en(r, size=OPT)
            r.font.underline = True
            r = p.add_run(a[i0 + len(ua) :])
            font_en(r, size=OPT)
        r = p.add_run("  —  ")
        font_en(r, size=OPT)
        i1 = b.find(ub)
        if i1 < 0:
            r = p.add_run(b)
            font_en(r, size=OPT)
        else:
            r = p.add_run(b[:i1])
            font_en(r, size=OPT)
            r = p.add_run(b[i1 : i1 + len(ub)])
            font_en(r, size=OPT)
            r.font.underline = True
            r = p.add_run(b[i1 + len(ub) :])
            font_en(r, size=OPT)

    # —— Page 3：六 / 七（短文整段放到第 4 页，避免原卷句中切断）——
    sec3 = doc.add_section()
    apply_section_margins(sec3)
    set_page_footer(sec3, 3)

    S(doc, "六、看图读短文，从方框中选择合适的词语补全短文，将序号写在横线上。")
    P(doc, "A. windy   B. excited   C. shining   D. fly kites   E. take a walk", size=OPT, after=3, en=True)
    add_pic(doc, CROPS / "sec6.jpg", 14.5)
    for line in [
        "Children like to be close to nature.",
        f"It's a sunny Saturday. The sun is 1. {blank(10)}. Kent and his sister 2. {blank(10)}. They are very happy.",
        f"It's a 3. {blank(10)} Sunday. Betty and her friend 4. {blank(10)} on the grassland. They are happy and 5. {blank(10)}.",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.35
        r = p.add_run(line)
        font_en(r, size=BODY)

    S(doc, "七、读句子，从方框中选择正确的答语，将序号写在题前括号内。")
    P(
        doc,
        "A. Let's go out and make a snowman.   B. I feel the wind and smell the flowers.\n"
        "C. That's too bad.   D. Yes, we can't live without nature.\n"
        "E. When the water in the air meets the cold glass, it turns into ice.",
        size=OPT,
        after=4,
        en=True,
    )
    for i, q in enumerate(
        [
            "What do you feel on the farm?",
            "Nature is all around us.",
            "There is ice on the window.",
            "It's rainy today.",
            "It's snowing outside.",
        ],
        1,
    ):
        P(doc, f"(  ) {i}. {q}", size=BODY, after=5, en=True)

    # —— Page 4：八整段 + 任务 + 九 ——
    sec4 = doc.add_section()
    apply_section_margins(sec4)
    set_page_footer(sec4, 4)

    S(doc, "八、阅读短文，完成任务。")
    passage8 = (
        "The sun shines on the sea, rivers, and lakes. Water can go up into the air and becomes part of it. "
        "We call the water in the air water vapour (水蒸气). The warm water vapour rises. The higher it goes, "
        "the cooler it gets. When water vapour cools, it forms clouds. Rain falls from the clouds. "
        "Water from the rain runs into the sea, rivers, and lakes."
    )
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.keep_together = True
    r = p.add_run(passage8)
    font_en(r, size=BODY)

    P(doc, "任务一：根据短文内容，用字母 A—D 给下列图片排序。", size=SEC, bold=True, before=4, after=3, name="黑体")
    add_pic(doc, CROPS / "sec8_cycle.jpg", 13.5)

    P(doc, "任务二：根据短文内容，判断句子正误，正确的写“T”，错误的写“F”。", size=SEC, bold=True, before=6, after=3, name="黑体")
    for i, t in enumerate(
        [
            "The sun shines and water can go up into the air.",
            "When water vapour cools, it forms nothing.",
            "Water is from the sea, rivers, and lakes.",
            "When it gets colder, water vapour can turn into rain.",
        ],
        1,
    ):
        P(doc, f"(  ) {i}. {t}", size=BODY, after=4, en=True)

    S(doc, "九、看图读句子，写出合适的单词补全句子。")
    add_pic(doc, CROPS / "sec9.jpg", 14.8)
    # 清晰文字题干（图中小字可能发虚）
    for i, line in enumerate(
        [
            f"It doesn't snow in summer. Because it's {blank(8)}. {blank(12)} becomes rain.",
            f"It doesn't rain in winter. Because it's {blank(8)}. {blank(12)} becomes snow.",
            f"Everything is {blank(8)}—water, {blank(8)}, trees and {blank(8)}.",
            f"I can {blank(6)} the green grass, {blank(6)} the flowers, {blank(6)} the wind and {blank(6)} the birds in the park.",
        ],
        1,
    ):
        P(doc, f"{i}. {line}", size=BODY, after=5, en=True)

    path = OUT / "U6_第六单元练习.docx"
    doc.save(path)
    shutil.copy(path, OUT / "U6_Unit6_Practice.docx")
    return path


def build_answers() -> Path:
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(1.4)
        s.bottom_margin = Cm(1.2)
        s.left_margin = Cm(1.6)
        s.right_margin = Cm(1.6)

    P(doc, "英语 · 四上 · 第六单元练习 · 参考答案", size=TITLE, bold=True, center=True, after=4, name="黑体")
    P(doc, "含完整英语听力原文 + 全部题目答案（听力据《四上听力材料》第六单元）", size=10, center=True, after=8)

    S(doc, "听力部分 · 原文与答案")
    P(doc, "一、听句子判断 T/F", size=STEM, bold=True, after=2)
    P(doc, "【Listening script】", size=10, bold=True, after=1)
    for i, t in enumerate(
        [
            "I see flowers around me. They are so beautiful.",
            "I milk the cows on the farm every day. It's interesting.",
            "Look! There is ice on the window. It's really cold.",
            "The elephants walk into the forest. They are huge.",
            "Plants can't live without water.",
            "I like to look at the stars at night. They shine brightly.",
            "It's 10 degrees below zero. It's very cold.",
            "It doesn't rain in winter. Because it's cold and the water becomes snow.",
            "Almost everything is nature—air, trees, lakes, animals... It's all around us.",
            "The sun has come out. Snow turns into water.",
        ],
        1,
    ):
        P(doc, f"{i}. {t}", size=BODY, after=1, en=True)
    P(doc, "【Answers】1T  2F  3F  4T  5T  6F  7F  8T  9T  10T", size=BODY, bold=True, after=4)

    P(doc, "二、听对话排序 A—E", size=STEM, bold=True, after=2)
    P(doc, "【Listening script】", size=10, bold=True, after=1)
    dialogues = [
        'Maomao: Mike, what is nature?\nMike: Let\'s find out on the Internet. Almost everything is nature—plants, animals, and the sun.\nMaomao: I see. Nature is all around us.',
        'Guoguo: Listen! "Ba..." Can you hear that?\nFriend: Yes. It\'s the sheep. They\'re calling you to feed them.\nGuoguo: I\'m coming.',
        "A: Look! It's snowing outside. I love snow.\nB: Me, too. Let's go out and have fun.",
        "A: Junjun has a high fever!\nB: Oh, it's too bad. Let's put an ice bag on his head. It will help cool his body.",
        "Son: Where do we go, Dad?\nDad: The world is so big. Let's start this trip from Xishuangbanna, Yunnan.\nSon: I'm excited about everything on the way.",
    ]
    for i, t in enumerate(dialogues, 1):
        P(doc, f"{i}.", size=10, bold=True, after=1)
        for line in t.split("\n"):
            P(doc, line, size=BODY, after=1, en=True)
    P(
        doc,
        "【Answers】纸面图序（左→右）：B（喂羊）  D（冰袋）  C（雪中玩耍相关图）  A（上网查自然）  E（旅行路线）",
        size=BODY,
        bold=True,
        after=4,
    )

    P(doc, "三、听对话选择", size=STEM, bold=True, after=2)
    P(doc, "【Listening script】", size=10, bold=True, after=1)
    mc = [
        "Boy: Mum, what is nature?\nMum: Almost everything is nature—plants, animals, air and the sun.\nBoy: Oh, I see. It's all around us.",
        "Girl: I'm on my uncle's farm. It's so much fun.\nBoy: What do you do there every day?\nGirl: I milk the cows, collect eggs, feed the pigs and eat fruit.\nBoy: Sounds great!",
        "A: It's so cold today. Look! There's ice on the window.\nB: Why does the water in the air turn into ice?\nA: When the water in the air meets the cold glass, it turns into ice.\nB: Oh, I understand.",
        "A: Dad, where do we start this trip?\nB: We start this trip from Xishuangbanna, Yunnan.\nA: Wow, I'm so excited!",
        "A: Let's make a magic windmill.\nB: Good idea! What do we need?\nA: We need two cards, some colour pencils and a straw.\nB: OK, let's get prepared.",
    ]
    for i, t in enumerate(mc, 1):
        P(doc, f"{i}.", size=10, bold=True, after=1)
        for line in t.split("\n"):
            P(doc, line, size=BODY, after=1, en=True)
    P(doc, "【Answers】1B  2C  3C  4B  5B", size=BODY, bold=True, after=4)

    P(doc, "四、听短文填空", size=STEM, bold=True, after=2)
    P(doc, "【Listening script】", size=10, bold=True, after=1)
    P(
        doc,
        "Water is very important for everything. And it has different forms in the world. "
        "Water vapour (水蒸气), rain, snow and ice, they are all different forms of water. "
        "When it's warm and hot, snow and ice can turn into water. Water can become water vapour. "
        "When it's cool and cold, water vapour becomes rain, and water can turn into ice. "
        "That's why it doesn't snow in summer or it doesn't rain in winter.",
        size=BODY,
        after=2,
        en=True,
    )
    P(
        doc,
        "【Answers】1 rain  2 snow  3 ice  4 warm and hot  5 turn into  6 cool and cold",
        size=BODY,
        bold=True,
        after=6,
    )

    S(doc, "笔试部分 · 答案")
    P(doc, "五、发音：1F  2T  3T  4F  5F  6T  7F  8T", size=BODY, after=3)
    P(doc, "六、补全短文：1C  2E  3A  4D  5B", size=BODY, after=3)
    P(doc, "七、选答语：1B  2D  3E  4C  5A", size=BODY, after=3)
    P(
        doc,
        "八·任务一：图序（左→右空格）D A B C（短文顺序：太阳→水汽上升→成云→下雨）",
        size=BODY,
        after=2,
    )
    P(doc, "八·任务二：1T  2F  3T  4T", size=BODY, after=3)
    P(
        doc,
        "九：1 hot/warm · Water vapour   2 cold · Water   "
        "3 nature · air · animals   4 see · smell · feel · hear",
        size=BODY,
        after=4,
    )

    path = OUT / "U6_第六单元练习_答案.docx"
    doc.save(path)
    shutil.copy(path, OUT / "U6_Unit6_Practice_Answers.docx")
    return path


def export_pdfs(paths: list[Path]) -> None:
    import win32com.client

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        for docx in paths:
            pdf = docx.with_suffix(".pdf")
            d = word.Documents.Open(str(docx.resolve()))
            d.SaveAs(str(pdf.resolve()), FileFormat=17)
            d.Close(False)
            print("pdf", pdf.name)
    finally:
        word.Quit()


def build_scan_pdf() -> Path | None:
    try:
        from PIL import Image
    except ImportError:
        return None
    pages = []
    for name in ["u6-1a_hq", "u6-1b_hq", "u6-2a_hq", "u6-2b_hq"]:
        p = CROPS / f"{name}.jpg"
        if p.exists():
            pages.append(Image.open(p).convert("RGB"))
    if not pages:
        return None
    out = OUT / "U6_Unit6_Practice_Scan.pdf"
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150)
    shutil.copy(out, OUT / "U6_第六单元练习_原卷扫描.pdf")
    print("scan pdf", out.name)
    return out


if __name__ == "__main__":
    paper = build_paper()
    ans = build_answers()
    print("docx", paper.name, ans.name)
    export_pdfs(
        [
            paper,
            OUT / "U6_Unit6_Practice.docx",
            ans,
            OUT / "U6_Unit6_Practice_Answers.docx",
        ]
    )
    shutil.copy(OUT / "U6_Unit6_Practice.pdf", OUT / "U6_第六单元练习.pdf")
    shutil.copy(OUT / "U6_Unit6_Practice_Answers.pdf", OUT / "U6_第六单元练习_答案.pdf")
    try:
        build_scan_pdf()
    except OSError as e:
        print("scan pdf skipped:", e)
    import subprocess
    import sys

    qa = subprocess.run(
        [sys.executable, str(ROOT / "_qa_paper_crops.py"), "u6"],
        cwd=str(ROOT),
    )
    if qa.returncode:
        raise SystemExit("QA failed — fix crops/pagination before publishing")
    print("OK")
