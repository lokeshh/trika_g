#!/usr/bin/env python3
"""
Extract and clean Chapter 2.3 (Kriyadhikara, Trtiya Ahnika — Manatatphalameyanirupana)
of Isvarapratyabhijnavimarsini with Bhaskari tika from bhaskari-dev.txt (lines 16055-19060).

Reuses the Devanagari cleanup and formatting helpers from extract_ahnika1.py.
Leaves bhaskari-dev.txt completely untouched.
"""

import json
import re
from pathlib import Path

from extract_ahnika1 import clean_text, join_lines

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "bhaskari-dev.txt"
OUT_AHNIKA = ROOT / "data" / "ipk-vimarsini" / "2-3.json"
OUT_CATALOG = ROOT / "data" / "catalog.json"

# Extra OCR / typo fixes specific to Chapter 2.3
EXTRA_FIXES = [
    ("वक्त्रावलोकीनि", "वक्त्रावलोकीनि"),
    ("प्रमाणान्यपि", "प्रमाणान्यपि"),
    ("नन्वेम् इति", "नन्वेवम् इति"),
    ("एवम् - वतरणिकां", "एवमवतरणिकां"),
    ("एवमवतरिणकां", "एवमवतरणिकां"),
    ("इयत्तावहिः", "इयत्तावधिः"),
    ("ऐक्यघीः", "ऐक्यधीः"),
    ("वहुतरतरङ्गारंभार्थक्रियाकारीणि", "बहुतरतरङ्गारम्भार्थक्रियाकारीणि"),
    ("संमूर्छितात्मानों", "संमूर्छितात्मानो"),
    ("असत्कल्पनिवारकः", "असत्कल्पतानिवारकः"),
    ("कुर्वंतः", "कुर्वन्तः"),
    ("स एवाअर्थः", "स एवार्थः"),
    ("इत्यत् आह", "इत्यत आह"),
    ("इत्यपेक्षयामाह", "इत्यपेक्षायामाह"),
    ("किमर्श-मात्रसाध्यत्वात्", "विमर्शमात्रसाध्यत्वात्"),
    ("एह अनुवृत्तं", "इह अनुवृत्तं"),
    ("असो - प्रमा", "असौ — प्रमा"),
    ("मायाशक्तिवलान्मूढतैव", "मायाशक्तिबलान्मूढतैव"),
    ("तत्रेश्वरशक्तिवलान्मूढतैव", "तत्रेश्वरशक्तिबलान्मूढतैव"),
    ("भग्यन्तरेण", "भङ्ग्यन्तरेण"),
    ("अध्वा", "अध्वा"),
    ("द्विर्", "द्विर्"),
    ("तत्संबन्धिनः", "तत्संबन्धिनः"),
    ("सर्वंप्रमातृसाधारणम्", "सर्वप्रमातृसाधारणम्"),
    ("प्रमाणादेकतो", "प्रमाणादेकतो"),
    ("तत्राविशिष्टे वह्न्यादौ कार्यकारणतोष्णता - - तत्तच्छब्दार्थताद्यात्मा", "तत्राविशिष्टे वह्न्यादौ कार्यकारणतोष्णता-\nतत्तच्छब्दार्थताद्यात्मा"),
    ("विशिष्टे वह्न्यादौ", "विशिष्टे वह्न्यादौ"),
    ("तथाहि - -", "तथाहि —"),
    ("अवभासते", "अवभासते"),
    ("अवष्टंमेन", "अवष्टंभेन"),
    ("संबन्धपुरस्सरम्", "संबन्धपुरस्सरम्"),
    ("संवेदंन-रूपं", "संवेदनरूपं"),
    ("सङ्कोच", "सङ्कोच"),
    ("अभ्युज्झत्येव", "अभ्युज्झत्येव"),
    ("आरब्दं", "आरब्धं"),
    ("अवययवं", "अवयवं"),
    ("शहित", "संहित"),
    ("अध्यात्मशात्रषु", "अध्यात्मशास्त्रेषु"),
    ("चोद्यचञ्चुभावः", "चोद्यचञ्चुभावः"),
    ("चोद्यचुञ्चुभावो", "चोद्यचञ्चुभावो"),
    ("वाह्यान्तरतया", "बाह्यान्तरतया"),
    ("वाह्योन्मुखतया", "बाह्योन्मुखतया"),
    ("प्रवर्त्यते", "प्रवर्त्यते"),
    ("द्विचन्द्रेऽपि", "द्विचन्द्रेऽपि"),
    ("स्वालक्षण्ये", "स्वलक्षण्ये"),
    ("वहिः", "बहिः"),
    ("पृथुबुध्नोदराकारता", "पृथुबुध्नोदराकारता"),
    ("सौगतेनापि", "सौगतेनापि"),
    ("अस्मादृक्प्राच्यपशुदशा", "अस्मादृक्प्राच्यपशुदशा"),
    ("अभिमान", "अभिमान"),
    ("यथोक्तम् |", "यथोक्तम् ।"),
    ("निवृत्ता भ्रान्तिसंकथाः", "निवृत्ता भ्रान्तिसंकथाः"),
    ("उपाय", "उपाय"),
    ("प्रयोगित्वेन", "प्रयोगित्वेन"),
    ("उपयोगित्वन", "उपयोगित्वेन"),
    ("तत्रव तर्हि", "तत्रैव तर्हि"),
    ("नित्यद्रव्याणां", "नित्यद्रव्याणां"),
    ("शोमेत", "शोभेत"),
    ("मंगलवाचकं परतत्त्वसूचन - परञ्च", "मङ्गलवाचकं परतत्त्वसूचनपरञ्च"),
    (".....ऽर्थित्वे", "..... अर्थित्वे"),
    ("वस्तुनो-ऽन्याननुयाय", "वस्तुनोऽन्याननुयाय"),
    ("श्रीभास्करकण्ठविरचितायामीश्वरप्रत्यभिज्ञासूत्रविमर्शिनी- टीकायां", "श्रीभास्करकण्ठविरचितायामीश्वरप्रत्यभिज्ञासूत्रविमर्शिनीटीकायां"),
    ("इदम् - ", "इदम् — "),
    (" - - ", " — "),
]


