"""Toriteny / explanation / comfort generator — pure template assembly.

No external LLM. The structure (Fampidirana → Famakafakana → Fampiharana →
Famaranana) is assembled from Malagasy homiletic templates, filled with the
passage requested by the user (a single verse OR a range like Lioka 15:11-24)
and the verses found by the semantic search engine.

The `toriteny` intent produces a long, ~15-minute sermon: an extended
introduction, a multi-movement exposition that walks through the passage, several
elaborated application points, and a full closing prayer.
"""
from __future__ import annotations

import math
from typing import Optional

from collections import Counter

from ml import config
from ml.text_utils import MALAGASY_STOPWORDS, find_reference, keywords, words

from ..runtime import Runtime
from .search import lookup_passage, match_book, semantic_search

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]

_REQUEST_WORDS = frozenset(
    """
    toriteny lahateny manaova manorena omeo mila hazavao manazava fanazava fanazavana
    inona dikan dikany hevitra hevitry hevitr mampahery fampaherezana ampaherezo drafitra
    teboka anaovy momba mikasika andinin andininy teny aho hanao hitory mitory mba avy amin
    """.split()
)

# ---- Malagasy template banks (authentic homiletic phrasing) ---------------
_OPENINGS = [
    "Ry havana malala ao amin'i Kristy Tompontsika,",
    "Ry rahalahy sy anabavy ao amin'ny finoana,",
    "Ry vahoakan'Andriamanitra malala,",
    "Deraina anie ny Tompo! Ry mpianakavin'ny finoana,",
]

_THEME_REFLECT = [
    "amin'izao fotoana hanokafantsika ny tenin'Andriamanitra izao dia tian'ny Fanahy Masina ho fantatsika lalindalina kokoa ny «{subject}».",
    "samy mitondra fanontaniana ao am-po isika rehetra mikasika ny «{subject}», ary ny Soratra Masina irery no manome valiny mahafa-po.",
    "tsy kabary fotsiny no hataontsika androany, fa fandinihana ny tenin'Andriamanitra mikasika ny «{subject}» izay manova ny fiainantsika.",
]

_PASSAGE_INTRO = [
    "Ny andinin-teny fototra dinihintsika androany dia ny {sref}, izay vakiantsika teo aloha.",
    "Hifantoka manokana amin'ny hafatry ny {sref} isika amin'ity fotoana ity.",
    "Ny faharetan'ny fandinihantsika dia avy ao amin'ny {sref}.",
]

_AIM = [
    "Aoka isika hanokatra ny fontsika, fa tsy ny saintsika ihany, mba handraisantsika izay tian'ny Tompo holazaina amintsika.",
    "Andeha isika handinika izany amin'ny fanetren-tena, miandry ny fanazavan'ny Fanahy Masina.",
    "Aza avela handalo fotsiny ity teny ity, fa aoka izy hamboly fiovana ao anatintsika.",
]

_MOVEMENT_TITLES = [
    "Ny toe-javatra naseho",
    "Ny lesona lalina",
    "Ny antso ho amin'ny fiainana",
    "Ny fanantenana atolotra",
    "Ny fiainana vaovao ao amin'i Kristy",
]

_MOVE_INTRO = [
    "Hojerentsika ary izao ny {sref}. Tsy kisendrasendra ny voalaza eto, fa misy hafatra avy amin'Andriamanitra ho antsika.",
    "Mitohy ny fandinihantsika ao amin'ny {sref}. Diniho akaiky izay lazain'ny Soratra Masina amintsika.",
    "Tonga amin'ny {sref} isika izao. Eto no hita mazava kokoa ny hevitr'Andriamanitra.",
]

