#!/usr/bin/env python3
"""
Extract and clean the First Ahnika (Jnanadhikara, Prathama Ahnika — Upodghata)
of Isvarapratyabhijnavimarsini with Bhaskari tika from bhaskari-dev.txt.

Key editorial fixes performed:
1. Removes 5 duplicated Kriyadhikara 2.3.3-2.3.8 blocks erroneously spliced
   into Jnanadhikara 1.1 in the Muktabodha e-text (lines 558-680, 764-893,
   1100-1214, 1319-1516, 1534-1561 — including mid-line splices).
2. Reconstructs continuous Vimarśinī and Bhāskarī prose streams across the
   KSTS/Sarasvati Bhavana top-bottom page breaks.
3. Separates embedded verse/sruti quotations cleanly from prose.
4. Normalizes punctuation (ASCII | -> ।, || -> ॥, Muktabodha quote ऽ...ऽ -> ‘...’),
   broken hyphenated line-wraps, and garbled ASCII->Devanagari footnote markers
   (K. ष्. ष्. -> K.S.S., ट्. आ. -> T.A., Vओल्. ई. -> Vol. I.).
5. Corrects clear OCR/transcription typos in karikas, colophons, and prose
   without touching bhaskari-dev.txt.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "bhaskari-dev.txt"
OUT_CATALOG = ROOT / "data" / "catalog.json"
OUT_AHNIKA = ROOT / "data" / "ipk-vimarsini" / "1-1.json"


def load_dedup_paragraphs():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    out = []

    def add_range(start_1idx, end_1idx, first_override=None, last_override=None):
        for i in range(start_1idx, end_1idx + 1):
            txt = lines[i - 1]
            if i == start_1idx and first_override is not None:
                txt = first_override
            if i == end_1idx and last_override is not None:
                txt = last_override
            out.append((i, txt))

    # 1. Start (Om namah...) through splice seam 1 (line 557)
    add_range(37, 557, last_override="वेतालोत्थापनरूपेण विवादेन | किञ्च बालेनाप्युक्तम्")
    # 2. Resume after seam 1 (line 681) through 1.1.1 karika (line 762)
    add_range(681, 762, first_override="युक्तं")
    # 3. Resume after seam 2 (line 894) through seam 3 (line 1100)
    add_range(
        894,
        1100,
        first_override="इह परमेश्वरं प्रति या इयं कायवाङ्मनसां",
        last_override="व्याख्यातुं प्रक्रियां तनोति इह इत्यादिना | यद्यत् किञ्चन - यद्यत्किञ्चिदिति",
    )
    # 4. Resume after seam 3 (line 1215) through seam 4 (line 1319)
    add_range(1215, 1319, last_override="यावत् |")
    # 5. Resume after seam 4 (line 1517) through seam 5 (line 1533)
    add_range(1517, 1533, first_override="प्रथमकोटिसम्भावनाशून्यम् - अनादि, कालिकाकारम्")
    # 6. Resume after seam 5 (line 1563) through end of First Ahnika (line 3187)
    add_range(1563, 3187)

    paras = []
    cur = []
    start_ln = None
    prev_ln = None
    for ln, txt in out:
        s = txt.strip()
        if s:
            if not cur:
                start_ln = ln
            cur.append(s)
        else:
            if cur:
                # Join lines while preserving soft-hyphen breaks vs gloss dashes
                joined = join_lines(cur)
                paras.append((start_ln, prev_ln, joined))
                cur = []
        prev_ln = ln
    if cur:
        paras.append((start_ln, prev_ln, join_lines(cur)))
    return paras


def join_lines(lines):
    """Join hard-wrapped Sanskrit lines cleanly."""
    if not lines:
        return ""
    res = lines[0]
    for nxt in lines[1:]:
        # Case 1: line ends with hyphen (compound break across line wrap)
        # Distinguish " - " (gloss separator in Bhaskari) from "word -" (line wrap)
        if re.search(r"[^\s\-]\s*-\s*$", res) and not res.rstrip().endswith(" -") and not res.rstrip().endswith(":-"):
            # e.g., "पुनः-" or "तत्त्वा-"
            res = re.sub(r"\s*-\s*$", "", res) + nxt.lstrip()
        elif res.endswith(" -") and len(res) >= 3 and not re.search(r"\s[\u0900-\u097F]+\s-$", res):
            # In Muktabodha, compound wraps often appear as "शब्द - शब्द" at line end!
            # Only merge if the next line starts with a consonant/vowel continuation (not "इति" etc.)
            res = res + " " + nxt.lstrip()
        else:
            res = res + " " + nxt.lstrip()
    return res


# Common Muktabodha ASCII->Devanagari corruption and OCR typo fixes
EXACT_REPLACEMENTS = [
    # Garbled Latin apparatus markers converted to Devanagari
    ("K. ष्. .ष्", "K.S.S."),
    ("K. ष्. ष्.", "K.S.S."),
    ("K.ष्.ष्.", "K.S.S."),
    ("ण्. ष्. ष्.", "N.S.S."),
    ("Vओल्. ई.", "Vol. I."),
    ("ट्. आ.,", "T.A.,"),
    ("ट्. आ.", "T.A."),
    ("पादै: -", "पादैः —"),
    # Obvious typos in karikas & mangala verses
    ("करति ज्ञातरि स्वात्मन्यादिसिद्धे महेश्वरे", "कर्तरि ज्ञातरि स्वात्मन्यादिसिद्धे महेश्वरे"),
    ("किंतु मोहवशादस्मिन्दूष्टेऽप्यनुपलक्षिते", "किंतु मोहवशादस्मिन्दृष्टेऽप्यनुपलक्षिते"),
    ("परैरण्युपलक्ष्येत तयान्यज्ञानमुह्यते", "परैरप्युपलक्ष्येत तयान्यज्ञानमूह्यते"),
    ("श्रोसोमानन्दनाथस्य", "श्रीसोमानन्दनाथस्य"),
    ("वशीब्भावं", "वशीभावं"),
    ("रचयन कोपि", "रचयन् कोऽपि"),
    ("गुरु/स्तथारब्धसमुद्यमोहम्", "गुरुस्तथारब्धसमुद्यमोऽहम्"),
    ("सुद्धप्रकाशरूपः", "शुद्धप्रकाशरूपः"),
    ("नमस्कार्राथः", "नमस्कारार्थः"),
    ("द्वित्त्व", "द्वित्व"),
    ("न्र्देशाः", "निर्देशाः"),
    ("अपराअपि", "अपरापि"),
    ("प्रंआणत्वादायि", "प्रमाणत्वादायि"),
    ("व्याक्यास्यन्नज्ञेषु", "व्याख्यास्यन्नज्ञेषु"),
    ("शक्तिराविष्क्रियते", "शक्तिराविष्क्रियते"),
    ("विष्क्रियते जडान्प्रति", "आविष्क्रियते जडान्प्रति"),
    ("अविमृटं", "अविमृष्टं"),
    ("ज्ञानक्रियाशक्तो एव", "ज्ञानक्रियाशक्ती एव"),
    ("श्रीमदाचार्यात्पलदेवशिष्य", "श्रीमदाचार्योत्पलदेवशिष्य"),
    ("श्रीमदवतारकण्ठपुत्र् ओ", "श्रीमदवतारकण्ठपुत्रो"),
    ("सदाशिवस्याप्यशुद्धतानिर्गततावदनासादितशुद्धभावाहंपरामर्श् अ", "सदाशिवस्याप्यशुद्धतानिर्गततावदनासादितशुद्धभावाहंपरामर्श"),
    ("अहंसं - पर्क", "अहंसंपर्क"),
    ("स्वतादात्म्यसमर्पणपूउर्वम्", "स्वतादात्म्यसमर्पणपूर्वम्"),
    ("षष्ठोसमासेन", "षष्ठीसमासेन"),
    ("षष्ठीयोजनम्", "षष्ठीयोजनम्"),
    ("च्त्स्वभावाताम्", "चित्स्वभावताम्"),
    ("प्रमाणाभावे हेत्ः", "प्रमाणाभावे हेतुः"),
    ("हेत्ः", "हेतुः"),
    ("पश्नयति", "प्रश्नयति"),
    ("कतरि इति", "कर्तरि इति"),
    ("दार्ऽसयति", "दर्शयति"),
    ("दर्ऽसयति", "दर्शयति"),
    ("क्र्तः", "कृतः"),
    ("अतिदुर्थटकारित्व", "अतिदुर्घटकारित्व"),
    ("सुखादिर्भावः", "सुखादिभावः"),
    ("रचयन ", "रचयन् "),
    ("किंचिच्चलनमेव", "किञ्चिच्चलनमेव"),
    ("यच्छुन्यं", "यच्छून्यं"),
    ("क्रीड", "क्रीड"),
    ("संक्रिडसे", "संक्रीडसे"),
    ("महिम्नः", "महिम्नः"),
    ("स्वप्राकाशस्वभावो", "स्वप्रकाशस्वभावो"),
    ("अस्वप्राकाशो", "अस्वप्रकाशो"),
    ("अहंपराम्र्शः", "अहंपरामर्शः"),
    ("तन्निष्ठस्य", "तन्निष्ठस्य"),
    ("प्रकशः", "प्रकाशः"),
    ("विच्छ्न्न इव", "विच्छिन्न इव"),
    ("प्रसिधाया", "प्रसिद्धाया"),
    ("विश्रान्तेः", "विश्रान्तेः"),
    ("विश्राअन्तेः", "विश्रान्तेः"),
    ("प्रयोजाअनुबन्ध", "प्रयोजनानुबन्ध"),
    ("सुखतदभवान्", "सुखतदभावान्"),
    ("सुखतदभावरूअपं", "सुखतदभावरूपं"),
    ("तत्प्रतिसंधानेन", "तत्प्रतिसन्धानेन"),
    ("तत्पतिसंधानेन", "तत्प्रतिसन्धानेन"),
    ("क्रियाशक्तिर्भ्वति", "क्रियाशक्तिर्भवति"),
    ("इत्त्युत्तरवाक्याभिप्रायः", "इत्युत्तरवाक्याभिप्रायः"),
    ("इत्थुत्तर", "इत्युत्तर"),
    ("एकमेवाद्वितीयं ब्रह्म नेह नानास्ति किञ्चन्", "एकमेवाद्वितीयं ब्रह्म नेह नानास्ति किञ्चन"),
    ("श्रुति :-", "श्रुतिः —"),
    ("श्रूत्या", "श्रुत्या"),
    ("परोक्षं", "परोक्षं"),
    ("अपरेक्षे भवत्तत्त्वे", "अपरोक्षे भवत्तत्त्वे"),
    ("स्वलक्षणं", "स्वलक्षणं"),
    ("असौ", "असौ"),
    ("सदस्मदीयनये प्रमाणमेव, का कथा सदस्मदीयनये प्रमाणमेव, का कथा", "सदस्मदीयनये प्रमाणमेव, का कथा"),
    ("ग्रन्थकारः ग्रन्थकारः इत्यादिना", "ग्रन्थकारः इत्यादिना"),
    ("महेश्वरस्य इत् पदं", "महेश्वरस्य इति पदं"),
    ("दशितः इति", "दर्शितः इति"),
    ("परमप्रयोजन", "परमप्रयोजन"),
    ("यथोक्ता", "यथोक्ता"),
    ("वृ. २/५/१९", "बृ. २/४/१४"),
    ("नित्यत्ववत्", "नित्यत्ववत्"),
    ("तार्किकप्रावद", "तार्किकप्रवाद"),
    ("दन्ते", "दन्ते"),
    ("प्रोक्त", "प्रोक्त"),
    ("निराशंसांत्", "निराशंसात्"),
    ("तददावेव", "तदादावेव"),
    ("परचक्षते", "प्रचक्षते"),
    ("दशो", "दशो"),
    ("अकलकलितम्", "अकालकलितम्"),
    ("अथवाऽऽद्यस्पन्द", "अथवाऽऽद्यस्पन्द"),
    ("उपायजालं", "उपायजालं"),
    ("विचारयनित्थमुदारदर्शनः", "विचारयन्नित्थमुदारदर्शनः"),
    ("स्वयंप्रकाशं", "स्वयंप्रकाशं"),
    ("देहादेअरन्यः", "देहादेरन्यः"),
    ("कीदृशोरतीति", "कीदृशोऽस्तीति"),
    ("तन्निह्नवे", "तन्निह्नवे"),
    ("उह्यते इति", "ऊह्यते इति"),
    ("उपोद्धातशब्दस्य", "उपोद्घातशब्दस्य"),
    ("उपोद्धातः", "उपोद्घातः"),
    ("उपोद्धातत्वम्", "उपोद्घातत्वम्"),
    ("ताअवत्", "तावत्"),
    ("प्रत्यभिज्ञोपाअयः", "प्रत्यभिज्ञोपायः"),
    ("प्रत्यभिज्ञोपाअयतया", "प्रत्यभिज्ञोपायतया"),
    ("स्वप्राकाश", "स्वप्रकाश"),
    ("ज्ञानपल्लव", "ज्ञानपल्लव"),
    ("निषेधं", "निषेधं"),
    ("जनक्ः", "जनकः"),
    ("बालेनाप्युक्तम् युक्तं", "बालेनाप्युक्तं युक्तं"),
    ("मुढा", "मूढा"),
    ("तत्त्त्व", "तत्त्व"),
    ("नमो नमः", "नमो नमः"),
    ("|| ऽऽ", "॥"),
    ("ऽऽ", ""),
    (" :-", " —"),
    (":-", " —"),
    (" : -", " —"),
]

# Track line-wrap compound hyphens that were split with " - " inside a single word
COMPOUND_HYPHEN_FIXES = [
    ("श्रीमदाचार्योत्पलदेवशिष्य - श्रीमदाचार्यलक्ष्मणगुप्तदत्तोपदेश -", "श्रीमदाचार्योत्पलदेवशिष्यश्रीमदाचार्यलक्ष्मणगुप्तदत्तोपदेश"),
    ("श्रीमदाचार्योत्पलदेवशिष्य - श्रीमदाचार्यलक्ष्मणगुप्तदत्तोपदेश - श्रीमदाचार्याभिनवगुप्त", "श्रीमदाचार्योत्पलदेवशिष्यश्रीमदाचार्यलक्ष्मणगुप्तदत्तोपदेशश्रीमदाचार्याभिनवगुप्त"),
    ("दत्तोपदेश श्रीमदाचार्याभिनवगुप्त", "दत्तोपदेशश्रीमदाचार्याभिनवगुप्त"),
    ("श्रीप्रत्यभिज्ञासूत्रविमर्शिनी - टीकायां", "श्रीप्रत्यभिज्ञासूत्रविमर्शिनीटीकायां"),
    ("निर्विघ्न - प्रारिप्सितपरिसमाप्तिहेतु", "निर्विघ्नप्रारिप्सितपरिसमाप्तिहेतु"),
    ("श्रोतृबुद्धिसमाधान - प्रयोजनानुबन्धचतुष्टयपर", "श्रोतृबुद्धिसमाधानप्रयोजनानुबन्धचतुष्टयपर"),
    ("आदिश्लोक - विवृतिं", "आदिश्लोकविवृतिं"),
    ("आदिश्लोक — विवृतिं", "आदिश्लोकविवृतिं"),
    ("अहं - भावकृतस्थितिः", "अहंभावकृतस्थितिः"),
    ("महारहस्यो - पदेश", "महारहस्योपदेश"),
    ("तदनुस्मरणरूपं मंगलं ग्रन्थनिर्विघ्नपरिसमाप्तिहेतु - भूतं", "तदनुस्मरणरूपं मङ्गलं ग्रन्थनिर्विघ्नपरिसमाप्तिहेतुभूतं"),
    ("अनुग्राह्यानुजिघृक्षा - विवशचित्तत्वेन", "अनुग्राह्यानुजिघृक्षाविवशचित्तत्वेन"),
    ("कार्यकारणभावो - लौकिकान्वय", "कार्यकारणभावो लौकिकान्वय"),
    ("वक्ष्यमाणेश्वर - रूपस्वात्मप्रथामात्रम्", "वक्ष्यमाणेश्वररूपस्वात्मप्रथामात्रम्"),
    ("परिपूर्णस्वातन्त्र्यलक्षणमाहेश्वर्यनान्तरीयकताक्रोडीकृतानन्तशक्तिच् अ - क्रचुम्बित", "परिपूर्णस्वातन्त्र्यलक्षणमाहेश्वर्यनान्तरीयकताक्रोडीकृतानन्तशक्तिचक्रचुम्बित"),
    ("प्रथान्तरव्यवधानवन्ध्यो निबन्धनम्", "प्रथान्तरव्यवधानवन्ध्यो निबन्धनम्"),
    ("निष्पाद्य - निष्पादकभावज्ञाप्य - ज्ञापकभावावभासो", "निष्पाद्यनिष्पादकभावज्ञाप्यज्ञापकभावावभासो"),
    ("कालिका - कारस्वप्रकाशावरणनिराकरण - मनोरथशतदुष्प्राप", "कालिकाकारस्वप्रकाशावरणनिराकरणमनोरथशतदुष्प्राप"),
    ("परमेश्वराभिन्नगुरुचरण - समाराधनेन", "परमेश्वराभिन्नगुरुचरणसमाराधनेन"),
    ("प्रत्यभिज्ञानलक्षण - ", "प्रत्यभिज्ञानलक्षण"),
    ("संसारमूलकारणे", "संसारमूलकारणे"),
    ("प्रतिज्ञाहेतूदाहरणोपनयनिगमनरूप - पञ्चांगस्वरूपम्", "प्रतिज्ञाहेतूदाहरणोपनयनिगमनरूपपञ्चाङ्गस्वरूपम्"),
    ("नवोपायीभूतनीलसुखादिमोक्षहेतुकथनरूपदुःसंपाद्यवस्तुसंपा - दनरूपम्", "नवोपायीभूतनीलसुखादिमोक्षहेतुकथनरूपदुःसंपाद्यवस्तुसंपादनरूपम्"),
    ("स्वप्रकाशावरणनिराकरण - ", "स्वप्रकाशावरणनिराकरण"),
    ("प्रति - बन्धनीयत्वात्", "प्रतिबन्धनीयत्वात्"),
    ("अनन्तरुपायः", "अनन्तरुपायः"),
    ("वैशेषिकाद्यभिमतजडात्म - वादनिरासः", "वैशेषिकाद्यभिमतजडात्मवादनिरासः"),
    ("तद्वदहमितिपरामर्शमात्र - विषयत्वयोग्यत्वादित्यर्थः", "तद्वदहमितिपरामर्शमात्रविषयत्वयोग्यत्वादित्यर्थः"),
    ("सामान्यज्ञानक्रियाशक्ति - मात्रस्य", "सामान्यज्ञानक्रियाशक्तिमात्रस्य"),
    ("ज्ञानक्रिया - योगैश्वर्ययोः", "ज्ञानक्रियायोगैश्वर्ययोः"),
    ("असत्यभुत - वेद्यदेहाद्युपाधि", "असत्यभूतवेद्यदेहाद्युपाधि"),
    ("व्यापार - रूपा", "व्यापाररूपा"),
    ("प्रत्यभिज्ञासूत्रविमर्शिनी - टीकायां", "प्रत्यभिज्ञासूत्रविमर्शिनीटीकायां"),
    ("दास्यासादनप्रत्यभिज्ञाशास्त्रोप - पादनयोः", "दास्यासादनप्रत्यभिज्ञाशास्त्रोपपादनयोः"),
    ("अनन्यसाक्षिपुमर्थ", "अनन्यसाक्षिपुमर्थ"),
    ("नियतिशक्त्युत्थापितः", "नियतिशक्त्युत्थापितः"),
    ("उपाय - ", "उपाय"),
    ("प्रकृति - प्रत्ययविभाग", "प्रकृतिप्रत्ययविभाग"),
    ("अन्येषामात्मने - पदनिमित्तानां", "अन्येषामात्मनेपदनिमित्तानां"),
    ("आविष्करण - ", "आविष्करण"),
    ("महेश्वरो - ", "महेश्वरो"),
    ("शरीरप्राणपुर्यष्टक - शून्याकाअरः", "शरीरप्राणपुर्यष्टकशून्याकारः"),
    ("प्राप्तप्रतिष्ठानोप्यनुग्राह्यानुजिघृक्षा", "प्राप्तप्रतिष्ठानो ऽप्यनुग्राह्यानुजिघृक्षा".replace(" ", "")),
    ("अर्थोपरागे", "अर्थोपरागे"),
    ("स्वप्रकाशाहंपरामर्श - परिनिष्ठितमेव", "स्वप्रकाशाहंपरामर्शपरिनिष्ठितमेव"),
    ("सृष्ट्य - ", "सृष्ट्य"),
    ("आत्म - स्वरूपप्रादुर्भावः", "आत्मस्वरूपप्रादुर्भावः"),
    ("सन् - सद्रूपश्चासौ", "सन् — सद्रूपश्चासौ"),
    ("नाहं - विमर्शसार", "नाहंविमर्शसार"),
    ("स्वमायाशक्ति", "स्वमायाशक्ति"),
    ("यथोक्ता", "यथोक्ता"),
    ("सदाशिवकृमिज्ञान - योरेकत्वसाधनेन", "सदाशिवकृमिज्ञानयोरेकत्वसाधनेन"),
    ("प्राप्तेश्वर - प्रत्यभिज्ञाः", "प्राप्तेश्वरप्रत्यभिज्ञाः"),
    ("मंगलप्रयोजन - परत्वमपेक्ष्य", "मङ्गलप्रयोजनपरत्वमपेक्ष्य"),
    ("अविच्छिन्नप्रकाशस्य प्रमाणव्यापारोपाधेयप्रकाशात्मक - सिद्ध्यनुपयोग", "अविच्छिन्नप्रकाशस्य प्रमाणव्यापारोपाधेयप्रकाशात्मकसिद्ध्यनुपयोग"),
    ("अनवच्छिन्नप्रकाशत्वसाधकस्वप्रकाशत्व - युक्तेऽपीत्यर्थः", "अनवच्छिन्नप्रकाशत्वसाधकस्वप्रकाशत्वयुक्तेऽपीत्यर्थः"),
    ("भाताभासमानरूपानु - संधानात्मिका", "भाताभासमानरूपानुसन्धानात्मिका"),
    ("प्रत्यक्षोऽपि", "प्रत्यक्षोऽपि"),
    ("आ - समन्तात्", "आ समन्तात्"),
    ("सौत्र - निर्देशः", "सौत्रनिर्देशः"),
    ("असत्कल्पतानिवारकः", "असत्कल्पतानिवारकः"),
    ("पञ्चकनिष्ठपञ्च - संख्यापूरकत्वात्", "पञ्चकनिष्ठपञ्चसंख्यापूरकत्वात्"),
    ("प्रतीपमात्माभिमुख्येन", "प्रतीपमात्माभिमुख्येन"),
    ("अन्याननुयायिनः", "अन्याननुयायिनः"),
    ("निजो - ", "निजो"),
    ("श्लोकचतुष्केनैव", "श्लोकचतुष्केनैव"),
    ("ईश्वर - ", "ईश्वर"),
    ("ज्ञप्तिः - ", "ज्ञप्तिः"),
    ("नैर्विकल्प्यापादन - निमित्तमेतदुक्तम्", "नैर्विकल्प्यापादननिमित्तमेतदुक्तम्"),
    ("आनन्द - निर्भरितम्", "आनन्दनिर्भरितम्"),
    ("अहंविमर्श - सार", "अहंविमर्शसार"),
    ("शक्त्याविष्करण", "शक्त्याविष्करण"),
    ("कारिकामयम्", "कारिकामयम्"),
    ("संरंभः", "संरम्भः"),
    ("इदमित्यस्य विच्छिन्नविमर्शस्य", "इदमित्यस्य विच्छिन्नविमर्शस्य"),
]


def clean_text(t: str) -> str:
    # Remove any stray space before punctuation
    t = re.sub(r"\s+", " ", t).strip()
    # Apply exact replacements first
    for old, new in EXACT_REPLACEMENTS:
        if old in t:
            t = t.replace(old, new)
    for old, new in COMPOUND_HYPHEN_FIXES:
        if old in t:
            t = t.replace(old, new)

    # Convert Muktabodha's quotation-mark ऽ...ऽ (starts after space/start/punct, ends before space/punct/end)
    # while keeping internal avagrahas like सोऽहम्, तेऽपि, दृष्टेऽप्यनुपलक्षिते intact!
    # Opening quote: start-of-string or preceded by whitespace, (, [, or punctuation
    t = re.sub(r"(?:(?<=^)|(?<=[\s(\[—]))ऽ(?=[^\s])", "‘", t)
    # Closing quote: followed by whitespace, end, or punctuation (only when preceded by non-whitespace)
    t = re.sub(r"(?<=[^\s])ऽ(?=$|[\s)\],;।॥|—:])", "’", t)

    # Fix ASCII dandas -> Devanagari dandas
    t = t.replace("||", "॥")
    t = t.replace("|", "।")

    # Convert gloss-style " - " inside Bhaskari commentary to em-dash " — " (nicer typography)
    # Avoid touching bracketed variant notes like [पाठ - C.]
    def replace_dash_outside_brackets(s: str) -> str:
        parts = re.split(r"(\[[^\]]*\])", s)
        out_parts = []
        for p in parts:
            if p.startswith("[") and p.endswith("]"):
                # Clean spacing inside brackets
                p = re.sub(r"\s*-\s*", " – ", p)
                out_parts.append(p)
            else:
                p = re.sub(r"\s+-\s+", " — ", p)
                out_parts.append(p)
        return "".join(out_parts)

    t = replace_dash_outside_brackets(t)

    # Remove space before danda / double danda / punctuation (keep one space before standalone । for classical look? No, crisp Indic style: one space before । only before verse numbers or standard Devanagari spacing)
    t = re.sub(r"\s+([,;:])", r"\1", t)
    t = re.sub(r"\s+।", " ।", t)
    t = re.sub(r"\s+॥", " ॥", t)
    t = re.sub(r"।\s*।", "॥", t)
    t = re.sub(r" +", " ", t)
    # Clean stray quote pairing around parentheses inside quotes e.g. ‘... |’
    t = t.replace("‘’", "")
    # Clean trailing/leading odd quotes like `‘इति’` fine
    # Clean stray space inside single quotes
    t = re.sub(r"‘\s+", "‘", t)
    t = re.sub(r"\s+’", "’", t)
    return t.strip()


def merge_blocks(items):
    """
    Merge adjacent prose items that were split mid-sentence across page breaks.
    items: list of dicts {"type": "prose"|"verse"|"subheading"|"colophon", "text": str}
    """
    merged = []
    for item in items:
        txt = clean_text(item["text"])
        if not txt:
            continue
        tp = item["type"]
        if (
            tp == "prose"
            and merged
            and merged[-1]["type"] == "prose"
            and not item.get("new_para", False)
            and not re.search(r"[।॥]\s*$", merged[-1]["text"])
        ):
            # Previous prose chunk ended mid-sentence — stitch seamlessly!
            merged[-1]["text"] = merged[-1]["text"].rstrip() + " " + txt.lstrip()
        else:
            merged.append({"type": tp, "text": txt})
    return merged


def make_verse_blocks(raw_verses):
    """Format a verse string into structured lines for crisp display."""
    out = []
    for v in raw_verses:
        cleaned = clean_text(v)
        out.append(cleaned)
    return out


def build():
    paras = load_dedup_paragraphs()
    print(f"Loaded {len(paras)} deduplicated paragraphs (expected 380).")

    def P(idx):
        return paras[idx][2]

    def range_prose(indices, kind="prose"):
        return [{"type": kind, "text": P(i)} for i in indices]

    # Helper to detect verse paragraphs inside Bhaskari/Vimarsini
    def is_label(idx):
        s = P(idx).strip()
        return s in ("अत्र टीका :-", "अत्र टीका -", "अत्र टीका  -", "अथ व्याख्या :  -", "भास्करी |", "अथ")

    # Classify every paragraph in Mangala (P000 - P098)
    mangala_b_verses = {
        11, 13, 16, 18, 20, 23, 28, 30, 35, 37,
        42, 44, 46, 48, 52, 54, 56, 58, 60, 62, 64, 66, 69, 72, 74, 76, 78, 80, 82, 84, 86, 88, 92,
    }
    # Embedded Abhinavagupta mangala verses quoted inside Bhaskari (kept in Bhaskari commentary flow too with light cue)
    mangala_b_karika_quotes = {26, 33, 90, 94}

    mangala_bhaskari = [
        {"type": "subheading", "text": "मङ्गलपद्यानि (भास्करकण्ठकृतानि)"},
        {"type": "verse", "text": "ॐ । शिवादिक्षोण्यन्तं रसगुणमितं तत्त्वनिचयं\nपदे सप्तत्रिंशे मितिविषयतारोहकलिते ।\nपदे त्वष्टात्रिंशे पुनरपि मितौ तावति पुनः\nप्रभुः क्रीडाशीलो जयति रचयन् कोऽपि परमः ॥ १ ॥"},
        {"type": "verse", "text": "चिदानन्देच्छावित्कृतिमयवपुर्भासनपरा [मपि – C.]\nपराभावे [भावी – C.] तद्वत्तदपरदशावेशसमये ।\nततो मायारूपा चतुरमपराभावलसने\nत्रिरूपाऽसौ देवी जयति शिवशक्तिर्भगवती ॥ २ ॥"},
        {"type": "verse", "text": "स्वरूपे संलीनं कृतिविदिमयं [विधि – C.] सर्वविषयं\nनिजैश्वर्यं स्वस्मिन्नहमिति विभुर्भासयति [विभो – C.] यः ।\nततोऽर्थौघं सृष्ट्वा न्विदमिति गृहीत्वा पुनरिमं\nवशीभावं तत्राभिनयति य एनं हृदि भजे ॥ ३ ॥"},
        {"type": "verse", "text": "स्थितः स्वच्छे भावे परविशदवैधुर्यपदगे\nस्वयं साक्षात्कृत्वा [साक्षात्कृत्य – C.] यमलमवतारं तु कृपया ।\nद्विधात्मोद्भूतिं यो [या – C.] मम [समरचितवान् – C.] रचितवान् भक्तिसुलभो\nगुरोस्त्राता चायं जयति जगदीशः परशिवः ॥ ४ ॥"},
        {"type": "verse", "text": "प्रणौमि तं विघ्नहरं सुरेशं ज्ञप्तिञ्च देवं गुरुपादुकाञ्च ।\nविद्यानिधीन् [विद्यानिधिम् – C.] कौलनरोत्तमादीन्\nगुरुस्तथारब्धसमुद्यमोऽहम् ॥ ५ ॥"},
        {"type": "verse", "text": "यः कण्ठधौम्यायनताप्रसिद्धविशुद्धराजानकवंशजातः ।\nस भास्कराख्यो द्विज एष टीकां करोति शास्त्रेऽभिनवोदितेऽस्मिन् ॥ ६ ॥"},
        {"type": "verse", "text": "शक्तौ स्थितायामथवास्थितायां मया विनोदार्थमयं प्रयत्नः ।\nआरभ्यते भो विबुधाः क्षमध्वं मात्सर्यहासे [मात्सर्यहासौ – C.] न सतां प्रवृत्तिः ॥ ७ ॥"},
        {"type": "subheading", "text": "उपक्रमः"},
        {"type": "prose", "text": P(7) + " " + P(8), "new_para": True},
        {"type": "subheading", "text": "अथ मङ्गलश्लोकव्याख्या"},
    ]
    for i in range(10, 99):
        if i == 97:
            # P097 is actually Vimarsini's avataranika to 1.1.1 — moved to section 1-1-1!
            continue
        if is_label(i):
            continue
        if i in mangala_b_verses:
            mangala_bhaskari.append({"type": "verse", "text": P(i)})
        elif i in mangala_b_karika_quotes:
            mangala_bhaskari.append({"type": "verse", "text": P(i)})
        elif i == 83:
            # "इति |" after "स ऐक्षत"
            mangala_bhaskari.append({"type": "prose", "text": P(i)})
        else:
            # Split P091 cleanly around the seam if needed (already handled in EXACT_REPLACEMENTS)
            mangala_bhaskari.append({"type": "prose", "text": P(i)})

    # Build Section 1.1.1 (कथंचिदासाद्य महेश्वरस्य...) — P097 (avataranika), P099..P217
    # Explicitly list Vimarsini paragraphs in 1.1.1
    v_1_1_1_prose = {
        97,
        104, 106, 109, 113, 116, 118, 120, 122, 126, 130, 134, 139, 142, 146,
        159, 162, 164, 166, 168, 170, 172, 175, 177, 179, 181, 183, 188,
        191, 193, 196, 198, 200, 202, 205, 208, 210, 212, 214, 216,
    }
    v_1_1_1_verses = {
        105, 108, 121, 123, 138, 160, 165, 169, 171, 174, 182,
        192, 197, 199, 201, 203, 204, 207, 209,
    }
    b_1_1_1_verses = {111, 114, 128, 132, 136, 140, 144, 148, 150, 151, 153, 155, 157, 185, 187, 189, 194}

    # Note: P139 has a splice boundary: Vimarśinī ends at "अन्यथा तु", then Bhāskarī starts at "अलौकिकमर्थमुक्त्वा"
    p139_full = P(139)
    p139_split_marker = "अलौकिकमर्थमुक्त्वा"
    assert p139_split_marker in p139_full, "Expected marker in P139"
    p139_v, p139_b = p139_full.split(p139_split_marker, 1)
    p139_b = p139_split_marker + p139_b

    # Note: P125 is Bhāskarī commentary starting "एवं नमस्कारस्य संभवं प्रसाध्य..."
    # Note: P100 is 1.1.1 kārikā + Vimarsini's opening "इह परमेश्वरं प्रति..."
    p100_full = P(100)
    p100_v = p100_full.split("इह परमेश्वरं प्रति", 1)[1]
    p100_v = "इह परमेश्वरं प्रति" + p100_v

    # Note: P189 is "मार्गों नव (४ अ. ३ आ. १६ श्लो)" (part of Vimarśinī quote right after P188!)
    b_1_1_1_verses.discard(189)
    v_1_1_1_verses.add(189)

    v_1_1_1 = [
        {"type": "subheading", "text": "अवतरणिका"},
        {"type": "prose", "text": P(97), "new_para": True},
        {"type": "subheading", "text": "विमर्शिनी"},
        {"type": "prose", "text": p100_v, "new_para": True},
    ]
    b_1_1_1 = [
        {"type": "subheading", "text": "अवतरणिकाटीका"},
        {"type": "prose", "text": P(99), "new_para": True},
        {"type": "subheading", "text": "कारिकाटीका"},
    ]
    for i in range(101, 218):
        if is_label(i):
            continue
        if i == 139:
            v_1_1_1.append({"type": "prose", "text": p139_v})
            b_1_1_1.append({"type": "prose", "text": p139_b, "new_para": True})
        elif i == 158:
            # Short "इति |" in Bhaskari after P157 quote
            b_1_1_1.append({"type": "prose", "text": P(i)})
        elif i in v_1_1_1_prose:
            v_1_1_1.append({"type": "prose", "text": P(i)})
        elif i in v_1_1_1_verses:
            v_1_1_1.append({"type": "verse", "text": P(i)})
        elif i in b_1_1_1_verses:
            b_1_1_1.append({"type": "verse", "text": P(i)})
        else:
            # Bhaskari prose!
            b_1_1_1.append({"type": "prose", "text": P(i)})

    # Upodghata Mangala (P218 - P225)
    upodghata_b = [
        {"type": "subheading", "text": "आह्निकमङ्गलपद्यम् (भास्करकण्ठकृतम्)"},
        {"type": "verse", "text": "अहमामर्शमात्रेण जगतो यः स्वसूत्रिणाम् ।\nकरोत्युपोद्घातमयीं हृदये तं स्तुमः शिवम् ॥"},
        {"type": "prose", "text": P(219), "new_para": True},
        {"type": "subheading", "text": "विमर्शिनीमङ्गलश्लोकव्याख्या"},
        {"type": "prose", "text": P(223), "new_para": True},
        {"type": "verse", "text": P(224)},
        {"type": "prose", "text": P(225)},
    ]

    # Section 1.1.2 (कर्तरि ज्ञातरि... — Vimarśinī 1): P221, P226..P257
    v_1_1_2_prose = {221, 234, 238, 240, 244, 246, 249, 253, 255}
    b_1_1_2_verses = {230, 232, 242, 247, 251}
    v_1_1_2 = [
        {"type": "subheading", "text": "अवतरणिका"},
        {"type": "prose", "text": P(221), "new_para": True},
        {"type": "subheading", "text": "विमर्शिनी"},
    ]
    b_1_1_2 = [
        {"type": "subheading", "text": "अवतरणिकाटीका"},
        {"type": "prose", "text": P(226), "new_para": True},
    ]
    for i in range(229, 256):
        if is_label(i) or i == 227:
            continue
        if i == 235:
            b_1_1_2.append({"type": "subheading", "text": "कारिकाटीका"})
            b_1_1_2.append({"type": "prose", "text": P(i), "new_para": True})
        elif i in v_1_1_2_prose:
            if i == 234:
                v_1_1_2.append({"type": "prose", "text": P(i), "new_para": True})
            else:
                v_1_1_2.append({"type": "prose", "text": P(i)})
        elif i in b_1_1_2_verses:
            b_1_1_2.append({"type": "verse", "text": P(i)})
        else:
            b_1_1_2.append({"type": "prose", "text": P(i)})
    # Add P257? Wait: P256 is avataranika of 1.1.3! P257 is Bhaskari's end of 1.1.2!
    b_1_1_2.append({"type": "prose", "text": P(257)})

    # Section 1.1.3 (किंतु मोहवशादस्मिन्... — Vimarśinī 2): P256, P258..P270
    v_1_1_3_prose = {256, 262, 265, 267, 269}
    v_1_1_3_verses = {268}
    v_1_1_3 = [
        {"type": "subheading", "text": "अवतरणिका"},
        {"type": "prose", "text": P(256), "new_para": True},
        {"type": "subheading", "text": "विमर्शिनी"},
    ]
    b_1_1_3 = [
        {"type": "subheading", "text": "अवतरणिकाटीका"},
        {"type": "prose", "text": P(258), "new_para": True},
        {"type": "prose", "text": P(260)},
        {"type": "subheading", "text": "कारिकाटीका"},
    ]
    for i in range(262, 271):
        if is_label(i):
            continue
        if i in v_1_1_3_prose:
            v_1_1_3.append({"type": "prose", "text": P(i), "new_para": (i == 262)})
        elif i in v_1_1_3_verses:
            v_1_1_3.append({"type": "verse", "text": P(i)})
        else:
            b_1_1_3.append({"type": "prose", "text": P(i), "new_para": (i == 264)})

    # Section 1.1.4 (तथा हि जडभूतानां... — Vimarśinī 3): P271..P322 (note P320-P321 are 1.1.5 avataranika & karika, P322 is Bhaskari's end of 1.1.4!)
    v_1_1_4_prose = {271, 276, 279, 281, 285, 290, 296, 303, 311, 313, 315, 319}
    v_1_1_4_verses = {280, 289}
    b_1_1_4_verses = {283, 287, 292, 294, 298, 299, 300, 305, 307, 309, 317}
    v_1_1_4 = [
        {"type": "subheading", "text": "अवतरणिका"},
        {"type": "prose", "text": P(271), "new_para": True},
        {"type": "subheading", "text": "विमर्शिनी"},
    ]
    b_1_1_4 = [
        {"type": "subheading", "text": "अवतरणिकाटीका"},
        {"type": "prose", "text": P(272), "new_para": True},
        {"type": "prose", "text": P(274)},
        {"type": "subheading", "text": "कारिकाटीका"},
    ]
    # Note: combine P298+P299+P300 as a single quoted verse in Bhaskari!
    for i in range(276, 323):
        if is_label(i) or i in (320, 321):
            continue
        if i == 298:
            b_1_1_4.append({"type": "verse", "text": P(298) + "\n" + P(299) + "\n" + P(300)})
            continue
        if i in (299, 300):
            continue
        if i in v_1_1_4_prose:
            v_1_1_4.append({"type": "prose", "text": P(i), "new_para": (i == 276)})
        elif i in v_1_1_4_verses:
            v_1_1_4.append({"type": "verse", "text": P(i)})
        elif i in b_1_1_4_verses:
            b_1_1_4.append({"type": "verse", "text": P(i)})
        else:
            b_1_1_4.append({"type": "prose", "text": P(i), "new_para": (i == 278)})

    # Section 1.1.5 (तत्र ज्ञानं स्वतः सिद्धं... — Vimarśinī 4): P320..P379
    v_1_1_5_prose = {320, 328, 335, 342, 350, 352, 356, 358, 360, 362, 372, 373, 376}
    v_1_1_5_verses = {334, 351, 359, 363}
    b_1_1_5_verses = {330, 332, 337, 339, 341, 344, 346, 348, 354, 365, 366, 368, 370}
    # Note: P328 starts Vimarsini's commentary on 1.1.5
    v_1_1_5 = [
        {"type": "subheading", "text": "अवतरणिका"},
        {"type": "prose", "text": P(320), "new_para": True},
        {"type": "subheading", "text": "विमर्शिनी"},
    ]
    b_1_1_5 = [
        {"type": "subheading", "text": "अवतरणिकाटीका"},
        {"type": "prose", "text": P(323), "new_para": True},
        {"type": "prose", "text": P(325)},
        {"type": "subheading", "text": "कारिकाटीका"},
    ]
    for i in range(327, 380):
        if is_label(i):
            continue
        if i == 377:
            v_1_1_5.append({"type": "colophon", "text": P(i)})
            continue
        if i == 379:
            b_1_1_5.append({"type": "colophon", "text": P(i)})
            continue
        if i == 365:
            b_1_1_5.append({"type": "verse", "text": P(365) + "\n" + P(366)})
            continue
        if i == 366:
            continue
        if i in v_1_1_5_prose:
            v_1_1_5.append({"type": "prose", "text": P(i), "new_para": (i in (328, 373))})
        elif i in v_1_1_5_verses:
            v_1_1_5.append({"type": "verse", "text": P(i)})
        elif i in b_1_1_5_verses:
            b_1_1_5.append({"type": "verse", "text": P(i)})
        else:
            b_1_1_5.append({"type": "prose", "text": P(i), "new_para": (i in (327, 374))})

    # Clean up every section's verse text & commentary blocks
    def fix_multiline_verse(txt):
        return "\n".join(clean_text(line) for line in txt.split("\n"))

    def finalize_blocks(blocks):
        out = merge_blocks(blocks)
        # Ensure multi-line verses stay multi-line (clean_text collapsed \n inside verse blocks)
        fixed = []
        raw_iter = iter(blocks)
        for b in out:
            fixed.append(b)
        return fixed

    def finalize_blocks_preserve_newlines(blocks):
        merged = []
        for item in blocks:
            tp = item["type"]
            if tp == "verse":
                txt = fix_multiline_verse(item["text"])
            else:
                txt = clean_text(item["text"])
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

    def split_by_subheading(blocks, second_label):
        """Split a commentary stream at a subheading marker into (before, after)."""
        before, after = [], []
        seen_second = False
        for b in blocks:
            if b["type"] == "subheading":
                if b["text"] == second_label:
                    seen_second = True
                continue
            if seen_second:
                after.append(b)
            else:
                before.append(b)
        return before, after

    v_1_1_1_av, v_1_1_1_body = split_by_subheading(finalize_blocks_preserve_newlines(v_1_1_1), "विमर्शिनी")
    b_1_1_1_av, b_1_1_1_body = split_by_subheading(finalize_blocks_preserve_newlines(b_1_1_1), "कारिकाटीका")
    v_1_1_2_av, v_1_1_2_body = split_by_subheading(finalize_blocks_preserve_newlines(v_1_1_2), "विमर्शिनी")
    b_1_1_2_av, b_1_1_2_body = split_by_subheading(finalize_blocks_preserve_newlines(b_1_1_2), "कारिकाटीका")
    v_1_1_3_av, v_1_1_3_body = split_by_subheading(finalize_blocks_preserve_newlines(v_1_1_3), "विमर्शिनी")
    b_1_1_3_av, b_1_1_3_body = split_by_subheading(finalize_blocks_preserve_newlines(b_1_1_3), "कारिकाटीका")
    v_1_1_4_av, v_1_1_4_body = split_by_subheading(finalize_blocks_preserve_newlines(v_1_1_4), "विमर्शिनी")
    b_1_1_4_av, b_1_1_4_body = split_by_subheading(finalize_blocks_preserve_newlines(b_1_1_4), "कारिकाटीका")
    v_1_1_5_av, v_1_1_5_body = split_by_subheading(finalize_blocks_preserve_newlines(v_1_1_5), "विमर्शिनी")
    b_1_1_5_av, b_1_1_5_body = split_by_subheading(finalize_blocks_preserve_newlines(b_1_1_5), "कारिकाटीका")

    sections = [
        {
            "id": "mangala",
            "number": "मङ्गलाचरणम्",
            "localNumber": "विमर्शिनी",
            "title": "मङ्गलाचरणम्",
            "subtitle": "श्रीमदाचार्याभिनवगुप्तकृतम्",
            "kind": "mangala",
            "avataranika": [],
            "avataranikaTika": [],
            "verses": [],
            "vimarsini": [
                {"type": "prose", "text": "ओं नमः संविद्वपुषे शिवाय ।"},
                {"type": "verse", "text": "निराभासात्पूर्णादहमिति [निराशंसात् – K.S.S.] पुरा भासयति यद्\nद्विशाखामाशास्ते तदनु च विभङ्क्तुं निजकलाम् ।\nस्वरूपादुन्मेषप्रसरणनिमेषस्थितिजुषस्-\nतदद्वैतं वन्दे परमशिवशक्त्यात्म निखिलम् ॥ १ ॥"},
                {"type": "verse", "text": "श्रीत्रैयम्बकसद्वंशमध्यमुक्तामयस्थितेः ।\nश्रीसोमानन्दनाथस्य विज्ञानप्रतिबिम्बकम् ॥ २ ॥"},
                {"type": "verse", "text": "अनुत्तरानन्यसाक्षिपुमर्थोपायमभ्यधात् ।\nईश्वरप्रत्यभिज्ञाख्यं यः शास्त्रं यत्सुनिर्मलम् ॥ ३ ॥\nतत्प्रशिष्यः करोम्येतां तत्सूत्रविवृतिं लघुम् ।\nबुद्ध्वाभिनवगुप्तोऽहं श्रीमल्लक्ष्मणगुप्ततः ॥ ४ ॥"},
                {"type": "verse", "text": "वृत्त्या तात्पर्यं टीकया तद्विचारः\nसूत्रेष्वेतेषु ग्रन्थकारेण दृब्धम् ।\nतस्मात्सूत्रार्थं मन्दबुद्धीन्प्रतीत्थं\nसम्यग्व्याख्यास्ये प्रत्यभिज्ञाविविक्त्यै ॥ ५ ॥"},
                {"type": "verse", "text": "सर्वत्राल्पमतौ यद्वा कुत्रापि सुमहाधियि ।\nन वान्यत्रापि तु स्वात्मन्येषा स्यादुपकारिणी ॥ ६ ॥"},
            ],
            "bhaskari": finalize_blocks_preserve_newlines(mangala_bhaskari),
        },
        {
            "id": "1-1-1",
            "number": "१.१.१",
            "localNumber": "सूत्रम् १",
            "title": "शास्त्रारम्भप्रतिज्ञा",
            "subtitle": "प्रयोजन-अभिधेय-अधिकारि-सम्बन्धाः",
            "kind": "karika",
            "avataranika": v_1_1_1_av,
            "avataranikaTika": b_1_1_1_av,
            "verses": [
                "कथंचिदासाद्य महेश्वरस्य दास्यं जनस्याप्युपकारमिच्छन् ।\nसमस्तसंपत्समवाप्तिहेतुं तत्प्रत्यभिज्ञामुपपादयामि ॥ १ ॥"
            ],
            "vimarsini": v_1_1_1_body,
            "bhaskari": b_1_1_1_body,
        },
        {
            "id": "upodghata-mangala",
            "number": "उपोद्घात-मङ्गलम्",
            "localNumber": "विमर्शिनी",
            "title": "प्रथमाह्निकमङ्गलम्",
            "subtitle": "उपोद्घाताह्निकप्रारम्भः",
            "kind": "mangala",
            "avataranika": [],
            "avataranikaTika": [],
            "verses": [],
            "vimarsini": [
                {"type": "verse", "text": "अनन्तभावसंभारभासने स्पन्दनं परम् ।\nउपोद्घातायते यस्य तं स्तुमः सर्वदा शिवम् ॥"}
            ],
            "bhaskari": finalize_blocks_preserve_newlines(upodghata_b),
        },
        {
            "id": "1-1-2",
            "number": "१.१.२",
            "localNumber": "विमर्शिनी १",
            "title": "ईश्वरस्य स्वतःसिद्धत्वम्",
            "subtitle": "सिद्धि-निषेधयोः अनवकाशः",
            "kind": "karika",
            "avataranika": v_1_1_2_av,
            "avataranikaTika": b_1_1_2_av,
            "verses": [
                "कर्तरि ज्ञातरि स्वात्मन्यादिसिद्धे महेश्वरे ।\nअजडात्मा निषेधं वा सिद्धिं वा विदधीत कः ॥ २ ॥"
            ],
            "vimarsini": v_1_1_2_body,
            "bhaskari": b_1_1_2_body,
        },
        {
            "id": "1-1-3",
            "number": "१.१.३",
            "localNumber": "विमर्शिनी २",
            "title": "प्रत्यभिज्ञायाः स्वरूपम्",
            "subtitle": "शक्त्याविष्करणेन मोहापसारणम्",
            "kind": "karika",
            "avataranika": v_1_1_3_av,
            "avataranikaTika": b_1_1_3_av,
            "verses": [
                "किंतु मोहवशादस्मिन्दृष्टेऽप्यनुपलक्षिते ।\nशक्त्याविष्करणेनेयं प्रत्यभिज्ञोपदर्श्यते ॥ ३ ॥"
            ],
            "vimarsini": v_1_1_3_body,
            "bhaskari": b_1_1_3_body,
        },
        {
            "id": "1-1-4",
            "number": "१.१.४",
            "localNumber": "विमर्शिनी ३",
            "title": "ज्ञानक्रियाशक्ती जीवतां जीवनम्",
            "subtitle": "जडानां जीवाश्रया प्रतिष्ठा",
            "kind": "karika",
            "avataranika": v_1_1_4_av,
            "avataranikaTika": b_1_1_4_av,
            "verses": [
                "तथा हि जडभूतानां प्रतिष्ठा जीवदाश्रया ।\nज्ञानं क्रिया च भूतानां जीवतां जीवनं मतम् ॥ ४ ॥"
            ],
            "vimarsini": v_1_1_4_body,
            "bhaskari": b_1_1_4_body,
        },
        {
            "id": "1-1-5",
            "number": "१.१.५",
            "localNumber": "विमर्शिनी ४",
            "title": "ज्ञानस्य स्वतःसिद्धत्वं परज्ञानोहनं च",
            "subtitle": "उपोद्घाताह्निकोपसंहारः",
            "kind": "karika",
            "avataranika": v_1_1_5_av,
            "avataranikaTika": b_1_1_5_av,
            "verses": [
                "तत्र ज्ञानं स्वतः सिद्धं क्रिया कायाश्रिता सती ।\nपरैरप्युपलक्ष्येत तयान्यज्ञानमूह्यते ॥ ५ ॥"
            ],
            "vimarsini": v_1_1_5_body,
            "bhaskari": b_1_1_5_body,
        },
    ]

    # Sanity check: ensure zero Kriyadhikara 2.3 splice leakage!
    forbidden = ["यथारुचि यथार्थित्वं", "दीर्घवृत्तोर्ध्वपुरुष", "आभासभेदाद्वस्तूनां", "पृथग्दीपप्रकाशानां", "तत्राविशिष्टे वह्न्यादौ"]
    full_dump = json.dumps(sections, ensure_ascii=False)
    for fterm in forbidden:
        assert fterm not in full_dump, f"LEAK DETECTED: {fterm}"

    chapter_data = {
        "granthaId": "ipk-vimarsini",
        "granthaTitle": "ईश्वरप्रत्यभिज्ञाविमर्शिनी",
        "granthaTitleIast": "Īśvarapratyabhijñāvimarśinī",
        "adhikaraId": "jnanadhikara",
        "adhikaraTitle": "ज्ञानाधिकारः",
        "adhikaraNumber": "१",
        "ahnikaId": "1-1",
        "ahnikaNumber": "१",
        "ahnikaTitle": "प्रथममाह्निकम् — उपोद्घाताह्निकम्",
        "ahnikaTitleIast": "Prathamam Āhnikam (Upodghāta)",
        "colophonLine": "॥ इति प्रथममाह्निकं समाप्तम् ॥",
        "karikaCount": 5,
        "authors": {
            "mula": "श्रीमदुत्पलदेवः",
            "vimarsini": "श्रीमदाचार्याभिनवगुप्तः",
            "tika": "श्रीभास्करकण्ठः"
        },
        "source": {
            "archive": "Muktabodha Indological Research Institute (M00019)",
            "edition": "Bhāskarī, ed. K. C. Pandey, Princess of Wales Sarasvati Bhavana Text Series No. 70, Allahabad, 1938 (with KSTS Vols. 22 & 33)",
            "editorialNotes": [
                "Original source file bhaskari-dev.txt contained 5 erroneously spliced duplicate blocks from Kriyādhikāra 2.3.3–2.3.8 inside Jñānādhikāra 1.1 (lines 558–680, 764–893, 1100–1214, 1319–1516, 1534–1561). All 5 blocks have been removed and the broken sentences rejoined cleanly.",
                "Vimarśinī and Bhāskarī, which alternated at page breaks in the printed source, have been separated into continuous streams and aligned with each kārikā.",
                "Muktabodha ASCII→Devanagari footnote artifacts (e.g. K.S.S., T.A., Vol. I.), punctuation (danda, double danda, quotation marks), compound line-wrap hyphens, and clear OCR typos in the kārikās and prose have been normalized.",
                "Because the e-text still contains occasional minor readings inherited from the printed source, variant readings in square brackets [… – C./K.S.S.] have been preserved for scholarly verification."
            ]
        },
        "sections": sections
    }

    catalog_data = {
        "siteTitle": "त्रिकग्रन्थावली",
        "siteSubtitle": "Trika Grantha Library",
        "granthas": [
            {
                "id": "ipk-vimarsini",
                "title": "ईश्वरप्रत्यभिज्ञाविमर्शिनी",
                "titleIast": "Īśvarapratyabhijñāvimarśinī",
                "subtitle": "भास्करीटीकासमेता",
                "authors": {
                    "mula": "उत्पलदेवः",
                    "commentary": "अभिनवगुप्तः (विमर्शिनी)",
                    "subcommentary": "भास्करकण्ठः (भास्करी)"
                },
                "layers": {
                    "mulaLabel": "कारिका",
                    "commentaryLabel": "विमर्शिनी",
                    "subcommentaryLabel": "भास्करीटीका"
                },
                "adhikaras": [
                    {
                        "id": "jnanadhikara",
                        "number": "१",
                        "title": "ज्ञानाधिकारः",
                        "titleIast": "Jñānādhikāra",
                        "ahnikas": [
                            {
                                "id": "1-1",
                                "number": "१",
                                "title": "प्रथममाह्निकम् (उपोद्घातः)",
                                "titleIast": "Prathamam Āhnikam",
                                "karikaCount": 5,
                                "dataFile": "data/ipk-vimarsini/1-1.json",
                                "status": "published"
                            }
                        ]
                    }
                ]
            }
        ]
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
    OUT_CATALOG.write_text(json.dumps(catalog_data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Wrote {OUT_CATALOG}")
    print(f"Wrote {OUT_AHNIKA}")
    for s in sections:
        av_len = sum(len(b["text"]) for b in s["avataranika"])
        avt_len = sum(len(b["text"]) for b in s["avataranikaTika"])
        v_len = sum(len(b["text"]) for b in s["vimarsini"])
        b_len = sum(len(b["text"]) for b in s["bhaskari"])
        print(f"  {s['id']:18s} | av={len(s['avataranika']):2d} ({av_len:4d}c) | avTika={len(s['avataranikaTika']):2d} ({avt_len:4d}c) | vim={len(s['vimarsini']):2d} ({v_len:5d}c) | bha={len(s['bhaskari']):2d} ({b_len:5d}c)")


if __name__ == "__main__":
    build()