def clean23(text: str) -> str:
    t = clean_text(text)
    for old, new in EXTRA_FIXES:
        if old in t:
            t = t.replace(old, new)
    # Clean stray K.S.S. dot variants and leading/trailing dashes
    t = t.replace("K. ष्. ष्.", "K.S.S.").replace("K.ष्.ष्.", "K.S.S.")
    t = re.sub(r"^-\s+", "", t)
    t = re.sub(r"\s+-+$", "", t)
    t = re.sub(r"\s+—\s+—\s+", " — ", t)
    t = re.sub(r" +", " ", t)
    return t.strip()


def load_paragraphs():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    paras = []
    cur = []
    s_ln = p_ln = None
    for ln in range(16055, 19062):
        s = lines[ln - 1].strip()
        if s:
            if not cur:
                s_ln = ln
            cur.append(s)
        else:
            if cur:
                paras.append((s_ln, p_ln, join_lines(cur)))
                cur = []
        p_ln = ln
    if cur:
        paras.append((s_ln, p_ln, join_lines(cur)))
    return paras


def finalize_blocks(blocks):
    merged = []
    for item in blocks:
        tp = item["type"]
        if tp == "verse":
            txt = "\n".join(clean23(ln) for ln in item["text"].split("\n"))
        else:
            txt = clean23(item["text"])
        if not txt:
            continue
        if (
            tp == "prose"
            and merged
            and merged[-1]["type"] == "prose"
            and not item.get("new_para", False)
            and not re.search(r"[।॥]\s*$", merged[-1]["text"])
        ):
            merged[-1]["text"] = merged[-1]["text"].rstrip() + " " + txt.lstrip()
        else:
            merged.append({"type": tp, "text": txt})
    return merged


def build_section_blocks(P, indices, v_prose, v_verses, b_verses, skip=set(), force_new_para=set()):
    """Split a paragraph index range cleanly into (vimarsini_blocks, bhaskari_blocks)."""
    vim, bha = [], []
    for i in indices:
        if i in skip:
            continue
        raw = P(i).strip()
        if raw in ("अत्र टीका -", "अत्र टीका  -", "अत्र टीका :-", "अत्र टीका —", "भास्करी", "_______"):
            continue
        np = i in force_new_para
        if i in v_verses:
            vim.append({"type": "verse", "text": raw})
        elif i in v_prose:
            vim.append({"type": "prose", "text": raw, "new_para": np})
        elif i in b_verses:
            bha.append({"type": "verse", "text": raw})
        else:
            bha.append({"type": "prose", "text": raw, "new_para": np})
    return vim, bha