_EXPOUND = [
    "Raha banjinintsika akaiky ity andalana ity, dia hitantsika fa ny hoe «{snip}» dia mampiseho ny fomba fijerin'Andriamanitra ny «{subject}». Tsy ny ivelany no jereny fa ny fo.",
    "Eto isika dia ampianarina fa ny «{subject}» dia tsy vokatry ny herin'olombelona fa fanomezana avy amin'Andriamanitra. Izany no antony tokony hanetren-tena sy hangataka ny fahasoavany.",
    "Maro amintsika no mahatsapa fa sarotra ny mankatò. Nefa ity teny ity dia manome toky fa momba antsika Andriamanitra, ka ny fahalemem-panahiny no mitarika antsika amin'ny fibebahana.",
    "Tsy fampianarana ho an'ny olon-kafa ity, fa antso mivantana ho antsika tsirairay. Ny «{subject}» dia tokony hiseho amin'ny atao, fa tsy amin'ny teny ihany.",
    "Tsarovy fa eo anatrehan'Andriamanitra masina isika. Ny hoe «{snip}» dia manaitra antsika tsy hanamaivana ny fahotana fa hibebaka marina sy hiverina aminy.",
    "Raha jerena lalindalina kokoa, dia tsy momba ny olona iray ihany ity teny ity, fa mitaona antsika rehetra handinika ny fifandraisantsika amin'Andriamanitra sy amin'ny namana.",
    "Ny hafatra ato amin'ny hoe «{snip}» dia mampahatsiahy antsika fa lehibe lavitra noho ny fahotantsika ny famindram-pon'Andriamanitra, ka tsy misy tokony ho kivy na ho very fanantenana.",
]

_CONTEXT = [
    "Isan'andro isika dia tojo zava-tsarotra sy fanontaniana maro. Ny Soratra Masina anefa dia loharano tsy mety ritra ahitantsika tari-dalana sy hery vaovao.",
    "Velona ao anatin'izao tontolo manakorontana izao isika, kanefa ny tenin'Andriamanitra no vatolampy tsy mihozongozona iankinantsika.",
]

_REFLECT = [
    "Eritrereto ange ny tenanao ho ao anatin'ity tantara ity e! Raha ianao no tao, inona no ho nataonao? Matetika isika no mitovy amin'ny olona voalaza eto nefa tsy mahatsapa izany.",
    "Misy fanontaniana tokony hapetraka amin'ny tenantsika: mino marina ve isika fa mahatoky izay nampanantenain'Andriamanitra? Ny finoana tsy miteraka asa dia finoana maty.",
    "Tsy mora foana ny làlam-pinoana. Misy fotoana isika mahatsapa ho lavitra an'Andriamanitra, kanefa eo foana ny fitiavany miandry sy miantso antsika hiverina.",
    "Tsy tantara fahiny fotsiny ity teny ity fa teny mivantana mamaly ny zava-misy iainantsika androany. Aoka isika hihaino amim-panajana.",
]

_CROSSREF = [
    "Mifanaraka tsara amin'izany ny voalazan'ny {ref} hoe: «{text}»",
    "Ankatoavin'ny Soratra Masina hafa koa izany, araka ny {ref}: «{text}»",
    "Hampahatsiahivin'ny {ref} antsika fa: «{text}»",
    "Hamafisin'ny tenin'Andriamanitra ao amin'ny {ref} izany: «{text}»",
]

_APP_INTRO = [
    "Tsy ampy ny mahalala; ilaina ny mampihatra. Koa ahoana no ampiharantsika izao tenin'Andriamanitra izao eo amin'ny fiainantsika?",
    "Izany anefa dia mitaky valiny avy amintsika. Inty misy teboka vitsivitsy hampiharana izao fampianarana izao:",
]

