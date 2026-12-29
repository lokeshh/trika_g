#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Embed sentence-by-sentence English translations directly inside
data/ipk-vimarsini/1-1.json (under each section's translations.en),
enriched with exact Sanskrit equivalents in parentheses (Devanagari)
for all 5 karikas, 12 avataranika sentences, and 213 vimarsini
sentences/verses in Chapter 1.1 (Jnanadhikara, 1st Ahnika — Upodghata).

Verifies exact 1-to-1 count matching against data/ipk-vimarsini/1-1.json.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CH_FILE = ROOT / "data" / "ipk-vimarsini" / "1-1.json"


def split_sentences(text: str):
    parts = re.split(r"(?<=[।॥?])\s+", text.strip())
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if out and (
            p in ("इति ।", "इति ॥", "इति", "।", "॥", "इत्यादि ।", "इत्यादि", "सत्यम्,", "सत्यम् ।")
            or len(p) <= 6
        ):
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out


TRANSLATIONS = {
    "mangala": {
        "verses": [],
        "avataranika": [],
        "vimarsini": [
            "Om (ओं)! Salutation (नमः) to Śiva (शिवाय), whose very body is consciousness (संविद्वपुषे).",
            "I bow (वन्दे) to that entire non-dual reality (तदद्वैतं निखिलम्), whose essence is Supreme Śiva and Śakti (परमशिवशक्त्यात्म), which—from its own luminous nature beyond appearances and full (निराभासात् पूर्णात् स्वरूपात् [पाठान्तरम्: निराशंसात्]), enjoying opening, expansion, closing, and repose (उन्मेषप्रसरणनिमेषस्थितिजुषः)—first causes to shine (पुरा भासयति) the awareness “I” (अहमिति), and then longs (तदनु आशास्ते) to divide (विभङ्क्तुम्) its own creative ray (निजकलाम्) into two branches (द्विशाखाम्). (१)",
            "It is a reflection of the supreme wisdom (विज्ञानप्रतिबिम्बकम्) of Śrī Somānandanātha (श्रीसोमानन्दनाथस्य), who stands like a pearl in the center (मध्यमुक्तामयस्थितेः) of the noble Tryambaka lineage (श्रीत्रैयम्बकसद्वंश).",
            "He who revealed (योऽभ्यधात्) that supremely pure treatise (यत्सुनिर्मलं शास्त्रम्) named Īśvarapratyabhijñā (ईश्वरप्रत्यभिज्ञाख्यम्), the means to the unsurpassed human goal that has no other witness (अनुत्तरानन्यसाक्षिपुमर्थोपायम्) (३)—I, Abhinavagupta (अभिनवगुप्तोऽहम्), his grand-disciple (तत्प्रशिष्यः), having learned it from the illustrious Lakṣmaṇagupta (श्रीमल्लक्ष्मणगुप्ततः बुद्ध्वा), compose this concise exposition of its aphorisms (करोम्येतां तत्सूत्रविवृतिं लघुम्). (४)",
            "In these aphorisms (सूत्रेष्वेतेषु), the author (ग्रन्थकारेण) has strung together (दृब्धम्) their purport through the Vṛtti (वृत्त्या तात्पर्यम्) and its analysis through the Ṭīkā (टीकया तद्विचारः); therefore (तस्मात्), for the sake of those of modest intellect (मन्दबुद्धीन् प्रति), I shall thoroughly explain the meaning of the aphorisms (सूत्रार्थं सम्यग्व्याख्यास्ये) in this way for the clear discernment of recognition (प्रत्यभिज्ञाविविक्त्यै). (५)",
            "Whether this proves helpful (एषा उपकारिणी स्यात्) everywhere to one of modest intellect (सर्वत्राल्पमतौ), or somewhere to one of great intellect (कुत्रापि सुमहाधियि), or not to anyone else at all (न वा अन्यत्रापि), at the very least it will benefit my own self (तु स्वात्मनि). (६)",
        ],
    },
    "1-1-1": {
        "verses": [
            "Having somehow attained (कथंचिदासाद्य) servitude to the Great Lord (महेश्वरस्य दास्यम्), and desiring to benefit humanity as well (जनस्याप्युपकारमिच्छन्), I establish (उपपादयामि) the recognition of Him (तत्प्रत्यभिज्ञाम्), which is the cause for attaining all riches/attainments (समस्तसंपत्समवाप्तिहेतुम्). (१.१.१)",
        ],
        "avataranika": [
            "The author (ग्रन्थकारः)—desiring to transmit into others (परत्र संचिक्रमयिषुः) the direct, personally realized absorption in the Supreme Lord (अपरोक्षमात्मदृष्टशक्तिकां परमेश्वरतन्मयताम्), and considering its accomplishment free from obstacles (अविघ्नेन तत्संपत्तिम्) when preceded by offering his own identity (स्वतादात्म्यसमर्पणपूर्वम्)—subordinates the purpose (प्रयोजनम् आसूत्रयति) to the reflective bowing toward the Lord’s supremacy (परमेश्वरोत्कर्षप्रह्वतापरामर्शशेषतया), with the intention of generating fitness for identity with the Supreme Lord (परमेश्वरतादात्म्ययोग्यतापादनबुद्ध्या):",
        ],
        "vimarsini": [
            "Here (इह), that humility (प्रह्वता) toward the Supreme Lord (परमेश्वरं प्रति) characterized by directing body, speech, and mind exclusively to Him (कायवाङ्मनसां तदेकविषयतानियोजनालक्षणा) is the meaning of salutation (नमस्कारस्य अर्थः).",
            "Such bowing is fitting (उचिता भवति) for a thoughtful, authoritative person (प्रामाणिकस्य) only if he perceives the supremacy (उत्कर्षं पश्येत्) of the one to be bowed to (नमस्करणीयस्य) over everything else (सर्वतः).",
            "Otherwise (अन्यथा), one who does not reflect on the reason (युक्तिम् अपरामृशतः) and rushes to bow even to what is not ultimate (अपरमार्थेऽपि नमस्कारोद्यतस्य) simply falls among ordinary worldly people (सांसारिकजनमध्यपातित्वमेव).",
            "As has been said (यथोक्तम्)—",
            "“Colored by attachment to limited knowledge (विद्यारागेण रञ्जिताः), they do not find the Supreme God (न विन्दन्ति परं देवम्).”",
            "so it is stated (इति).",
            "For so long as one is driven by the māyā-born powers of impure knowledge, attachment, and limited agency (मायीयाशुद्धविद्यारागकलासंचार्यमाणस्य), one remains a bound creature (पशुत्वमेव).",
            "Compared to what is lower (इतरापेक्षया तु), however, by having crossed several levels of the cosmic path (कतिपयाध्वोत्तीर्णतया), there may indeed be a relative eminence (समुत्कर्षोऽपि स्यात्).",
            "That has been said (तदुक्तम्)—",
            "“Who indeed (कस्य नाम), seeing with unartificial faculties Your unimpaired glory (करणैरकृत्रिमैः पश्यतस्तव विभूतिमक्षताम्), could out of error turn away from You (विभ्रमादवरतोऽपि त्वां व्युदस्य) and feel the desire to praise another (वरदस्तुतिस्पृहा)?”",
            "by the illustrious Vidyādhipati (श्रीमद्विद्याधिपतिना).",
            "We shall explain this in the Āgamakāṇḍa (आगमकाण्डे निरूपयिष्यामः).",
            "Therefore (तस्मात्), reflection on total supremacy (निखिलोत्कर्षपरामर्शनमपि) must also be accepted there (तत्र स्वीकार्यम्).",
            "Although for one upon whom firm divine grace has descended (आयातदृढेश्वरशक्तिपातस्य) this supreme state of Paramaśiva enters directly within the heart (स्वयमेवेयं परमशिवभूमिरभ्येति हृदयगोचरम्)—and no personal human effort accomplishes it here (न तु अत्र स्वात्मीयः पुरुषकारः कोऽपि निर्वहति), because all such effort, being māyā-born and like pitch darkness (मायामयत्वेनान्धतमसप्रख्यस्य), cannot serve as a means toward its opposite, the non-māyic pure light (अमायीयं शुद्धप्रकाशं प्रति उपायतानुपपत्तेः)—nevertheless, with a desire to bring that very form into the field of awareness for oneself and others through revelation and instruction (प्रख्योपाख्याक्रमेण स्वात्मपरावभासविषयभावजिगमिषया), it must be reflected upon with words such as “victory!” expressing unsurpassed eminence (निःशेषोत्कर्षविशेषाभिधीयिजयत्यादिशब्दानुवेधेन परामर्शनीयम्); hence in “salutation” (नमस्कारे) the sense of “victory” (जयत्यर्थः) is necessarily implied (आक्षेप्यः).",
            "Even when uttering the word “victory” (जयपदोदीरणेऽपि), a detached bystander who does not bow himself before one endowed with such supreme eminence (स्वात्मानमप्रह्वीकुर्वाणस्य तटस्थस्य) performs the utmost disservice to himself (परमनात्मोपकारित्वम्)—so salutation too must necessarily be included as implied by that supreme eminence (समुत्कर्षविशेषाक्षिप्त एव नमस्कारोऽवश्यमभ्यन्तरीकार्यः). By this reasoning (अनया युक्त्या), whenever either “victory” or “salutation” is explicitly stated (जय-नमस्कारैकतरप्रक्रमे), the implication of the other must necessarily be accepted (अन्यतरस्य अर्थाक्षिप्तता अवश्यमङ्गीकर्तव्या).",
            "For bowing, bending, remembering, meditating, and the like (वन्दन-नमन-स्मरण-प्रध्यानप्रभृतीनामपि), since their true essence is simply salutation and victory (नमस्कार-जयत्यर्थमात्रपरमार्थत्वात्), this very same path applies (इयमेव वर्तनी).",
            "Here, however (अत्र पुनः), the author has adopted a procedure (तादृक् प्रक्रम आश्रितः) in which both are directly expressed by their own explicit words (द्वयमपि स्वशब्दपरामृष्टमेव).",
            "This will become clear in the course of explaining the individual words (पदार्थव्याख्यानावसर एव प्रकटीभविष्यति).",
            "Using explicit words (स्वशब्दपरामर्शः) is justified for the benefit of all people (सर्वजनहितत्वाद्युक्तियुक्तः): it immediately reaches everyone’s heart (सर्वस्यैव झटिति हृदयंगमः), whereas what is merely implied (अर्थाक्षिप्तस्तु) reaches only a few, because the reflective awareness of the Speech-principle springing from inner intuition (स्वप्रतिभोदितवाक्तत्त्वावमर्शः) is lacking in most—and light devoid of reflective awareness of Speech is virtually non-light (वाक्तत्त्वावमर्शशून्यस्य प्रकाशस्याप्रकाशकल्पत्वात्).",
            "This will be clarified ahead (अग्रे स्फुटीभविष्यति).",
            "With this intention (अनेन अभिप्रायेण), avoiding well-worn strings of words like “victory” and “salutation” (प्रसिद्धजय-नमः-प्रभृतिशब्दशय्यानाश्लेषेण), the author followed this course (इमां सरणिम् अनुसरति स्म).",
            "Here (इह), whatever shines forth (यद्यत्किंचन स्फुरति) is purely the self-shining of the Lord to be described (वक्ष्यमाणेश्वररूपस्वात्मप्रथामात्रम्); and there, even the relation of cause and effect—such as means and end (उपायोपेयभावप्रभृतिः कार्यकारणभावोऽपि)—is genuinely real insofar as it shines (यथाप्रकाशं परमार्थभूत एव), because illumination cannot be denied (प्रकाशस्य अनपह्नवनीयत्वात्).",
            "As Bhaṭṭa Divākaravatsa says in the Vivekāñjana (भट्टदिवाकरवत्सो विवेकाञ्जने)—",
            "“And the illumination of entities (प्रकाशश्चैव भावानाम्)…”",
            "and so forth (इत्यादि),",
            "“…dissolves by the utterance of a curse (…शापोक्त्या विलीयते).”",
            "Even within that relation of cause and effect (तत्र कार्यकारणभावेऽपि), in some domain (क्वचित्) there shines the veil of another manifestation produced by entities kissed by the infinite circle of powers encompassed within the majesty of total freedom (परिपूर्णस्वातन्त्र्यलक्षणमाहेश्वर्यनान्तरीयकताक्रोडीकृतानन्तशक्तिचक्रचुम्बितभावभावितप्रथान्तरव्यवधानम्). That will be established as belonging to māyā (मायीयत्वेन स्थापयिष्यते)—splintered into hundreds of subdivisions like insentient and sentient (जडचेतनाद्यवान्तरभेदशतसंभिन्नः)—and it produces the entire appearance of worldly convention consisting of producer-produced and indicator-indicated relations (निष्पाद्यनिष्पादकभावज्ञाप्यज्ञापकभावावभासो लोकव्यवहाररूपः).",
            "Where, however (यत्र तु), the sole cause (निबन्धनम्) is the unobstructed self-illumination possessed of the unsurpassed power of pure self-manifestation (शुद्धस्वात्मरूपप्रथात्मकानुत्तरशक्तिशालिनिरर्गलस्वात्मप्रकाशः), devoid of any veil of māyā-born other manifestation (मायीयप्रथान्तरव्यवधानवन्ध्यः)—there the cause is that very Lord Himself (तस्यैव भगवतः कारणत्वम्).",
            "And this is the final, fifth special divine act characterized as grace (अनुग्रहलक्षणोऽन्त्यः पञ्चमः पारमेश्वरः कृत्यविशेषः), which brings about the supreme human goal (परपुरुषार्थप्रापकः), since ultimate liberation depends upon it (तन्निबन्धनत्वात् परमार्थमोक्षस्य).",
            "For release taught in other systems (अन्यत्रत्यो हि अपवर्गः) is freedom from something, not from everything (कुतश्चिन्मुक्तिः, न सर्वतः)—hence we shall call it a mere semblance of the supreme good (निःश्रेयसाभास इति वक्ष्यामः).",
            "Now this second relation of cause and effect (द्वितीयः कार्यकारणभावः)—being distinct from the familiar worldly causality proven by positive and negative concomitance (लौकिकान्वयव्यतिरेकसिद्धप्रसिद्धकार्यकारणभावविलक्षणत्वात्), not clearly apprehended (स्फुटेन रूपेणासंचेत्यमानः), whose reality can only be inferred from the occasional manifestation of its effect (कादाचित्कवस्तुसद्भावोन्नेयपरमार्थः), wondrous through the unfolding of sovereignty characterized by doing the utterly difficult (अतिदुर्घटकारित्वलक्षणैश्वर्यविजृम्भाभाविताद्भुतभावः), and hard to attain even through hundreds of wishes to remove the beginningless, dark-cloud-like veil over self-luminosity (प्रथमकोटिसंभावनाशून्यकालिकाकारस्वप्रकाशावरणनिराकरणमनोरथशतदुष्प्रापः)—is indicated with the particle cit signifying indescribability by the word “somehow” (कथंचित्), i.e., through some means brought about solely by the Lord through worship of the guru who is non-different from the Lord (परमेश्वराभिन्नगुरुचरणसमाराधनेन परमेश्वरघटितेनैव).",
            "As has been said (यथोक्तम्)—",
            "“The connection is exceedingly difficult to accomplish (संबन्धोऽतीव दुर्घटः)…”",
            "so it is stated (इति).",
            "“Having attained” (आसाद्य) means: having reached fully on all sides (आ समन्तात् परिपूर्णरूपतया सादयित्वा) and brought to unobstructed fitness for self-enjoyment (स्वात्मोपभोगयोग्यतां निरर्गलां गमयित्वा). By this much (इयता), as one who has known what is to be known (विदितवेद्यत्वेन), his qualification to compose a treatise for the sake of others is shown (परार्थे शास्त्रकरणे अधिकारो दर्शितः); otherwise it would be mere deception (अन्यथा प्रतारकतामात्रमेव स्यात्).",
            "By the prior temporal suffix (-ktvā), immediate sequence is intended (पौर्वकाल्येन सामनन्तर्यम् अत्र विवक्षितम्).",
            "Otherwise, once the impressions of all māyā-born impurities were completely wiped out (मायीयमलकलापसंस्कारप्रक्षये), how could instructing others be possible (कथं परोपदेशः शक्यक्रियः)?",
            "Indeed, there are officeholders within the womb of māyā such as Viṣṇu and Brahmā (मायागर्भाधिकारिणो विष्णुविरिञ्चाद्याः); even above them are those stationed in Mahāmāyā—both pure and impure—namely Mantras, Mantreśvaras, and Mantramaheśvaras (मन्त्र-तदीश-तन्महेशात्मानः); and even among the pure are Śrī Sadāśiva and the rest (शुद्धा अपि श्रीसदाशिवप्रभृतयः).",
            "Yet they become lords only through droplets of His sovereignty (यदीयैश्वर्यविप्रुड्भिरीश्वरीभूताः). That Lord is the Great Lord (महेश्वरः), whose ultimate essence is unbroken light, bliss, and freedom (अनवच्छिन्नप्रकाशानन्दरूपस्वातन्त्र्यपरमार्थः); by the word “servitude” to Him (तस्य ‘दास्यम्’ इत्यनेन), the author indicates the greatness of the fruit of establishing recognition of Him (तत्प्रत्यभिज्ञोपपादनस्य महाफलत्वम् आसूत्रयति).",
            "A servant (दासः) is one to whom the Master grants everything desired (दीयते अस्मै स्वामिना सर्वं यथाभिलषितम्); by the state of being such (“servitude” — तस्य भावः), fitness for the Lord’s own freedom is expressed (परमेश्वररूपस्वातन्त्र्यपात्रता उक्ता).",
            "By “of humanity / of any born being” (जनस्य — यः कश्चित् जायमानः), the author shows that here there is no restriction regarding who is qualified (अधिकारिविषयो नात्र कश्चिन्नियमः); for whoever attains this shining forth of essential nature (यस्य यस्य इदं स्वरूपप्रथनम्) gains the supreme fruit (तस्य महाफलम्), because shining forth itself is the ultimate fruit (प्रथनस्यैव परमार्थफलत्वात्) and cannot be obstructed by supposed obstacles (प्रतिबन्धकसंमतैरप्रतिबन्धनीयत्वात्)—by the rule that what has shone cannot be unshone (न हि प्रथितमप्रथितम्).",
            "That has been stated (तदुक्तम्) — so it is (इति).",
            "By “of humanity” (जनस्य)—meaning afflicted by ceaseless birth and death (अनवरतजननमरणपीडितस्य)—he declares them worthy of help as objects of compassion (कृपास्पदतया उपकरणीयत्वमाह).",
            "The word api (“also” — अपिशब्दः), revealing his own non-difference from them (स्वात्मनः तदभिन्नतामाविष्कुर्वन्), rules out any room for another purpose for himself beyond securing others’ welfare (परार्थसंपत्त्यतिरिक्तप्रयोजनान्तरावकाशं पराकरोति), since he is already full (पूर्णत्वेन).",
            "Helping others (परार्थः) truly counts as a purpose (प्रयोजनं भवत्येव), because it possesses the definition of a purpose (तल्लक्षणत्वात्); there is no divine curse saying only self-interest is a purpose and not others’ welfare (न हि अयं दैवशापः स्वार्थ एव प्रयोजनं न परार्थ इति). Even self-interest, if it lacked that definition, would not be a purpose (अतल्लक्षणत्वे अप्रयोजनत्वात्): whatever is primarily aimed at as to be accomplished, and hence impels one to action, is a purpose (संपाद्यत्वेन अभिसंहितं क्रियासु प्रयोजकं तत्प्रयोजनम्).",
            "That is precisely why, even in dualist systems (भेदवादेऽपि), to show that God’s creation and the like have the welfare of others as their sole purpose (ईश्वरस्य सृष्ट्यादिकरणे परार्थ एव प्रयोजनम्), the creator of Nyāya (न्यायनिर्माणवेधसा) defined it thus—",
            "“That object aiming at which a person acts (यमर्थमधिकृत्य पुरुषः प्रवर्तते) is the purpose (तत् प्रयोजनम्).”",
            "so it is stated (इति).",
            "With “desiring” (इच्छन्), using the present participle (शत्रा), he shows that the fruit aimed at by desire is the cause of undertaking action (इच्छाविषयीकृतस्य फलस्य प्रवृत्तौ हेतुत्वम्).",
            "And we shall show (दर्शयिष्यामः) that the power of will (इच्छाशक्तिः), by its nature of swelling progressively higher (उत्तरोत्तरमुच्छूनस्वभावतया), culminates in the power of action (क्रियाशक्तिपर्यन्तीभवति).",
            "The prefix upa (उपशब्दः) means proximity (समीपार्थः); hence bringing humanity close to the attributes of the Supreme Lord (जनस्य परमेश्वरधर्मसमीपताकरणम्) is the fruit here (अत्र फलम्).",
            "Therefore (अत एव) he says “all” (समस्त):",
            "for when Lordship is attained (परमेश्वरतालाभे), all attainments—flowing forth as its outpouring (समस्ताः संपदः तन्निःष्यन्दमय्यः)—are already accomplished (संपन्ना एव), just like a treasure of jewels when Mount Rohaṇa is gained (रोहणलाभे रत्नसंपद इव).",
            "For one deprived of the supreme reality of his own Self (प्रमुषितस्वात्मपरमार्थस्य), what use is gaining anything else (किम् अन्येन लब्धेन)? And for one who has attained that supreme reality (लब्धतत्परमार्थस्यापि), nothing else remains to be desired (तदन्यत् नास्ति यद् वाञ्छनीयम्).",
            "As the author himself has said (यदुक्तं ग्रन्थकृतैव)—",
            "“For those rich in the wealth of devotion (भक्तिलक्ष्मीसमृद्धानाम्), what else is there to pray for (किमन्यदुपयाचितम्)? And for those poor in it (एनया वा दरिद्राणाम्), what else is there to pray for?”",
            "In this way (इत्येवम्),",
            "by the genitive compound (षष्ठीसमासेन) the purpose is stated (प्रयोजनमुक्तम्), while by the bahuvrīhi compound (बहुव्रीहिणा तु) the means is indicated (उपायः सूच्यते).",
            "The “attainment” (संपत् — सिद्धिः तथात्वप्रकाशः) of “all” (समस्तस्य) external and internal, existent and non-existent things like blue and pleasure (भावाभवरूपस्य बाह्याभ्यन्तरस्य नीलसुखादेः)—its complete “acquisition” (सम्यग् अवाप्तिः — विमर्शरूढिः)—is itself the “cause” (हेतुः) in that recognition (तत्प्रत्यभिज्ञायाम्). Indeed, it is right through investigating clearly shining cognitions of blue, pleasure, and the like (स्फुटतरभासमाननीलसुखादिप्रमान्वेषणद्वारेणैव) that the attainment of the ultimate knowing subject is taught here (पारमार्थिकप्रमातृलाभ इह उपदिश्यते).",
            "As he says elsewhere (यदाह अन्यत्र)—",
            "“The fulfillment (कृतार्थता) of the fragmented reflective awareness ‘this’ (इदमित्यस्य विच्छिन्नविमर्शस्य) is its repose in its own nature (स्वस्वरूपे विश्रान्तिः)—and that is the awareness ‘I am’ (विमर्शः सोऽहमित्ययम्).”",
            "so it is stated (इति).",
            "And in the same place (तथा तत्रैव)—",
            "“The repose of light in itself (प्रकाशस्यात्मविश्रान्तिः) is declared to be I-hood (अहंभावो हि कीर्तितः); and that very repose—from stopping all dependence on others (सर्वापेक्षानिरोधतः)—is called freedom (स्वातन्त्र्यम्), agency (कर्तृत्वम्), and supreme Lordship (मुख्यमीश्वरतापि च).”",
            "so it is stated (इति).",
            "By this much (इयता), the doubt that this means is exceedingly difficult (उपाये अतिदुर्घटत्वाशङ्का) is dispelled (पराकृता).",
            "As he will state at the end (यदन्ते निरूपयिष्यति)—",
            "“Easy to accomplish is this new path (सुघट एष मार्गो नवः).” (४.३.१६)",
            "so it is stated (इति).",
            "“Of Him” (तस्य — महेश्वरस्य), “recognition” (प्रत्यभिज्ञा) means turning-back knowledge/illumination directed toward one’s own Self (प्रतीपमात्माभिमुख्येन ज्ञानं प्रकाशः).",
            "Pratīpa (“turning back” — प्रतीपम्) is used because the shining of one’s own Self was never previously unexperienced (स्वात्मावभासो न अननुभूतपूर्वः), being unbroken luminosity (अविच्छिन्नप्रकाशत्वात्); rather, solely by His own power (तच्छक्त्यैव) it appears as though interrupted and conceptualized (विच्छिन्न इव विकल्पित इव लक्ष्यते)—this will be explained (इति वक्ष्यते).",
            "Recognition (प्रत्यभिज्ञा) consists in synthesizing what was formerly known and what is now shining (भातभासमानरूपानुसन्धानात्मिका), like knowing an object standing before one through synthesis: “this is that very Caitra” (स एवायं चैत्रः). In ordinary life too (लोकेऽपि), when someone previously known specifically (“his son, with such qualities and form”) or at least generally is encountered again, the cognition animated by re-identification (प्रतिसन्धिप्राणितं ज्ञानम्) is called recognition (प्रत्यभिज्ञा)—as in “he has been introduced/recognized to the king” (नृपं प्रति प्रत्यभिज्ञापितोऽयम्).",
            "Here too (इहापि), when the Lord—whose nature of full power is known from tradition, Purāṇas, Siddhāntas, Āgamas, inference, and so forth (प्रसिद्धपुराणसिद्धान्तागमानुमानादिविदितपूर्णशक्तिस्वभावे ईश्वरे)—stands directly before one as one’s own Self (स्वात्मन्यभिमुखीभूते), the re-identifying cognition arises (तत्प्रतिसन्धानेन ज्ञानमुदेति): “Indeed, I am that very Lord (नूनं स एव ईश्वरोऽहम्)!”",
            "“I establish that very [recognition]” (तामेनाम् ‘उपपादयामि’ इति).",
            "Upapatti (उपपत्तिः) means possibility (संभवः): “I bring about (संपादयामि) its possibility through effective motivating activity (तत्समर्थाचरणेन प्रयोजकव्यापारेण).”",
            "For (तथा हि) it is indeed already possible (संभवति तावद् असौ), being unbroken luminosity (अविच्छिन्नप्रकाशत्वात्); establishing it (उपपादनम्) consists solely in removing the power of māyā deemed to obstruct it (निरोधकाभिमतमायाशक्तिसमपसारणमात्रमेव).",
            "Since in the attainment of recognition there is no division between self and other (स्वपरविभागाभावे), any agent-centered distinction requiring the middle voice is impossible (कर्त्रभिप्रायादि असंभाव्यम्)—hence the active voice (परस्मैपदप्रयोगः) is used.",
            "Thus the syntactical construction of the verse (अत्र श्लोके योजना) is: “Having somehow attained servitude to the Great Lord—the cause of gaining all riches—and causing humanity too somehow to attain recognition of Him (आसाद्य प्रापय्य), desiring their benefit consisting in servitude to the Great Lord, I establish that very recognition of Him, the cause for attaining all riches.”",
            "In “having attained” (आसाद्य), two causative meanings are understood by repetition (आवृत्तियोजने द्वौ णिचौ).",
            "In such detailed exposition (इयति व्याख्याने), the author of the Vṛtti (वृत्तिकृता) did not invest effort (भरो न कृतः), since he explained only the general purport (तात्पर्यव्याख्यानात्).",
            "As has been said (यदुक्तम्)—",
            "“[In the Vṛtti,] whose sole business is uncovering the condensed wording of the aphorisms (संवृतसौत्रनिर्देशविवृतिमात्रव्यापारायाम्).”",
            "so it is stated (इति).",
            "The author of the Ṭīkā (टीकाकारेणापि), intent only on commenting on the Vṛtti (वृत्तिमात्रं व्याख्यातुमुद्यतेन), did not touch upon this (नेदं स्पृष्टम्); our effort, however, is directly upon explaining the aphorisms themselves (अस्माकं तु सूत्रव्याख्यान एव उद्यमः)—hence it has been analyzed and explained in detail (विभज्य व्याख्यातम्).",
            "The same holds everywhere (एवं सर्वत्र).",
            "Thus by this single verse (अनेन श्लोकेन) the subject matter (अभिधेयम्), purpose (प्रयोजनम्), purpose of the purpose (तत्प्रयोजनम्), its further purpose (तत्प्रयोजनम्), specification of the qualified reader (अधिकारिनिरूपणम्), and the relation of guru-lineage (गुरुपर्वक्रमः संबन्धः) have all been shown (दर्शितम्).",
            "Specifically (तथा हि): the meaning explained as “all riches/attainments” (समस्तसंपल्लक्षणो व्याख्यातोऽर्थः)—which earlier was the cause of merit and demerit, the root of saṃsāra (पूर्वं पुण्यपापादौ संसारमूलकारणे हेतुः)—is itself recognized through this treatise (स एव प्रत्यभिज्ञायते अनया). By this instrumental etymology (करणव्युत्पत्त्या), the means (उपायः) toward the transcendent path (लोकोत्तरमार्गं प्रति) is determined (निर्णीतः)—thus sovereignty characterized by accomplishing the utterly difficult (अतिदुर्घटकारित्वलक्षणमैश्वर्यम्)—",
            "“new path” (मार्गों नवः, ४.३.१६)",
            "—hinting at what will be expounded at the end of the treatise (शास्त्रान्ते निरूपयिष्यमाणं सूचयता), the author displays the means as the subject matter (उपायः दर्शितः अभिधेयत्वेन). That is why (अत एव)",
            "“Indeed, for insentient beings…” (तथा हि जडभूतानाम्, १.१.४)",
            "—another verse will follow beginning thus (श्लोकान्तरं भविष्यति).",
            "The immediate purpose (प्रयोजनम्) is knowledge of the means to recognition (प्रत्यभिज्ञोपायज्ञानम्); its purpose (तस्य प्रयोजनम्) is recognition itself (प्रत्यभिज्ञानम्); and the purpose of that (तस्यापि प्रयोजनम्) is the shining forth of supreme sovereignty consisting in all riches (समस्तसंपल्लक्षणपारमैश्वर्यैकरूपप्रथनम्)—beyond which there is nothing at all, not even in the tiniest fraction (ततः परं नास्त्येव अंशांशिकयापि), since it is the ultimate end of everything (सर्वपर्यन्तफलत्वात्).",
            "As I myself have said in my hymns (यदुक्तं मयैव स्तोत्रे)—",
            "“The fruit of actions or injunctions (फलं क्रियाणामथवा विधीनाम्), O Lord, is in the end solely identity with You (पर्यन्ततस्त्वन्मयतैव देव); as for those who seek some other fruit here (फलेप्सवो ये पुनरत्र), their foolish state is merely an endless regress (मूढा स्थितिः स्यादनवस्थयैव).”",
            "so it is stated (इति).",
            "He will express this (एतद् वक्ष्यति)—",
            "“Placing one’s foot firmly here…” (तदत्र निदधत्पदम्, ४.३.१६)",
            "—in those two quarter-verses (इति पादद्वयेन).",
            "By “of humanity” (जनस्य), the qualified person (अधिकारी) is indicated (दर्शितः).",
            "Which he will conclude with (यत् निगमयिष्यति)—",
            "“ever entering within” (अनिशमाविशन्, ४.३.१६)",
            "so it is stated (इति).",
            "By “somehow” (कथंचित्), the lineage of gurus (गुरुपर्वक्रमः) is shown.",
            "He will say (वक्ष्यति)—",
            "“as declared by the great guru (महागुरुभिरुच्यते स्म) in the Śivadṛṣṭi treatise (शिवदृष्टिशास्त्रे यथा)”",
            "(४.३.१६)",
            "so it is stated (इति).",
            "Thus, by encapsulating every topic to be recognized (प्रत्यभिज्ञातव्यसमस्तवस्तुसंग्रहणेन), this sentence serves as the statement of topics (उद्देशरूपम्) and the summary proposition (प्रतिज्ञापिण्डात्मकम्); the middle section sets out the reasons and so on (मध्यग्रन्थस्तु हेत्वादिनिरूपकः); and—",
            "“Thus revealed by me” (इति प्रकटितो मया, ४.३.१६)",
            "—the final verse is the conclusion (अन्त्यश्लोको निगमनग्रन्थः). Thus this entire treatise has the five-membered form of an inference aimed at enlightening others (पञ्चावयवात्मकमिदं शास्त्रं परव्युत्पत्तिफलम्).",
            "The author’s view that the Nyāya procedure has validity within the realm of māyā (नैयायिकक्रमस्यैव मायापदे पारमार्थिकत्वम्) will become clear in sections like—",
            "“action, relation, universal…” (क्रियासंबन्धसामान्य, २.२.१)",
            "—and similar topic listings (इत्यादिषु उद्देशेषु प्रकटीभविष्यति); such is the purport of the text (ग्रन्थस्य तात्पर्यम्).",
            "A noble person (सुजनः), familiar with worldly lords (लौकिकेश्वरपरिचितः), reveals humanity to the Lord as endowed with the virtues of a loyal servant (अनुजीविगुणसंपन्नम्), and reveals the Lord to humanity as endowed with approachability and other royal virtues (आभिगामिकादिगुणगणसंपन्नम्)—all this meaning is indicated generally by the genitive compound “recognition of Him” (तस्य प्रत्यभिज्ञा इति षष्ठीसमासेन).",
            "Moreover, at the very moment of hearing this verse (एतच्छ्लोकाकर्णनसमये), disciples attain identity with the Supreme Lord (परमेश्वरतादात्म्यमेव उपजायते) through the sequence of internalizing its meaning (एतदर्थसंक्रमणक्रमेण).",
            "Indeed (तथा हि): on hearing “of humanity” (जनस्य), [the qualified disciple thinks]: “We are those very beings tormented by birth and death (जननमरणपीडिताः) and not excluded from eligibility (अपर्युदस्तवृत्तयश्च); desiring to benefit us (अस्माकमुपकारमिच्छन्), having attained servitude to the Great Lord (महेश्वरस्य दास्यमासाद्य), he establishes that recognition, the cause of all riches (समस्तसंपत्समवाप्तिहेतुं तत्प्रत्यभिज्ञामुपपादयति); and hence we have indeed attained that recognition (तत्प्रत्यभिज्ञामेवंभूतां वयं प्राप्ता एव)!” Thus—",
            "—in the qualified person (अधिकारिणि), the treatise’s meaning transfers like reflection in a mirror (शास्त्रार्थस्य बिम्बप्रतिबिम्बवत् संक्रान्तिः): the third or second person of imperatives and optatives (लोड्लिङादीनां प्रथमपुरुषार्थः) culminates in the first person (उत्तमपुरुषार्थे पर्यवस्यति), not with aloof indifference (न तु ताटस्थ्येन); otherwise there would be no difference in understanding between the qualified and the unqualified (अधिकार्यनधिकारिणोः प्रतिपत्तौ विशेषाभावप्रसङ्गात्).",
            "Just as in Ayurveda, when the sentence “Let those desiring health take myrobalan — take it!” (आरोग्यकामाः शिवां सेवन्तां सेवध्वम्) transfers into the qualified listener as “let us take it” (सेवामहै) at the second stage (द्वितीयकक्ष्यासंक्रान्तौ), already at the third stage (तृतीयकक्ष्यायामेव) he regards the wealth of health—though still belonging to the future (भाविकोटिपतितामपि पुरुषार्थसंपत्तिम्)—as already made his own through entering his timeless true nature (अकालकलितस्वरूपानुप्रवेशेन स्वात्मीकृताम्), gaining the conviction of fullness in the vast, beautiful reflective awareness of consciousness (विततसंवित्सुन्दरपरामर्शे पूर्णताभिमानप्रतिलम्भात्); whereas another person, not being so, is unqualified, his state being mere indifference (अन्यस्य तु अनधिकारिता ताटस्थ्यप्राणा).",
            "Let this rest—it is a digression and exceedingly profound (तदास्ताम् अवान्तरमेतत् अतिगहनं च); this stands established (स्थितमेतत्).",
            "By this verse (एतेन श्लोकेन), turning the disciples toward the Lord (विनेयानामीश्वरसांमुख्यम्) and setting forth the purpose and the like (प्रयोजनादिप्रतिपादनम्) are accomplished (क्रियते). (इति)",
        ],
    },
    "upodghata-mangala": {
        "verses": [],
        "avataranika": [],
        "vimarsini": [
            "We always praise (वयं सर्वदा स्तुमः) that Śiva (तं शिवम्), whose supreme vibration (यस्य परं स्पन्दनम्) in manifesting the boundless multitude of entities (अनन्तभावसंभारभासने) serves as the very introduction (उपोद्घातायते).",
        ],
    },
    "1-1-2": {
        "verses": [
            "With respect to the Great Lord (महेश्वरे)—the agent (कर्तरि), the knower (ज्ञातरि), eternally established (आदिसिद्धे) in His own Self (स्वात्मनि)—who that is not insentient (अजडात्मा कः) could perform either negation (निषेधं वा) or proof/establishment (सिद्धिं वा)? (१.१.२)",
        ],
        "avataranika": [
            "Objection (ननु): “The existence of the Lord must indeed be proved (ईश्वरस्य सिद्धिरेव कर्तव्या)!”",
            "What is this “proof / establishment” (केयं सिद्धिः)?",
            "Certainly not origination (न तावत् उत्पत्तिः), because He is eternal (नित्यत्वात्).",
            "Nor do authors of treatises like Īśvarasiddhi bring about His creation (नापि ईश्वरसिद्धिकारादयस्तस्योत्पत्तिं विदधते).",
            "If you say proof means making Him known (ज्ञप्तिः सिद्धिरिति चेत्)—for one of uninterrupted luminosity (अनवच्छिन्नप्रकाशस्य), any “establishment” consisting of illumination produced by pramāṇa is wholly useless (प्रमाणव्यापारोपाधेयप्रकाशात्मकसिद्ध्यनुपयोग एव).",
            "Objection (ननु): “How can His light be said to be uninterrupted (अनवच्छिन्नस्तदीयः प्रकाश इति कथमेतत्)? For in the shining of blue or pleasure (नीलसुखादिप्रकाशे), where is His shining (तत्प्रकाशः कुतः)?",
            "And still less in their non-shining—deep sleep, swoon, and the like (तदप्रकाशेऽपि सुप्तमूर्छादौ नितराम्)! Or even if the Lord is self-luminous (स्वप्रकाशेऽपि वा ईश्वरे), what has happened to knowing subjects that pramāṇa should be useless for them (प्रमातॄणां किं वृत्तम्)?” Anticipating this doubt (इत्याशङ्क्याह), the author says:",
        ],
        "vimarsini": [
            "Here (इह), who (कः), with respect to what sort of Lord (कीदृशे ईश्वरे), and by what sort of pramāṇa (कीदृशेन प्रमाणेन), could perform either proof—in the form “He exists” (अस्तीति ज्ञानलक्षणां सिद्धिम्)—or negation—in the form “He does not exist” (नास्तीति ज्ञानलक्षणं निषेधम्)?",
            "If you answer “the knowing subject (प्रमाता),” then who is that very subject (स एव कः)?",
            "Is he the insentient body and the like (देहादिर्जडः), or something other than that designated by words like “Self” (तदन्यो वा कश्चित् आत्मादिशब्दवाच्यः)?",
            "And is that other self-luminous by nature or not (सोऽपि स्वप्रकाशस्वभावो वा न वा)?",
            "If he is the insentient body and the like (देहादिर्जडः), then being unestablished even in himself (स्वात्मनि असिद्धः), what proof could he accomplish elsewhere (परत्र कां सिद्धिं कुर्यात्)? And a non-self-luminous soul too is simply insentient, sharing the exact same fate (आत्मापि अस्वप्रकाशो जड एव तत्तुल्ययोगक्षेमः).",
            "If you say he is self-luminous by nature (स्वप्रकाशस्वभावः), in what form of his own does he shine (कीदृशेन स्वेन रूपेण भाति)?",
            "[Variant K.S.S.: आभाति] If merely as static, bare consciousness (परिनिष्ठितसंविन्मात्ररूपेण), then neither the differentiation of cognitions (संविदां भेदनम्) nor the unification of differentiated cognitions through inner synthesis (भेदितानां च अन्तरनुसन्धानेन अभेदनम्) would be possible. Therefore he shines as free and self-luminous (स्वतन्त्रस्वप्रकाशात्मतया); and shining thus, what sort of Lord could he prove or negate (कीदृशमीश्वरं साधयेत् निषेधेत् वा)?",
            "If you say “one whose nature is agent and knower” (कर्तृज्ञातृस्वभावम्)—why, the knowing subject himself is precisely of that nature! Who else could that be (स प्रमातैव तथाभूतः, कोऽन्यः सः)?",
            "Objection (ननु): “Omnipotence and omniscience (सर्वकर्तृत्वसर्वज्ञत्वे) do not belong to the [limited] knowing subject!” Reply: the word “all” (सर्वशब्दार्थः) does not alter the intrinsic nature of knowing and acting (ज्ञातृकर्तृत्वयोः स्वरूपं न भिनत्ति); for even on the dualist view (भेददर्शनेऽपि), the Lord’s eternal knowledge, desire, and effort (ईश्वरज्ञानचिकीर्षायत्नादेर्नित्यस्य) receive no added excellence from an object that is not their cause (विषयेण अकारणभूतेन अनाधेयातिशयत्वात्).",
            "If you say “being an object consists simply in being brought to illumination” (प्रकाशमानतानयनमेव विषयत्वम्)—that is improper for something of non-luminous nature (अप्रकाशस्वभावस्य तथात्वमनुचितम्), as we shall explain (इति वक्ष्यामः).",
            "And if the object itself is luminous by nature (प्रकाशमानस्वभावत्वे), then it is wholly immersed in light itself (सर्वात्मना प्रकाश एव निमग्नः)—so in the ultimate reality “light shines” (प्रकाशः प्रकाशते), what division remains between omniscient and non-omniscient (कः सर्वज्ञासर्वज्ञविभागः)? Even pramāṇa must be challenged on whether it is established or unestablished (सिद्धत्वासिद्धत्वाभ्यां पर्यनुयोज्यम्)—and so too “proof” itself (एवं सिद्धिरपि)!",
            "Therefore (तस्मात्), taking up as its body the entity regarded as an object (विषयाभिमतं वस्तु शरीरतया गृहीत्वा), it is the Self alone that shines without interruption (विच्छेदशून्यः आत्मैव प्रकाशते)—shining even in deep sleep (सुषुप्तमपि प्रति प्रकाशत एव), otherwise memory upon waking would be impossible (अन्यथा स्मृत्ययोगात्); because light is eternal with no cause for interruption (नित्यत्वात् विच्छेदहेतोरभावेन), because it shines with respect to other subjects too (अन्यप्रमात्रपेक्षया प्रकाशमानत्वात्), and because the division between self-subject and other-subject will be shown to be His own māyā-born creation (स्वपरप्रमातृविभागस्य तत्सृष्टस्य मायीयत्वेन वक्ष्यमाणत्वात्).",
            "And He is free (स चायं स्वतन्त्रः).",
            "And His freedom (स्वातन्त्र्यं च अस्य) consists in differentiating within non-difference (अभेदे भेदनम्) and unifying what is differentiated through inner synthesis (भेदिते च अन्तरनुसन्धानेन अभेदनम्)—this we shall explain in many ways (बहुप्रकारं वक्ष्यामः).",
            "That very freedom (एतदेव) is His supreme Lordship, His principal, bliss-filled form (पारमेश्वर्यं मुख्यमानन्दमयं रूपम्)—hence the author first says “agent” (कर्तरि).",
            "Then, to analyze that very freedom (तदेव स्वातन्त्र्यं विभज्य वक्तुम्), he adds “knower” (ज्ञातरि).",
            "For action itself is inherently of the nature of flowering knowledge (ज्ञानपल्लवस्वभावैव हि क्रिया)—as will be said (इति वक्ष्यते).",
            "Hence “with respect to the agent and knower” (कर्तरि ज्ञातरि) says as much as “free in all actions and omnipotent” (सर्वक्रियास्वतन्त्रे सर्वशक्तिके).",
            "This very nature is the essence of consciousness (संवित्स्वभावता).",
            "When spoken of merely as “consciousness” (संविदिति उच्यमाना), however, since being conceptualized it touches the realm of knowable objects (विकल्प्यत्वेन प्रमेयतां स्पृशन्ती), it is created and not ultimate consciousness (न परमार्थसंवित्)—this we shall explain (इति वक्ष्यामः).",
            "Even saying “the Great Lord is the agent and knower” (कर्ता ज्ञाता च महेश्वरः) would incur the same defect (स एव प्रकार आपतेत्); hence, as far as possible to avoid the blemish of demeaning Him to objecthood (प्रमेयभूमिकापादनन्यक्कारकलङ्कपरिहारः), He is referred to using the locative case expressing an already established reality (भूतविभक्त्या निर्देशः कृतः).",
            "Indeed, at the time of instruction (उपदेशावसरे), that objecthood cannot be avoided in every way (सर्वात्मना परिहर्तुमशक्या).",
            "By “in His own Self” (स्वात्मनि)—i.e., in His own imperishable nature (स्वस्मिन् अनपायिरूपे स्वभावे)—the Vaiśeṣika and other doctrines of an insentient self (वैशेषिकाद्यभिमतजडात्मवादः) are refuted (निरासः).",
            "“Eternally established” (आदिसिद्धे) means of uninterrupted luminosity (अविच्छिन्नप्रकाशे).",
            "“In the Great Lord” (महेश्वरे): this very thing is great Lordship (माहेश्वर्यम्)—ascending to the highest peak of knowerhood and agency as uninterrupted luminosity (अनवच्छिन्नप्रकाशत्वेन ज्ञातृकर्तृत्वधारोपारोहः).",
            "“Who that is not insentient” (अजडात्मा): let the Vaiśeṣika and others, whose self is insentient (जड आत्मा), try to prove the Lord (सिद्धिं करोतु ईश्वरविषयाम्), and let the Sāṅkhya and others negate Him (अन्यस्तु सांख्यादिर्निषेधम्)! Even the Sāṅkhya, by taking knowledge—whose nature is illuminating objects (विषयावभासनरूपं ज्ञानम्)—to be a property of the intellect (बुद्धिधर्मम्), actually ends up holding an insentient self (आत्मानं वस्तुतो जडमेव उपैति). An insentient self, lacking even a trace of light’s freedom in itself (स्वात्मन्यपि दुर्लभप्रकाशस्वातन्त्र्यलेशः), is as powerless as a stone (पाषाण इव) to prove or negate anything. Nor is this fitting for a non-insentient self (नापि अजडात्मनः उचितम्): for he would prove his Self only if it appeared newly without having shone before (अभिनवत्वेन भासमानः पूर्वं न भासते)—and if it did not shine before (अनाभासनं चेत्), it would be insentient (जडतैव)!",
            "And he would negate it only if it does not shine (यदि न प्रकाशते)—which again makes it insentient (तथा च जडः)! Neither is possible for an insentient self, nor for a non-insentient one. Therefore (तस्मात्), the illumination of pots and the like is simply the light of consciousness (संवित्प्रकाश एव घटादिप्रकाशः), not something independently real (न त्वसौ स्वतन्त्रः कश्चित् वास्तवः); and light itself is the Self (प्रकाश एव च आत्मा). Hence, just as causal action cannot operate upon Him (कारकव्यापारवत्), so too pramāṇa cannot operate upon Him (प्रमाणव्यापारोऽपि न)—since self-luminosity, like eternity, is already present in Him (नित्यत्ववत् स्वप्रकाशत्वस्यापि तत्र भावात्). (१)",
        ],
    },
    "1-1-3": {
        "verses": [
            "But out of delusion (किंतु मोहवशात्), with respect to this Self that is seen yet unrecognized (अस्मिन्दृष्टेऽप्यनुपलक्षिते), this recognition (इयं प्रत्यभिज्ञा) is revealed (उपदर्श्यते) through disclosing His powers (शक्त्याविष्करणेन). (१.१.३)",
        ],
        "avataranika": [
            "Objection (ननु): “If neither causal action nor pramāṇa can operate upon the Lord (कारकव्यापारः प्रमाणव्यापारश्च यदि ईश्वरे न संभवति), then what sort of activity is this that you meant by saying ‘I cause recognition’ (प्रत्यभिज्ञापयामि इति यो व्यापार उक्तः स कतमः)?” Anticipating this doubt (इत्याशङ्क्याह), the author says:",
        ],
        "vimarsini": [
            "That Self whose nature is the Lord (स ईश्वरस्वभाव आत्मा) certainly shines (प्रकाशते तावत्); and because of His freedom (स्वातन्त्र्यात्), there is no form in which He does not shine (न केनचिद्वपुषा न प्रकाशते). He shines as non-light (अप्रकाशात्मनापि) and as light (प्रकाशात्मनापि); within light, wholly as light (सर्वथा प्रकाशात्मना) or partially (भागशो वा); and in partial shining, as excluding all (सर्वस्य व्यतिरेकेण) or not excluding all (अव्यतिरेकेण वा), excluding some (कतिपयस्य व्यतिरेकेण) or not excluding some (अव्यतिरेकेण वा), or containing the fullness of all the aforementioned modes (उक्तप्रकारपूर्णतया वा)—thus these are seven modes (सप्त प्रकाराः).",
            "Of these, the first mode is the manifestation of the insentient (जडोल्लासः), the last is the Supreme Śiva (परमशिवात्मा), and the middle ones are the appearances of bound beings (जीवाभासाः). That very power of the Lord is called Māyā, the deluder (भगवतो माया विमोहिनी नाम शक्तिः). Because of it, even though the Self continuously shines as light (प्रकाशात्मतया सततमवभासमानेऽपि), through partial non-shining (भागेन अप्रकाशनवशात्) it remains “unrecognized” (अनुपलक्षिते)—not fully taken to heart (सर्वथा हृदयंगमीभावमप्राप्ते)—and therefore does not produce the causal efficacy accomplished by manifesting fullness (पूर्णतावभासनसाध्यामर्थक्रियामकुर्वति). In order to establish that special conviction of fullness (तत्पूर्णतावभासनात्मकाभिमानविशेषसिद्धये), the “recognition” (प्रत्यभिज्ञा) previously explained is displayed (प्रदर्श्यते). How (कथम्)?",
            "By “disclosing” (आविष्करणेन — प्रदर्शनेन) His power of seeing and acting (दृक्क्रियात्मिकायाः शक्तेः), well known as belonging to the Lord (ईश्वरनिष्ठत्वेन प्रसिद्धायाः)—since effects achieved through conviction cannot be accomplished without establishing that conviction (अभिमानसाध्यार्थक्रियाणां तदभिमानसिद्ध्या विना असिद्धेः). And He gives an illustration (दृष्टान्तं दर्शयति)—",
            "“even by those various prayers…” (तैस्तैरप्युपयाचितैः, ४.३.१७)",
            "so it is stated (इति).",
            "What is meant is this (एतदुक्तं भवति): this is neither a causal operation (न कारकव्यापारः) nor a knowledge-producing operation (नापि ज्ञापकव्यापारः) upon the Lord; rather, it is solely the removal of delusion (मोहापसारणमात्रमेतत्)—since pramāṇas serving conventional practice rest solely in that much (व्यवहारसाधनानां प्रमाणानां तावत्येव विश्रान्तेः).",
            "In the inference “this pot is in front of me because it is directly perceived” (घटोऽयमग्रगः प्रत्यक्षत्वात्), the pot is not made known by the inference—it is already shining through perception (प्रत्यक्षेणैव प्रकाशमानत्वात्), otherwise the reason would be unestablished in the subject (पक्षे हेत्वसिद्धेः); solely delusion is removed (केवलं मोहमात्रमपसार्यते).",
            "And both this delusion and its removal (यश्चायं मोहस्तदपसारणं च) are solely the unfolding of the Lord Himself (भगवत एव विजृम्भामात्रम्), and nothing beyond that (न तु अधिकं किंचित्)—as stated and to be stated again (इत्युक्तं वक्ष्यते च). (२)",
        ],
    },
    "1-1-4": {
        "verses": [
            "Indeed (तथा हि), insentient beings (जडभूतानाम्) have their grounding (प्रतिष्ठा) resting in the living subject (जीवदाश्रया); and knowledge and action (ज्ञानं क्रिया च) are held to be (मतम्) the very life (जीवनम्) of living beings (भूतानां जीवताम्). (१.१.४)",
        ],
        "avataranika": [
            "Objection (ननु): “Among the multitude of visible entities (परिदृश्यमाने भावराशौ), whose power is being disclosed, and to whom (किमीया शक्तिराविष्क्रियते कं च प्रति)?”",
            "In insentient things (जडानां तावत्), there is no power of knowledge (न ज्ञानात्मिका शक्तिः); and even the power of action, whose life is freedom (क्रियात्मिकापि स्वातन्त्र्यप्राणा), is impossible for them since they lack freedom (स्वातन्त्र्यव्यपगमात् असंभावनाभूमिरेव). Accordingly, some hold that expressions like “the chariot moves” (रथो गच्छति) are merely figurative (उपचारं प्रतिपन्नाः), and proving convention is not fitting for the insentient (न च जडान्प्रति व्यवहारसाधनमुचितम्). On the other hand, if both apply to non-insentient living beings (अजडजीवज्जनताधिकारेण), then the hope “the Self of everything is the Great Lord” (सर्वस्य स्वात्मा महेश्वरः) is pushed very far away (दूरतरं विप्रकर्षिता प्रत्याशा)! Anticipating this (तदेतद् आशङ्क्य), the author explains (निरूपयति):",
        ],
        "vimarsini": [
            "The phrase “indeed” (तथा हि) signals the start of a logical demonstration (युक्त्युपक्रमं द्योतयति)—meaning “just look!” (दृश्यतां किल).",
            "Others say “thus” (तथा) indicates what is to be proved (साध्यं सूच्यते) and “for” (हि) the reason (हेतुः)—meaning the thesis at hand is now introduced as dependent on proof (प्रकृतं साध्यं हेतुसिध्यायत्तमुपक्रम्यते).",
            "Or tathā means “by that” (तेन) held in mind—i.e., by the treatise about to be remembered and explained in that way, since all this is reasonable (स्मर्यमाणेन ग्रन्थेन यस्मात् सर्वमेतद् युक्तम्).",
            "Here, to begin with (इह तावत्), the multitude of entities exists precisely as it is reflected upon (भावराशिर्यथा विमृश्यते तथा अस्ति), because existence arises by relying on reflective awareness rooted in light (अस्तित्वस्य प्रकाशं शरणीकुर्वतः विमर्शमाश्रित्य समुन्मेषात्). If an entity were unreflected upon (अविमृष्टं हि वस्तु), what answer could be given when challenged “why is it neither blue, nor yellow, nor existent, nor non-existent?” (तन्न नीलं न पीतं न सत् न असदिति कुतः इति पर्यनुयोगे किमुत्तरं स्यात्)?",
            "Therefore (तेन), whatever is uncontradictedly reflected upon, in whatever way and to whatever extent (यद् यथा यावत् अवाधितं विमृश्यते), exists precisely in that way and to that extent (तत् तथा तावत् अस्ति). Hence even substance, action, relation, and the like (द्रव्यक्रियासंबन्धादयः), though extended in space, time, and form (देशकालाकारविततात्मानोऽपि), are ultimately real in unity (एकत्वेन परमार्थसन्तः)—as will be said in:",
            "“Action, relation, universal…” (क्रियासंबन्धसामान्य, २.२.१)",
            "—and so on (इत्यादिना). Thus this vast universe (विततमपि इदं विश्वम्), ascending to concise reflection (संक्षेपविमर्शदशाधिरोहे), exists in only two forms: insentient and living (जडं जीवच्च द्वयरूपेण अस्ति).",
            "Among these, even insentient things, when reflected upon (जडा अपि विमृश्यमानाः), are not independent (न स्वतन्त्राः); for being reflected upon (विमृश्यमानता) is not a property resting in themselves (न स्वशरीरविश्रान्तो धर्मः), or else they would cease to be insentient (जडत्वाभावप्रसङ्गात्)—we say “blue shines to me, blue is known by me” (मम नीलं भाति मया नीलं ज्ञायते).",
            "Those “insentient beings” (जडभूतानाम्)—though essentially consciousness (चिन्मयत्वेऽपि), made insentient by the Lord’s power called māyā (मायाख्यया ईश्वरशक्त्या जाड्यं प्रापितानाम्)—have their “grounding” (प्रतिष्ठा — तत्प्रमात्राभिमुख्येन अवस्थानम्) by relying on the “living” knowing subject (जीवन्तं प्रमातारमाश्रित्य). Thus insentient things do not exist separately (जडा नाम न पृथक् सन्ति).",
            "As the author himself has said (यथोक्तं ग्रन्थकृतैव)—",
            "“Thus, virtually non-existent in themselves (एवमात्मन्यसत्कल्पाः), these insentient things belong solely to light (प्रकाशस्यैव सन्त्यमी जडाः); light alone is one (प्रकाश एवैकः), with its own forms as self and other (स्वात्मनः स्वपरात्मभिः).”",
            "so it is stated (इति).",
            "Only that can be called real in itself (स्वात्मना सन्) whose form shines unconditioned by anything else (अन्यानुपहितं रूपं चकास्ति)—and there is nothing called insentient that is unconditioned by light (न च भारूपानुपहितं जडं नाम किञ्चित्). Hence, “power is disclosed to the insentient” (शक्तिराविष्क्रियते जडान्प्रति) is wholly untenable (निरुत्थानमेव).",
            "As for the others known as “living” (ये अन्ये जीवन्त इति प्रसिद्धाः), their body, vital breath, subtle body, and void (शरीरप्राणपुर्यष्टकशून्याकारः) are themselves insentient (तावत् जडा एव)—so what need be said of them (तेषामपि किमुच्यते)?",
            "Therefore (अत एव), that reality adhering to which pot, body, vital breath, pleasure, and their absence shine (घटशरीरप्राणसुखतदभावरूपं यल्लग्नं भाति) is the true essence of the living soul (जीवरूपभूतं सत्यम्); and although at first glance it appears manifold (आपाते बहुत्वं भाति), that is solely due to the adjuncts of insentient knowables, body, and the like (जडात्मकवेद्यशरीराद्युपाधेः).",
            "Hence that multiplicity is non-ultimate (अपारमार्थिकम्), because of mutual dependence (अन्योन्याश्रयात्): souls become distinct through distinction of insentient bodies (जीवा हि जडभेदात् भेदभागिनः), and insentient bodies become distinct through distinction of souls (जडाश्च जीवभेदात् — “एतद्देहोऽयम् एतद्वेद्योऽयम्”); whereas differences among blue, yellow, and other objects (नीलपीतादिभावभेदास्तु), being bound to the knowing subject (प्रमातृसंलग्नतया), merely ascend the stage of difference (भेदभूमिमेव परमधिरूढाः).",
            "What of that (किं तेन)?",
            "Thus non-difference among living souls is indeed accomplished (जीवानामभेद एव संपन्नः)—so we have “the living knowing subject” (जीवन् प्रमाता).",
            "Living (जीवनम्) means being the agent of life (जीवनकर्तृत्वम्), and that consists of knowledge and action (ज्ञानक्रियात्मकम्): whoever knows and acts is said to live (यो हि जानाति च करोति च स जीवति).",
            "Therefore this knowing subject (अयं प्रमाता), by being endowed with the powers of knowledge and action (ज्ञानक्रियाशक्तियोगात्), must be termed the Lord (ईश्वर इति व्यवहर्तव्यः), like the Lord celebrated in the Purāṇas and Āgamas (पुराणागमादिप्रसिद्धेश्वरवत्). Even without relying on those scriptures (तदप्रसिद्धावपि), sovereignty—whose nature is possessing the powers of knowledge and action toward all objects (सर्वविषयज्ञानक्रियाशक्तिमत्त्वस्वभावमेव ऐश्वर्यम्)—is established solely from connection with them in general (तन्मात्रानुबन्धित्वादेव सिद्धम्). In artificial worldly lords such as kings too (कल्पितेश्वरे राजादौ), we grasp this invariant rule (व्याप्तिग्रहणात्): whoever knows and acts in a given domain is Lord of that domain, like a king (यो यावति ज्ञाता कर्ता च स तावति ईश्वरो राजेव), since knowing and acting without Lordship contradict their very nature (अनीश्वरस्य ज्ञातृत्वकर्तृत्वे स्वभावविरुद्धे). And the Self knows and acts everywhere (आत्मा च विश्वत्र ज्ञाता कर्ता च)—thus recognition is established (सिद्धा प्रत्यभिज्ञा)!",
            "Those very innate powers of knowledge and action (ज्ञानक्रियाशक्ती एव स्वाभाविक्यौ)—when the sprout of difference has not yet emerged (अप्ररूढभेदोन्मेषे)—are Sadāśiva and Īśvara (सदाशिवेश्वरौ); when difference sprouts generally (सामान्यतः प्ररोहे), they are vidyā and kalā (विद्याकले); and when it sprouts specifically (विशेषतः प्ररोहे), they appear as the organs of knowledge and action (बुद्धिकर्मेन्द्रियगण इव भविष्यति). “Insentient” means non-living (अजीवन्तः), and others are “living” (जीवन्तः)—thus it appears at first glance (आपाते भाति), not at the level of pure consciousness (न तु संविदापाते भाति);",
            "by “of living beings” (जीवताम्), moving conscious subjects alone are indicated in this way (जङ्गमा एव अमी इत्थं निर्दिष्टाः). (३)",
        ],
    },
    "1-1-5": {
        "verses": [
            "Of those two (तत्र), knowledge (ज्ञानम्) is self-established (स्वतः सिद्धम्); action (क्रिया), abiding in the body (कायाश्रिता सती), can be perceived even by others (परैरप्युपलक्ष्येत), and by it another’s knowledge is inferred/surmised (तयान्यज्ञानमूह्यते). (१.१.५)",
        ],
        "avataranika": [
            "Objection (ननु): “How indeed are knowledge and action themselves established (ज्ञानक्रिये एव कथं सिद्धे), on the basis of which the convention of Lordship is being proved (यत ऐश्वर्यव्यवहारः प्रसाध्यते)?” To remove this doubt (इति शङ्कां शमयितुमाह), the author says:",
        ],
        "vimarsini": [
            "“I know, I knew, and I shall know” (अहं जानामि, मया ज्ञातं, ज्ञास्यते च)—this thing called knowledge (इदं ज्ञानं नाम) rests solely in self-luminous I-awareness (स्वप्रकाशाहंपरामर्शपरिनिष्ठितमेव); what else need be inquired about there (किं तत्र अन्यत् विचार्यते)? For if it did not shine (तदप्रकाशे), the entire universe would be pitch darkness (विश्वम् अन्धतमसं स्यात्)—or even that darkness would not exist (तदपि वा न स्यात्)! Even a child experiences repose in light (बालोऽपि हि प्रकाशविश्रान्तिमेव संवेदयते).",
            "That has been said (तदुक्तम्)—",
            "“By what, my dear, could one know the Knower (विज्ञातारमरे केन विजानीयात्)?” (बृ. २.४.१४)",
            "so it is stated (इति).",
            "If He were denied (तन्निह्नवे), what question and what answer could even exist (कः प्रश्नः, किम् उत्तरं च स्यात्)? Moreover, within “I know” (जानामि इत्यन्तः), there shines a dynamic impulse/effort (संरम्भयोगोऽपि भाति), by which the form “I know” attains conscious nature—unlike an utterly insentient quality such as whiteness (अत्यन्तजडात् शुक्लादेर्गुणात् चित्स्वभावतामभ्येति). And that dynamic reflective impulse (स च संरम्भो विमर्शः) is the power of action (क्रियाशक्तिर्भवति).",
            "As has been said by our revered parameṣṭhin Śrī Somānandapāda (अस्मत्परमेष्ठिश्रीसोमानन्दपादैः)—",
            "“Even at the time of grasping a pot and the like (घटादिग्रहकालेऽपि), that which knows the pot is action (घटं जानाति सा क्रिया).”",
            "so it is stated (इति).",
            "Therefore, the inner power of action (आन्तरी क्रियाशक्तिः), just like knowledge (ज्ञानवदेव), is self-established and self-luminous (स्वतः सिद्धा स्वप्रकाशा). That very power, moving outward by its own force through vital breath, subtle body, and physical body (प्राणपुर्यष्टकक्रमेण शरीरमपि संचरमाणा), takes the form of pulsation and external activity (स्पन्दनरूपा व्यापारात्मिका) and becomes an object of pramāṇas like perception even in the realm of māyā (मायापदेऽपि प्रमाणस्य प्रत्यक्षादेर्विषयः).",
            "Apprehended in association with another’s body and the like (परशरीरादिसाहित्येन अवगता), it reveals its own nature as consisting of knowledge (स्वं स्वभावं ज्ञानात्मकमवगमयति). Yet knowledge never shines as “this” (न च ज्ञानम् इदन्तया भाति), for “thisness” is insentience (इदन्ता हि अज्ञानत्वम्); nor can one thing shine truly as another (न च अन्यद्वस्तु अन्येन वपुषा भातं भातं भवेत्). That knowledge simply shines (तत् ज्ञानं भात्येव), and whatever shines is the very body of “I” (भाति च यत् तदेव अहमित्यस्य वपुः)—so even “another’s knowledge” is one’s own Self (परज्ञानमपि स्वात्मैव)! “Otherness” belongs solely to the adjuncts of body and the like (परत्वं केवलम् उपाधेर्देहादेः); and when examined, even that adjunct is not other than the Self (स चापि विचारितो यावत् न अन्यः). Hence the entire multitude of knowing subjects (विश्वः प्रमातृवर्गः) is in ultimate reality one single knowing subject—that very Self (परमार्थत एकः प्रमाता स एव अस्ति)!",
            "That has been said (तदुक्तम्)—",
            "“…light alone exists (प्रकाश एवास्ति), with its own forms as self and other (स्वात्मनः स्वपरात्मभिः).”",
            "so it is stated (इति).",
            "Therefore, from “Lord Sadāśiva knows” (भगवान् सदाशिवो जानाति) down to “even a worm knows” (क्रिमिरपि जानाति), there is one single knowing subject (एक एव प्रमाता)—thus omniscience belongs by consequence to the knowing subject (फलतः सर्वज्ञत्वं प्रमातुः).",
            "The exact same must be said of agency (एवं कर्तृत्वेऽपि वाच्यम्).",
            "As declared by our parameṣṭhin in the Śivadṛṣṭi (अस्मत्परमेष्ठिभिः शिवदृष्टौ)—",
            "“The pot knows by my Self (घटो मदात्मना वेत्ति), and I know by the pot’s Self (वेद्म्यहं च घटात्मना); I know by Sadāśiva’s Self (सदाशिवात्मना वेद्मि), or He knows by mine (स वा वेत्ति मदात्मना). Knowing His own Self through manifold entities (नानाभावैः स्वमात्मानं जानन्), Śiva Himself abides (आस्ते स्वयं शिवः).”",
            "and so forth (इत्यादि).",
            "By saying “is surmised” (ऊह्यते), the author shows that knowledge can never genuinely be an object of knowledge (ज्ञानस्य प्रमेयत्वं न निर्वहति)—otherwise he would have said “is inferred” (अनुमीयते).",
            "Thus, those whose path of awareness has not been clouded by the dust-storm of logicians’ disputes (तार्किकप्रवादपांसुपातधूसरीभावो न वृत्तोऽस्मिन् संवेदनपथे), knowing by this much alone that their own Self is the Lord (इयतैव आत्मानमीश्वरं विद्वांसः) and immersing pots, bodies, vital breaths, pleasure, and their absence right within Him (घटशरीरप्राणसुखतदभावान् तत्रैव निमज्जयन्तः), become directly absorbed in the Lord (ईश्वरसमाविष्टा एव भवन्ति).",
            "Hence this is an Upodghāta (उपोद्घातः — introduction/foundation).",
            "Upa means near one’s own Self (आत्मनः समीपे), like a chisel-strike (टङ्कवत्) by which excellence in the form of recognizing the Lord is struck/impressed and brought to rest (ईश्वरप्रत्यभिज्ञानलक्षण उत्कर्षो हन्यते विश्राम्यते येन); indeed, this much alone is the purport of the entire treatise (एतावदेव अस्य ग्रन्थस्य तात्पर्यम्).",
            "For another reason too, this is an Upodghāta (ततोऽपि अयम् उपोद्घातः):",
            "briefly and concisely (उपांशु अविततं कृत्वा), right at the very top/opening of the treatise (उत् — शास्त्रस्य ऊर्ध्व एव), delusion regarding the object of knowledge is struck down and removed by it (हन्यते अपसार्यते प्रमेयविषयो व्यामोहो येन).",
            "Or, since √han also means “to go / to know” (गत्यर्थत्वाद्वा हन्तेर्ज्ञानमर्थः), it is that by which the object of knowledge is known (ज्ञायते प्रमेयं येन).",
            "Some, however, restrict that meaning of √han to “going” only in the expression “he goes to a woman” (गतिं स्त्रियं गच्छति इति एतद्विषयमेव हन्त्यर्थमाहुः).",
            "Thus, simply by steadying contemplation on the meaning of these four verses (श्लोकचतुष्टयार्थभावनादार्ढ्यादेव), Supreme Śiva is attained (लभ्यते परमशिवः).",
            "May all be auspicious (इति शिवम्)! (४)",
            "Thus ends the Introduction (उपोद्घातः), the First Āhnika (प्रथममाह्निकम् ॥ १ ॥), in the Jñānādhikāra (ज्ञानाधिकारे) of the Śrī Pratyabhijñāvimarśinī (श्रीप्रत्यभिज्ञाविमर्शिन्याम्) composed by the illustrious Ācārya Abhinavagupta (श्रीमदाचार्याभिनवगुप्तविरचितायाम्), who received instruction from Ācārya Lakṣmaṇagupta, disciple of Ācārya Utpaladeva (श्रीमदाचार्योत्पलदेवशिष्यश्रीमदाचार्यलक्ष्मणगुप्तदत्तोपदेश).",
        ],
    },
}


def main():
    ch = json.loads(CH_FILE.read_text(encoding="utf-8"))
    for s in ch["sections"]:
        sid = s["id"]
        assert sid in TRANSLATIONS, f"Missing section {sid}"
        tr = TRANSLATIONS[sid]

        assert len(tr["verses"]) == len(s["verses"]), (
            f"{sid}: verses mismatch {len(tr['verses'])} != {len(s['verses'])}"
        )

        av_sents = []
        for b in s["avataranika"]:
            if b["type"] == "prose":
                av_sents.extend(split_sentences(b["text"]))
        assert len(tr["avataranika"]) == len(av_sents), (
            f"{sid}: avataranika mismatch {len(tr['avataranika'])} != {len(av_sents)}"
        )

        vim_items = []
        for b in s["vimarsini"]:
            if b["type"] in ("verse", "colophon"):
                vim_items.append(b["text"])
            elif b["type"] == "prose":
                vim_items.extend(split_sentences(b["text"]))
        assert len(tr["vimarsini"]) == len(vim_items), (
            f"{sid}: vimarsini mismatch {len(tr['vimarsini'])} != {len(vim_items)}"
        )

        tr = TRANSLATIONS[sid]
        s.setdefault("translations", {})["en"] = tr

    ch.setdefault("translationNotes", {})["en"] = (
        "Faithful sentence-by-sentence English translation of the kārikās, avataraṇikās, and Vimarśinī "
        "of Jñānādhikāra 1st Āhnika (1.1), with equivalent Sanskrit terms in parentheses."
    )
    CH_FILE.write_text(json.dumps(ch, ensure_ascii=False, indent=2), encoding="utf-8")
    total_v = sum(len(t["verses"]) for t in TRANSLATIONS.values())
    total_a = sum(len(t["avataranika"]) for t in TRANSLATIONS.values())
    total_vim = sum(len(t["vimarsini"]) for t in TRANSLATIONS.values())
    paren_count = len(re.findall(r"\([^)]*[\u0900-\u097F][^)]*\)", json.dumps(TRANSLATIONS, ensure_ascii=False)))
    print(f"Updated {CH_FILE} with embedded translations.en")
    print(f"1-to-1 VERIFIED: {total_v} kārikās, {total_a} avataraṇikā sentences, {total_vim} vimarśinī items ({total_v+total_a+total_vim} total)")
    print(f"Parenthetical Sanskrit glosses added: {paren_count}")


if __name__ == "__main__":
    main()