def build():
    paras = load_paragraphs()
    print(f"Loaded {len(paras)} paragraphs from Chapter 2.3 (expected 319).")

    def P(idx):
        return paras[idx][2]

    # ------------------------------------------------------------------
    # Section 0: Mangala (P000..P024)
    # ------------------------------------------------------------------
    mangala_v = [
        {"type": "verse", "text": "प्रमाणानि प्रमावेशे स्वबलाक्रमणक्रमात् ।\nयस्य वक्त्रावलोकीनि प्रमेये तं स्तुमः शिवम् ॥ १ ॥"},
        {"type": "prose", "text": P(10), "new_para": True},
        {"type": "prose", "text": P(17)},
        {"type": "verse", "text": P(18)},
        {"type": "prose", "text": P(19)},
        {"type": "verse", "text": P(20)},
        {"type": "prose", "text": P(21)},
    ]
    mangala_b = [
        {"type": "subheading", "text": "आह्निकमङ्गलपद्यम् (भास्करकण्ठकृतम्)"},
        {"type": "verse", "text": "स्वबलाक्रमणद्वारा यस्यावष्टंभमीहते ।\nप्रमाणनिचयः स्प्रष्टुं प्रमां तं संस्तुमः शिवम् ॥"},
        {"type": "subheading", "text": "विमर्शिनीमङ्गलश्लोकव्याख्या"},
        {"type": "prose", "text": P(5), "new_para": True},
        {"type": "verse", "text": P(6)},
        {"type": "prose", "text": P(7)},
        {"type": "verse", "text": P(8)},
        {"type": "prose", "text": P(9)},
        {"type": "prose", "text": P(11)},
        {"type": "verse", "text": P(12)},
        {"type": "prose", "text": P(13)},
        {"type": "prose", "text": P(14), "new_para": True},
        {"type": "prose", "text": P(16)},
        {"type": "prose", "text": P(23)},
    ]

    # ------------------------------------------------------------------
    # Section 1: 2.3.1-2 (P022, P024..P102)
    # ------------------------------------------------------------------
    v_1_2_av = [{"type": "prose", "text": P(22), "new_para": True}]
    b_1_2_av = [{"type": "prose", "text": P(24), "new_para": True}]
    v_1_2_p = {
        26, 30, 32, 34, 36, 39, 42, 44, 46, 48, 50, 52, 56, 58, 60, 62, 64,
        72, 76, 78, 80, 84, 88, 90, 92, 93, 97, 100, 101,
    }
    v_1_2_v = {45, 49, 59}
    b_1_2_v = {54, 66, 68, 70, 74, 82, 86, 95, 99}
    # Note: P027 is Bhaskari bridging into karika 1-2; P041 is Bhaskari bridging into karika 2
    # P102 ends Bhaskari's comment on 2.3.2
    v_1_2_body, b_1_2_body = build_section_blocks(
        P, range(26, 103), v_1_2_p, v_1_2_v, b_1_2_v,
        force_new_para={42, 56, 76, 78, 88},
    )

    # ------------------------------------------------------------------
    # Section 2: 2.3.3 (P103..P113, P116)
    # Note: P114-P117 belong to 2.3.4-5 avataranika!
    # ------------------------------------------------------------------
    v_3_av = [{"type": "prose", "text": P(103), "new_para": True}]
    b_3_av = [
        {"type": "prose", "text": P(106), "new_para": True},
        {"type": "prose", "text": P(108)},
    ]
    v_3_body, b_3_body = build_section_blocks(
        P, [105, 110, 111, 112, 113, 116],
        v_prose={105, 111, 113}, v_verses=set(), b_verses=set(),
    )

    # ------------------------------------------------------------------
    # Section 3: 2.3.4-5 (P114, P117, P119..P132)
    # ------------------------------------------------------------------
    v_4_5_av = [{"type": "prose", "text": P(114), "new_para": True}]
    b_4_5_av = [{"type": "prose", "text": P(117), "new_para": True}]
    v_4_5_body, b_4_5_body = build_section_blocks(
        P, range(119, 133),
        v_prose={119, 123, 125, 127, 129, 131},
        v_verses={120}, b_verses=set(),
    )

    # ------------------------------------------------------------------
    # Section 4: 2.3.6 (P133..P145, P147)
    # ------------------------------------------------------------------
    v_6_av = [{"type": "prose", "text": P(133), "new_para": True}]
    b_6_av = [{"type": "prose", "text": P(136), "new_para": True}]
    v_6_body, b_6_body = build_section_blocks(
        P, [135, 137, 138, 139, 140, 141, 142, 143, 144, 145],
        v_prose={135, 139, 141, 143, 145}, v_verses=set(), b_verses=set(),
    )
    # P147 starts with Bhaskari closing 2.3.6 and ends with avataranika-tika for 2.3.7!
    p147_full = P(147)
    p147_split = "अथ सप्तमस्य श्लोकस्यावतरणिकां करोति"
    if p147_split in p147_full:
        p147_6, p147_7 = p147_full.split(p147_split, 1)
        b_6_body.append({"type": "prose", "text": p147_6})
        b_7_av_first = p147_split + p147_7
    else:
        b_6_body.append({"type": "prose", "text": p147_full})
        b_7_av_first = ""

    # ------------------------------------------------------------------
    # Section 5: 2.3.7 (P146's preceding avataranika inside P145 tail!)
    # ------------------------------------------------------------------
    p145_full = P(145)
    p145_split = "ननु एकेनैव अर्थक्रिया"
    if p145_split in p145_full:
        p145_6, p145_7 = p145_full.split(p145_split, 1)
        # Replace last v_6_body entry with trimmed 2.3.6 ending
        v_6_body[-1] = {"type": "prose", "text": p145_6}
        v_7_av = [{"type": "prose", "text": p145_split + p145_7, "new_para": True}]
    else:
        v_7_av = []
    b_7_av = []
    if b_7_av_first:
        b_7_av.append({"type": "prose", "text": b_7_av_first, "new_para": True})
    b_7_av.append({"type": "prose", "text": P(149)})
    v_7_body, b_7_body = build_section_blocks(
        P, [150, 151, 152, 153, 154],
        v_prose={150, 153}, v_verses=set(), b_verses=set(),
    )

    # ------------------------------------------------------------------
    # Section 6: 2.3.8 (P154 tail -> P156, P158..P168)
    # ------------------------------------------------------------------
    p153_full = P(153)
    p153_split = "नन्वेवं प्रत्याभासं"
    if p153_split in p153_full:
        p153_7, p153_8 = p153_full.split(p153_split, 1)
        v_7_body[-1] = {"type": "prose", "text": p153_7}
        v_8_av = [{"type": "prose", "text": p153_split + p153_8, "new_para": True}]
    else:
        v_8_av = []
    p154_full = P(154)
    p154_split = "अथाष्टमस्य श्लोकस्यावतरणिकां करोति"
    if p154_split in p154_full:
        p154_7, p154_8 = p154_full.split(p154_split, 1)
        b_7_body[-1] = {"type": "prose", "text": p154_7}
        b_8_av = [{"type": "prose", "text": p154_split + p154_8, "new_para": True}, {"type": "prose", "text": P(156)}]
    else:
        b_8_av = [{"type": "prose", "text": P(156), "new_para": True}]

    v_8_body, b_8_body = build_section_blocks(
        P, range(158, 169),
        v_prose={158, 161, 163, 165}, v_verses=set(), b_verses=set(),
        skip={167}, # P167 is avataranika for 2.3.9
    )

    # ------------------------------------------------------------------
    # Section 7: 2.3.9 (P169..P185)
    # ------------------------------------------------------------------
    v_9_av = [{"type": "prose", "text": P(167).split("एवं भावस्वभावव्यवस्थापनं", 1)[1] if "एवं भावस्वभावव्यवस्थापनं" in P(167) else "", "new_para": True}]
    if v_9_av[0]["text"]:
        v_9_av[0]["text"] = "एवं भावस्वभावव्यवस्थापनं" + v_9_av[0]["text"]
    else:
        v_9_av = []
    b_9_av = [
        {"type": "prose", "text": P(169), "new_para": True},
        {"type": "prose", "text": P(171)},
    ]
    v_9_body, b_9_body = build_section_blocks(
        P, range(174, 186),
        v_prose={174, 178, 180, 182, 184},
        v_verses={183}, b_verses=set(),
        skip={183}, # merged into main karika verse text
    )

    # ------------------------------------------------------------------
    # Section 8: 2.3.10-11 (P184 tail, P185..P199)
    # ------------------------------------------------------------------
    v_10_11_av = []
    if "एवं विमर्शबलादेव" in P(184):
        p184_9, p184_10 = P(184).split("एवं विमर्शबलादेव", 1)
        v_9_body[-1] = {"type": "prose", "text": p184_9}
        v_10_11_av = [{"type": "prose", "text": "एवं विमर्शबलादेव" + p184_10, "new_para": True}]
    b_10_11_av = []
    if "अथ दशमस्यैकादशस्य" in P(185):
        p185_9, p185_10 = P(185).split("अथ दशमस्यैकादशस्य", 1)
        b_9_body[-1] = {"type": "prose", "text": p185_9}
        b_10_11_av = [{"type": "prose", "text": "अथ दशमस्यैकादशस्य" + p185_10, "new_para": True}, {"type": "prose", "text": P(187)}]
    else:
        b_10_11_av = [{"type": "prose", "text": P(187), "new_para": True}]

    v_10_11_body, b_10_11_body = build_section_blocks(
        P, range(190, 200),
        v_prose={190, 194, 197}, v_verses=set(), b_verses=set(),
        skip={198}, # P198 is avataranika for 2.3.12!
    )

    # ------------------------------------------------------------------
    # Section 9: 2.3.12 (P198, P200..P208)
    # ------------------------------------------------------------------
    v_12_av = [{"type": "prose", "text": P(198), "new_para": True}]
    b_12_av = [
        {"type": "prose", "text": P(200), "new_para": True},
        {"type": "prose", "text": P(202)},
    ]
    v_12_body, b_12_body = build_section_blocks(
        P, range(204, 209),
        v_prose={204}, v_verses=set(), b_verses={207},
    )

    # ------------------------------------------------------------------
    # Section 10: 2.3.13 (P209..P238)
    # ------------------------------------------------------------------
    v_13_av = [{"type": "prose", "text": P(209), "new_para": True}]
    b_13_av = [
        {"type": "prose", "text": P(212), "new_para": True},
        {"type": "prose", "text": P(214)},
    ]
    v_13_p = {211, 217, 219, 221, 226, 230, 232, 235, 237}
    v_13_v = {223}
    b_13_v = {228}
    v_13_body, b_13_body = build_section_blocks(P, range(211, 239), v_13_p, v_13_v, b_13_v, skip={212, 213, 214})

    # ------------------------------------------------------------------
    # Section 11: 2.3.14 (P239..P254, P258)
    # ------------------------------------------------------------------
    v_14_av = [{"type": "prose", "text": P(239), "new_para": True}]
    b_14_av = [{"type": "prose", "text": P(242), "new_para": True}]
    v_14_p = {241, 245, 248, 250, 254}
    v_14_v = {246}
    b_14_v = {252}
    v_14_body, b_14_body = build_section_blocks(
        P, list(range(241, 255)) + [258],
        v_14_p, v_14_v, b_14_v, skip={242, 243},
    )

    # ------------------------------------------------------------------
    # Section 12: 2.3.15-16 (P255..P256, P259..P279)
    # ------------------------------------------------------------------
    v_15_16_av = [{"type": "prose", "text": P(255) + " " + P(256), "new_para": True}]
    b_15_16_av = [
        {"type": "prose", "text": P(259), "new_para": True},
        {"type": "prose", "text": P(261)},
    ]
    v_15_16_p = {263, 266, 268, 273, 275}
    v_15_16_v = {276, 277}
    b_15_16_v = {270}
    v_15_16_body, b_15_16_body = build_section_blocks(
        P, range(263, 280),
        v_15_16_p, v_15_16_v, b_15_16_v, skip={278}, # P278 is 2.3.17 avataranika!
    )

    # ------------------------------------------------------------------
    # Section 13: 2.3.17 (P278, P280..P317)
    # ------------------------------------------------------------------
    v_17_av = [{"type": "prose", "text": P(278) + " " + P(283), "new_para": True}]
    b_17_av = [
        {"type": "prose", "text": P(280), "new_para": True},
        {"type": "prose", "text": P(282)},
        {"type": "prose", "text": P(284)},
    ]
    v_17_p = {286, 292, 294, 296, 298, 300, 302, 305, 308, 311, 313}
    v_17_v = {293, 307}
    b_17_v = {290, 304, 309}
    v_17_body, b_17_body = build_section_blocks(
        P, range(286, 318),
        v_17_p, v_17_v, b_17_v, skip={314, 316, 317},
        force_new_para={313},
    )
    v_17_body.append({"type": "colophon", "text": P(314)})
    b_17_body.append({"type": "colophon", "text": P(316)})

    sections = [
        {
            "id": "mangala",
            "number": "मङ्गलाचरणम्",
            "localNumber": "विमर्शिनी",
            "title": "तृतीयाह्निकमङ्गलम्",
            "subtitle": "मानतत्फलमेयनिरूपणप्रारम्भः",
            "kind": "mangala",
            "avataranika": [],
            "avataranikaTika": [],
            "verses": [],
            "vimarsini": finalize_blocks(mangala_v),
            "bhaskari": finalize_blocks(mangala_b),
        },
        {
            "id": "2-3-1-2",
            "number": "२.३.१–२",
            "localNumber": "सूत्रे १–२",
            "title": "प्रमाण-प्रमा-लक्षणम्",
            "subtitle": "स्वभासोऽभिनवोदयः · अबाधिता मितिः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_1_2_av),
            "avataranikaTika": finalize_blocks(b_1_2_av),
            "verses": [
                "इदमेतादृगित्येवं यद्वशाद्व्यवतिष्ठते ।\nवस्तु प्रमाणं तत्सोऽपि स्वभासोऽभिनवोदयः ॥ १ ॥",
                "सोऽन्तस्तथाविमर्शात्मा देशकालाद्यभेदिनि ।\nएकाभिधानविषये मितिर्वस्तुन्यबाधिता ॥ २ ॥",
            ],
            "vimarsini": finalize_blocks(v_1_2_body),
            "bhaskari": finalize_blocks(b_1_2_body),
        },
        {
            "id": "2-3-3",
            "number": "२.३.३",
            "localNumber": "सूत्रम् ३",
            "title": "आभासभेदस्य कारणम्",
            "subtitle": "रुचि-अर्थित्व-व्युत्पत्तिभेदेन विभाजनम्",
            "kind": "karika",
            "avataranika": finalize_blocks(v_3_av),
            "avataranikaTika": finalize_blocks(b_3_av),
            "verses": [
                "यथारुचि यथार्थित्वं यथाव्युत्पत्ति भिद्यते ।\nआभासोऽप्यर्थ एकस्मिन्ननुसन्धानसाधिते ॥ ३ ॥"
            ],
            "vimarsini": finalize_blocks(v_3_body),
            "bhaskari": finalize_blocks(b_3_body),
        },
        {
            "id": "2-3-4-5",
            "number": "२.३.४–५",
            "localNumber": "सूत्रे ४–५",
            "title": "आभासभेदोदाहरणानि",
            "subtitle": "प्रसिद्धतर-प्रसिद्ध-अप्रसिद्धदृष्टान्ताः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_4_5_av),
            "avataranikaTika": finalize_blocks(b_4_5_av),
            "verses": [
                "दीर्घवृत्तोर्ध्वपुरुषधूमचान्दनतादिभिः ।\nयथाभासा विभिद्यन्ते देशकालविभेदिनः ॥ ४ ॥",
                "तथैव सद्घटद्रव्यकाञ्चनोज्ज्वलतादयः ।\nआभासभेदा भिन्नार्थकारिणस्ते पदं ध्वनेः ॥ ५ ॥",
            ],
            "vimarsini": finalize_blocks(v_4_5_body),
            "bhaskari": finalize_blocks(b_4_5_body),
        },
        {
            "id": "2-3-6",
            "number": "२.३.६",
            "localNumber": "सूत्रम् ६",
            "title": "सामानाधिकरण्येनैक्यम्",
            "subtitle": "समुदित-नियत-अर्थक्रियाविभागः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_6_av),
            "avataranikaTika": finalize_blocks(b_6_av),
            "verses": [
                "आभासभेदाद्वस्तूनां नियतार्थक्रिया पुनः ।\nसामानाधिकरण्येन प्रतिभासादभेदिनाम् ॥ ६ ॥"
            ],
            "vimarsini": finalize_blocks(v_6_body),
            "bhaskari": finalize_blocks(b_6_body),
        },
        {
            "id": "2-3-7",
            "number": "२.३.७",
            "localNumber": "सूत्रम् ७",
            "title": "अविरुद्धावभाससम्मेलनम्",
            "subtitle": "दीपप्रकाश-नदीसागरदृष्टान्तौ",
            "kind": "karika",
            "avataranika": finalize_blocks(v_7_av),
            "avataranikaTika": finalize_blocks(b_7_av),
            "verses": [
                "पृथग्दीपप्रकाशानां स्रोतसां सागरे यथा ।\nअविरुद्धावभासानामेककार्या तथैक्यधीः ॥ ७ ॥"
            ],
            "vimarsini": finalize_blocks(v_7_body),
            "bhaskari": finalize_blocks(b_7_body),
        },
        {
            "id": "2-3-8",
            "number": "२.३.८",
            "localNumber": "सूत्रम् ८",
            "title": "एकप्रमाणात् भावस्वभावसिद्धिः",
            "subtitle": "कार्यकारणतोष्णताशब्दाभिधेयता",
            "kind": "karika",
            "avataranika": finalize_blocks(v_8_av),
            "avataranikaTika": finalize_blocks(b_8_av),
            "verses": [
                "तत्राविशिष्टे वह्न्यादौ कार्यकारणतोष्णता-\nतत्तच्छब्दार्थताद्यात्मा प्रमाणादेकतो मतः ॥ ८ ॥"
            ],
            "vimarsini": finalize_blocks(v_8_body),
            "bhaskari": finalize_blocks(b_8_body),
        },
        {
            "id": "2-3-9",
            "number": "२.३.९",
            "localNumber": "सूत्रम् ९",
            "title": "प्रवृत्तिहेतुः प्रमाणसमूहः",
            "subtitle": "प्रत्यक्षानुमानाभ्यां तात्कालिकी प्रवृत्तिः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_9_av),
            "avataranikaTika": finalize_blocks(b_9_av),
            "verses": [
                "सा तु देशादिकाध्यक्षान्तरभिन्ने स्वलक्षणे ।\nतात्कालिकी प्रवृत्तिः स्यादर्थिनोऽप्यनुमानतः ॥ ९ ॥"
            ],
            "vimarsini": finalize_blocks(v_9_body),
            "bhaskari": finalize_blocks(b_9_body),
        },
        {
            "id": "2-3-10-11",
            "number": "२.३.१०–११",
            "localNumber": "सूत्रे १०–११",
            "title": "एकप्रत्यवमर्शादेकत्वम्",
            "subtitle": "दूरादूर-परोक्षाध्यक्ष-बाह्यान्तरभेदेऽपि ऐक्यम्",
            "kind": "karika",
            "avataranika": finalize_blocks(v_10_11_av),
            "avataranikaTika": finalize_blocks(b_10_11_av),
            "verses": [
                "दूरान्तिकतयार्थानां परोक्षाध्यक्षतात्मना ।\nबाह्यान्तरतया दोषैर्व्यञ्जकस्यान्यथापि वा ॥ १० ॥",
                "भिन्नावभासच्छायानामपि मुख्यावभासतः ।\nएकप्रत्यवमर्शाख्यादेकत्वमनिवारितम् ॥ ११ ॥",
            ],
            "vimarsini": finalize_blocks(v_10_11_body),
            "bhaskari": finalize_blocks(b_10_11_body),
        },
        {
            "id": "2-3-12",
            "number": "२.३.१२",
            "localNumber": "सूत्रम् १२",
            "title": "ईश्वरेच्छानियता अर्थक्रिया",
            "subtitle": "अर्थक्रियायाः स्वाभाविकत्वनिरासः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_12_av),
            "avataranikaTika": finalize_blocks(b_12_av),
            "verses": [
                "अर्थक्रियापि सहजा नार्थानामीश्वरेच्छया ।\nनियता सा हि तेनास्या नाक्रियातोऽन्यता भवेत् ॥ १२ ॥"
            ],
            "vimarsini": finalize_blocks(v_12_body),
            "bhaskari": finalize_blocks(b_12_body),
        },
        {
            "id": "2-3-13",
            "number": "२.३.१३",
            "localNumber": "सूत्रम् १३",
            "title": "भ्रान्ति-बाध-निरूपणम्",
            "subtitle": "अपूर्णख्यातिवादः — शुक्तिरजत-द्विचन्द्रौ",
            "kind": "karika",
            "avataranika": finalize_blocks(v_13_av),
            "avataranikaTika": finalize_blocks(b_13_av),
            "verses": [
                "रजतैकविमर्शेऽपि शुक्तौ न रजतस्थितिः ।\nउपाधिदेशासंवादाद् द्विचन्द्रेऽपि नभोऽन्यथा ॥ १३ ॥"
            ],
            "vimarsini": finalize_blocks(v_13_body),
            "bhaskari": finalize_blocks(b_13_body),
        },
        {
            "id": "2-3-14",
            "number": "२.३.१४",
            "localNumber": "सूत्रम् १४",
            "title": "भेदाभेदस्य एकप्रमातृविश्रान्तिः",
            "subtitle": "प्रमेयतत्त्वस्य समन्वयः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_14_av),
            "avataranikaTika": finalize_blocks(b_14_av),
            "verses": [
                "गुणैः शब्दादिभिर्भेदो जात्यादिभिरभिन्नता ।\nभावनामित्थमेकत्र प्रमातर्युपपद्यते ॥ १४ ॥"
            ],
            "vimarsini": finalize_blocks(v_14_body),
            "bhaskari": finalize_blocks(b_14_body),
        },
        {
            "id": "2-3-15-16",
            "number": "२.३.१५–१६",
            "localNumber": "सूत्रे १५–१६",
            "title": "परमार्थसतीश्वरे प्रमाणानुपयोगः",
            "subtitle": "पुराणप्रमातरि नवाभासस्य अनवकाशः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_15_16_av),
            "avataranikaTika": finalize_blocks(b_15_16_av),
            "verses": [
                "विश्ववैचित्र्यचित्रस्य समभित्तितलोपमे ।\nविरुद्धाभावसंस्पर्शे परमार्थसतीश्वरे ॥ १५ ॥",
                "प्रमातरि पुराणे तु सर्वदा भातविग्रहे ।\nकिं प्रमाणं नवाभासः सर्वप्रमितिभागिनि ॥ १६ ॥",
            ],
            "vimarsini": finalize_blocks(v_15_16_body),
            "bhaskari": finalize_blocks(b_15_16_body),
        },
        {
            "id": "2-3-17",
            "number": "२.३.१७",
            "localNumber": "सूत्रम् १७",
            "title": "शक्तिप्रकाशेन ईशादिव्यवहारप्रवर्तनम्",
            "subtitle": "तृतीयाह्निकोपसंहारः",
            "kind": "karika",
            "avataranika": finalize_blocks(v_17_av),
            "avataranikaTika": finalize_blocks(b_17_av),
            "verses": [
                "अप्रवर्तितपूर्वोऽत्र केवलं मूढतावशात् ।\nशक्तिप्रकाशेनेशादिव्यवहारः प्रवर्त्यते ॥ १७ ॥"
            ],
            "vimarsini": finalize_blocks(v_17_body),
            "bhaskari": finalize_blocks(b_17_body),
        },
    ]

    chapter_data = {
        "granthaId": "ipk-vimarsini",
        "granthaTitle": "ईश्वरप्रत्यभिज्ञाविमर्शिनी",
        "granthaTitleIast": "Īśvarapratyabhijñāvimarśinī",
        "adhikaraId": "kriyadhikara",
        "adhikaraTitle": "क्रियाधिकारः",
        "adhikaraNumber": "२",
        "ahnikaId": "2-3",
        "ahnikaNumber": "३",
        "ahnikaTitle": "तृतीयमाह्निकम् — मानतत्फलमेयनिरूपणम्",
        "ahnikaTitleIast": "Tṛtīyam Āhnikam (Māna-tatphala-meya-nirūpaṇam)",
        "colophonLine": "॥ इति तृतीयमाह्निकं समाप्तम् ॥",
        "karikaCount": 17,
        "authors": {
            "mula": "श्रीमदुत्पलदेवः",
            "vimarsini": "श्रीमदाचार्याभिनवगुप्तः",
            "tika": "श्रीभास्करकण्ठः",
        },
        "source": {
            "archive": "Muktabodha Indological Research Institute (M00019)",
            "edition": "Bhāskarī, ed. K. C. Pandey, Princess of Wales Sarasvati Bhavana Text Series No. 70, Allahabad, 1938 (with KSTS Vols. 22 & 33)",
            "editorialNotes": [
                "Extracted from bhaskari-dev.txt lines 16055–19060 (Kriyādhikāra, 3rd Āhnika — Māna-tatphala-meya-nirūpaṇam). Unlike Jñānādhikāra 1.1, this section contains no erroneously spliced duplicate passages.",
                "Vimarśinī and Bhāskarī, which alternated at page breaks in the printed source, have been separated into continuous streams aligned with each kārikā, with avataraṇikās and avataraṇikāṭīkās placed before their respective verses.",
                "Note on 2.3.9: the concluding half-śloka fragment (‘अप्यनुमानतः’) appears separately in the source after the commentary on the first three pādas; it has been restored to complete the kārikā display.",
                "Muktabodha ASCII→Devanagari footnote artifacts (e.g. K.S.S.), punctuation (danda, double danda, quotation marks), broken line-wrap hyphens, and clear OCR typos have been normalized while preserving bracketed variant readings."
            ],
        },
        "sections": sections,
    }

    # Preserve any embedded translations already saved in OUT_AHNIKA
    if OUT_AHNIKA.exists():
        prev = json.loads(OUT_AHNIKA.read_text(encoding="utf-8"))
        if prev.get("translationNotes"):
            chapter_data["translationNotes"] = prev["translationNotes"]
        prev_tr = {
            s["id"]: s["translations"]
            for s in prev.get("sections", [])
            if s.get("translations")
        }
        for s in chapter_data["sections"]:
            if s["id"] in prev_tr:
                s["translations"] = prev_tr[s["id"]]

    OUT_AHNIKA.write_text(json.dumps(chapter_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # Register Kriyadhikara 2.3 inside catalog.json (idempotent)
    catalog = json.loads(OUT_CATALOG.read_text(encoding="utf-8"))
    ipk = next(g for g in catalog["granthas"] if g["id"] == "ipk-vimarsini")
    kriya = next((a for a in ipk["adhikaras"] if a["id"] == "kriyadhikara"), None)
    entry = {
        "id": "2-3",
        "number": "३",
        "title": "तृतीयमाह्निकम् (मानतत्फलमेयनिरूपणम्)",
        "titleIast": "Tṛtīyam Āhnikam",
        "karikaCount": 17,
        "dataFile": "data/ipk-vimarsini/2-3.json",
        "status": "published",
    }
    if kriya is None:
        ipk["adhikaras"].append({
            "id": "kriyadhikara",
            "number": "२",
            "title": "क्रियाधिकारः",
            "titleIast": "Kriyādhikāra",
            "ahnikas": [entry],
        })
    else:
        existing = [a for a in kriya["ahnikas"] if a["id"] != "2-3"]
        existing.append(entry)
        kriya["ahnikas"] = existing
    OUT_CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wrote {OUT_AHNIKA}")
    print(f"Updated {OUT_CATALOG}")
    for s in sections:
        print(
            f"  {s['id']:12s} | k={len(s['verses'])} | av={len(s['avataranika']):2d} "
            f"| avT={len(s['avataranikaTika']):2d} | vim={len(s['vimarsini']):2d} | bha={len(s['bhaskari']):2d}"
        )


if __name__ == "__main__":
    build()