_APPLY = [
    "Mandiniha tena: aiza no misy anao eo anatrehan'Andriamanitra androany mikasika ny «{subject}»? Aza hamaivanina ny feon'ny Fanahy Masina miantso anao.",
    "Ataovy zava-dehibe ny vavaka sy ny famakiana ny Soratra Masina isan'andro, fa amin'izany no hampatanjaka ny finoanao sy hanovan'Andriamanitra ny fonao.",
    "Mamelà heloka tahaka ny namelan'Andriamanitra anao. Aza tazonina ny lolompo, fa avelao handeha izany, dia hahita fiadanam-po ianao.",
    "Aoka ny fiainanao hampiseho ny fitiavan'i Kristy amin'ny manodidina anao, indrindra amin'izay mahantra, kivy, ary very làlana.",
    "Miverena amin'ny Ray raha mbola lavitra ianao; tsy mitsahatra miandry anao Izy, ary efa vonona handray anao indray amim-pifaliana.",
    "Aza menatra ny hijoro ho vavolombelon'i Kristy eo amin'ny fianakavianao sy ny fiaraha-monina misy anao.",
    "Manolora tena hanompo ao am-piangonana sy hanampy ny mahantra, fa amin'izany no anehoanao fa velona ny finoanao.",
]

_RECAP = [
    "Mba hofintinina, ry havana, ity tenin'Andriamanitra ity dia nampianatra antsika momba ny «{subject}». Hitantsika ny fahamarinana, ny antso, ary ny fanantenana atolotry ny Tompo.",
    "Raha tsorina, dia tena nasehon'Andriamanitra tamintsika androany ny «{subject}», ary nantsoiny isika hiaina izany amin'ny finoana.",
]

_EXHORT = [
    "Koa aoka isika tsy ho mpihaino fotsiny, fa ho mpankatò. Raisontsika am-pifaliana ny fahasoavana, ary aoka isika handeha araka ny Fanahy.",
    "Aza avela ho hadinontsika rahampitso izay re androany. Ento miainga avy eto ny fanapahan-kevitra hanaraka an'i Kristy bebe kokoa.",
]

_PRAYER = (
    "Andeha hivavaka isika. Ry Andriamanitra Ray be famindram-po ô, misaotra Anao izahay "
    "noho ny teninao izay fanilo amin'ny tongotray sy fanazavana amin'ny lalanay. Mangataka izahay "
    "mba hampihatra izao fahamarinana izao eo amin'ny fiainanay andavanandro. Ampio izahay hanana "
    "finoana mafy, fitiavana marina, ary fanantenana velona. Vimbino amin'ny herin'ny Fanahy Masina, "
    "ka aoka ny anaranao no homem-boninahitra. Amin'ny anaran'i Jesosy Kristy Tomponay no anaovanay izao. Amena."
)


# --------------------------------------------------------------------------
def _pick(bank: list[str], seed: int) -> str:
    return bank[seed % len(bank)]


def _snippet(text: str, n: int = 14) -> str:
    w = text.split()
    return " ".join(w[:n]) + ("…" if len(w) > n else "")


def _seg_ref(seg: list[dict]) -> str:
    if not seg:
        return ""
    book, ch = seg[0]["book"], seg[0]["chapter"]
    if len(seg) == 1:
        return f"{book} {ch}:{seg[0]['verse']}"
    return f"{book} {ch}:{seg[0]['verse']}-{seg[-1]['verse']}"


def _split_passage(passage: list[dict], n: int = 3) -> list[list[dict]]:
    if len(passage) <= 1:
        return [passage] if passage else []
    n = min(n, len(passage))
    size = math.ceil(len(passage) / n)
    return [passage[i : i + size] for i in range(0, len(passage), size)]


# Narrative filler words that are not good sermon "subjects".
_EXTRA_STOP = frozenset(
    """
    hoy nisy nony avy tonga nanao nanana nilaza niteny reny rainy aho ianao izy izao
    izany rehefa tamin taminy aminy tao teo ireo dia ary fa hoe sady nefa anie indray
    lehilahy lehibe zandriny zokiny olona
    """.split()
)


def _infer_subject(passage: list[dict]) -> str:
    """Pick the strongest meaningful word in the passage as the sermon subject."""
    text = " ".join(v["text"] for v in passage)
    toks = [
        w
        for w in words(text)
        if len(w) >= 5 and w not in MALAGASY_STOPWORDS and w not in _EXTRA_STOP
    ]
    if not toks:
        return ""
    word, _ = Counter(toks).most_common(1)[0]
    return word


def _topic_string(message: str) -> str:
    kws = [w for w in keywords(message, limit=8) if w not in _REQUEST_WORDS]
    return " ".join(kws[:4]).strip()


def _resolve_passage(rt: Runtime, message: str) -> list[dict]:
    ref = find_reference(message)
    if not ref:
        return []
    book_text, chapter, v_start, v_end = ref
    slug = match_book(rt, book_text)
    if not slug:
        return []
    return lookup_passage(rt, slug, chapter, v_start, v_end)


# --- TORITENY (long, ~15 min) ---------------------------------------------
def _build_toriteny(key, passage, supporting, subject, seed):
    sections: list[dict] = []

    def add(name, paragraphs, points=None, subtitle=None):
        title = f"{ROMAN[len(sections)]}. {name}" + (f" — {subtitle}" if subtitle else "")
        sections.append(
            {
                "key": f"s{len(sections)}",
                "title": title,
                "paragraphs": [p for p in paragraphs if p and p.strip()],
                "points": points or [],
            }
        )

    # I. FAMPIDIRANA
    opening = _pick(_OPENINGS, seed) + " " + _pick(_THEME_REFLECT, seed).format(subject=subject)
    passage_intro = _pick(_PASSAGE_INTRO, seed).format(sref=_seg_ref(passage)) if passage else (
        f"Ho fototry ny fampianarantsika ny teny ao amin'ny {key['ref']}, izay vakiantsika teo aloha."
        if key
        else "Hatobantsika amin'ny tenin'Andriamanitra ny fampianarantsika."
    )
    # The passage itself is shown in the highlighted block above the sermon and,
    # verse-by-verse, inside the body movements — so the intro doesn't repeat it.
    add("FAMPIDIRANA", [opening, _pick(_CONTEXT, seed), passage_intro, _pick(_AIM, seed)])

    # II.. FAMAKAFAKANA — movements (each: intro, two expositions, a reflection, a cross-ref)
    if passage:
        segments = _split_passage(passage, 4)
        for i, seg in enumerate(segments):
            mid = seg[len(seg) // 2]
            paras = [_pick(_MOVE_INTRO, seed + i).format(sref=_seg_ref(seg))]
            paras.append(_EXPOUND[(seed + i) % len(_EXPOUND)].format(snip=_snippet(seg[0]["text"]), subject=subject))
            paras.append(_EXPOUND[(seed + i + 3) % len(_EXPOUND)].format(snip=_snippet(mid["text"]), subject=subject))
            paras.append(_EXPOUND[(seed + i + 5) % len(_EXPOUND)].format(snip=_snippet(seg[-1]["text"]), subject=subject))
            paras.append(_REFLECT[(seed + i) % len(_REFLECT)])
            if i < len(supporting):
                cr = supporting[i]
                paras.append(_CROSSREF[i % len(_CROSSREF)].format(ref=cr["ref"], text=cr["text"]))
            points = [{"ref": v["ref"], "text": v["text"]} for v in seg]
            add("FAMAKAFAKANA", paras, points, subtitle=_MOVEMENT_TITLES[i % len(_MOVEMENT_TITLES)])
    else:
        anchors = supporting[:5]
        extra = supporting[5:10]
        for i, v in enumerate(anchors):
            paras = [
                _EXPOUND[(seed + i) % len(_EXPOUND)].format(snip=_snippet(v["text"]), subject=subject),
                _EXPOUND[(seed + i + 2) % len(_EXPOUND)].format(snip=_snippet(v["text"]), subject=subject),
                _EXPOUND[(seed + i + 4) % len(_EXPOUND)].format(snip=_snippet(v["text"]), subject=subject),
                _REFLECT[(seed + i) % len(_REFLECT)],
            ]
            if i < len(extra):
                cr = extra[i]
                paras.append(_CROSSREF[i % len(_CROSSREF)].format(ref=cr["ref"], text=cr["text"]))
            add(
                "FAMAKAFAKANA",
                paras,
                [{"ref": v["ref"], "text": v["text"]}],
                subtitle=_MOVEMENT_TITLES[i % len(_MOVEMENT_TITLES)],
            )

    # III. FAMPIHARANA
    add(
        "FAMPIHARANA",
        [_pick(_APP_INTRO, seed), _pick(_APP_INTRO, seed + 1)],
        [{"text": a.format(subject=subject)} for a in _APPLY],
    )

    # IV. FAMARANANA
    add(
        "FAMARANANA",
        [_pick(_RECAP, seed).format(subject=subject), _pick(_EXHORT, seed), _PRAYER],
    )
    return sections


# --- FANAZAVANA (explanation) ---------------------------------------------
def _build_fanazavana(key, passage, supporting, subject, seed):
    teny_points = [{"ref": v["ref"], "text": v["text"]} for v in passage] if passage else (
        [{"ref": key["ref"], "text": key["text"]}] if key else []
    )
    teny = {
        "key": "teny",
        "title": "I. NY TENY FOTOTRA",
        "paragraphs": ["Ireto ny andinin-teny dinihintsika:"] if teny_points else
        ["Tsy hita ny andinin-teny voafaritra; ireto kosa misy teny mifandraika."],
        "points": teny_points,
    }

    book = (passage[0]["book"] if passage else key["book"]) if (passage or key) else ""
    src = keywords(" ".join(v["text"] for v in passage)) if passage else (keywords(key["text"]) if key else [])
    famaka = {
        "key": "famakafakana",
        "title": "II. FAMAKAFAKANA",
        "paragraphs": [
            f"Ity andalana ity dia hita ao amin'ny bokin'ny {book}." if book else "",
            _EXPOUND[seed % len(_EXPOUND)].format(snip=_snippet((passage or [key])[0]["text"]), subject=subject)
            if (passage or key)
            else "",
            "Ireto ny teny manan-danja tokony hodinihina:",
        ],
        "points": [{"text": w} for w in (src[:6] or ["—"])],
    }

    related = {
        "key": "mifandraika",
        "title": "III. ANDININY MIFANDRAIKA",
        "paragraphs": ["Ireto misy andinin-teny manazava bebe kokoa ny hevitra:"],
        "points": [{"ref": v["ref"], "text": v["text"]} for v in supporting[:3]],
    }
    summary = {
        "key": "fehiny",
        "title": "IV. FEHINY",
        "paragraphs": [
            f"Raha fintinina, ity teny ity dia mampianatra antsika momba ny «{subject}» ary mibaiko antsika hatoky an'Andriamanitra."
        ],
        "points": [],
    }
    return [teny, famaka, related, summary]


# --- FAMPAHEREZANA (comfort) ----------------------------------------------
def _build_fampaherezana(key, passage, supporting, subject, seed):
    comfort = [v for v in ((passage or ([key] if key else [])) + supporting) if v][:6]
    has_subject = subject and subject != "ny tenin'Andriamanitra"
    analysis = (
        f"Raha ny fandinihana ny teninao, dia hitanay fa misy mavesatra eo amin'ny fonao mikasika ny «{subject}»."
        if has_subject
        else "Henonay ny vesatra entinao."
    )
    opening = {
        "key": "fampidirana",
        "title": "Ry malala,",
        "paragraphs": [
            analysis
            + " Fantatr'Andriamanitra tsara ny zavatra iainanao amin'izao fotoana izao, ary tsy handao anao mihitsy Izy.",
            "Nodinihinay ny toe-javatra lazainao, ka ireto misy andinin-teny mifanaraka aminy, mba hampahery sy hampionona anao.",
        ],
        "points": [],
    }
    verses_sec = {
        "key": "teny",
        "title": "Andinin-teny ho anao",
        "paragraphs": [],
        "points": [{"ref": v["ref"], "text": v["text"]} for v in comfort],
    }
    encourage = {
        "key": "fampaherezana",
        "title": "Fampaherezana",
        "paragraphs": [
            "Na dia mafy aza ny ankehitriny, mbola velona ny fanantenana ao amin'i Kristy.",
            "Mahereza, fa momba anao Andriamanitra; tsy hilaozany na hafoiny ianao.",
        ],
        "points": [],
    }
    prayer = {
        "key": "vavaka",
        "title": "Vavaka",
        "paragraphs": [
            "Ry Andriamanitra Rainay ô, entinay eo anatrehanao izao raharaha izao. Omeo fiadanana sy hery, "
            "ary asehoy fa eo akaiky Ianao. Amin'ny anaran'i Jesosy. Amena."
        ],
        "points": [],
    }
    return [opening, verses_sec, encourage, prayer]


_BUILDERS = {
    config.INTENT_TORITENY: _build_toriteny,
    config.INTENT_FANAZAVANA: _build_fanazavana,
    config.INTENT_FAMPAHEREZANA: _build_fampaherezana,
}


def _title(intent, subject, passage, key):
    if intent == config.INTENT_FAMPAHEREZANA:
        return "Teny Fampaherezana ho anao"
    ref = _seg_ref(passage) if passage else (key["ref"] if key else "")
    if intent == config.INTENT_FANAZAVANA:
        return f"Fanazavana: {ref}" if ref else f"Fanazavana: {subject.title()}"
    if subject and not passage:
        return f"Toriteny: {subject.title()}"
    return f"Toriteny — {ref}" if ref else (f"Toriteny: {subject.title()}" if subject else "Toriteny")


# --------------------------------------------------------------------------
def generate(rt: Runtime, message: str, intent: str, top_k: int = 4) -> dict:
    if intent not in _BUILDERS:
        intent = config.INTENT_TORITENY

    passage = _resolve_passage(rt, message)
    topic = _topic_string(message)

    # Subject (theme) for the templates: prefer an explicit theme, else infer it
    # from the passage; never let it collapse to just the book name.
    booknames = {v["book"].lower() for v in passage}
    clean_topic = " ".join(w for w in topic.split() if w not in booknames)
    subject = clean_topic or (_infer_subject(passage) if passage else "") or (
        passage[0]["book"] if passage else (None)
    ) or "ny tenin'Andriamanitra"

    # Query the semantic engine for cross-references / supporting verses.
    if intent == config.INTENT_FAMPAHEREZANA:
        # Analyze the user's actual described problem -> corresponding verses.
        query = message
    elif passage:
        query = clean_topic or " ".join(v["text"] for v in passage)[:240]
    else:
        query = clean_topic or message

    exclude = {v["id"] for v in passage}
    want = 11 if intent == config.INTENT_TORITENY else (6 if intent == config.INTENT_FAMPAHEREZANA else max(top_k, 4))
    supporting = semantic_search(rt, query, top_k=want, exclude_ids=exclude or None)

    key_verse = passage[0] if passage else (supporting[0] if supporting else None)
    if not passage and supporting:
        supporting = supporting[1:]  # don't reuse the key verse as a cross-ref

    seed = len(message)
    sections = _BUILDERS[intent](key_verse, passage, supporting, subject, seed)
    for s in sections:
        s["paragraphs"] = [p for p in s["paragraphs"] if p and p.strip()]

    return {
        "intent": intent,
        "intent_label": config.INTENT_LABELS_MG.get(intent, intent),
        "theme": clean_topic or subject,
        "title": _title(intent, subject, passage, key_verse),
        "key_verse": key_verse,
        "passage": passage,
        "verses": supporting,
        "sections": sections,
    }
