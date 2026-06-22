"""Malagasy seed phrases used to bootstrap the intent classifier.

These are short, realistic user messages. They are embedded with the same
EmbeddingModel as the verses, so the classifier learns to separate intents in
the shared semantic space. Add more phrases here to improve robustness.
"""
from __future__ import annotations

from .config import INTENT_FAMPAHEREZANA, INTENT_FANAZAVANA, INTENT_TORITENY

SEED: dict[str, list[str]] = {
    # ---- The user wants a structured sermon (toriteny) ----
    INTENT_TORITENY: [
        "Manaova toriteny momba ny fitiavana",
        "Mila toriteny aho momba ny finoana",
        "Omeo toriteny mikasika ny fahasoavana",
        "Toriteny ho an'ny alahady momba ny fanantenana",
        "Manorena toriteny avy amin'i Jaona 3:16",
        "Toriteny feno momba ny famelan-keloka",
        "Te hanao toriteny momba ny fanetren-tena aho",
        "Mba anaovy toriteny momba ny vavaka",
        "Lahateny ara-baiboly momba ny fankatoavana",
        "Omeo drafitra toriteny momba ny fiainam-baovao",
        "Toriteny momba ny fitsanganana tamin'ny maty",
        "Mila toriteny momba ny fahamarinana aho",
        "Anaovy toriteny momba ny fiombonana ao am-piangonana",
        "Toriteny mikasika ny fitiavana an'Andriamanitra",
        "Manomana toriteny ho an'ny tanora aho, ampio",
        "Drafitra toriteny telo teboka momba ny fanantenana",
        "Toriteny momba ny fahatokiana sy ny finoana",
        "Mila lahateny momba ny fiainana kristiana aho",
        "Toriteny momba ny fitiavan-namana",
        "Anaovy toriteny momba ny fibebahana",
        "Toriteny ho an'ny fanambadiana kristiana",
        "Mba omeo toriteny momba ny fanompoana an'Andriamanitra",
        "Toriteny momba ny herin'ny vavaka",
        "Te-hitory momba ny fahasoavan'Andriamanitra aho",
    ],
    # ---- The user wants an explanation (fanazavana) ----
    INTENT_FANAZAVANA: [
        "Hazavao ny dikan'ny Jaona 3:16",
        "Inona no hevitr'ity andinin-teny ity?",
        "Inona no dikan'ny hoe fahasoavana?",
        "Manazava ny Salamo 23",
        "Azoko ve ny hevitr'ity andininy ity?",
        "Inona no ambaran'ny Romanina 8:28?",
        "Fanazavana momba ny fanoharana ny mpamafy",
        "Ahoana no famakafakana ny Matio 5?",
        "Inona no tena tian'i Paoly holazaina eto?",
        "Inona ny votoatin'ity teny ity?",
        "Manazava ny tantaran'i Josefa",
        "Inona no hevitry ny teny hoe famonjena?",
        "Hazavao amiko ny andininy ao amin'ny Genesisy 1",
        "Inona no dikan'ny baiboly rehefa miresaka fahendrena?",
        "Manomeza fanazavana momba ny didy folo",
        "Inona no fampianarana ao amin'ny 1 Korintianina 13?",
        "Ahoana no fahatakarana ity andalana ity?",
        "Inona no hafatry ny Salamo 91?",
        "Manazava ny dikan'ny fanavaozam-panahy",
        "Inona no atao hoe fahamarinana araka ny baiboly?",
        "Hazavao ny tantaran'i Davida sy Goliata",
        "Inona no tian'ny mpanao salamo holazaina?",
        "Manazava ny fanoharana momba ny zanaka adala",
        "Inona ny hevitra lalina amin'ity teny ity?",
    ],
    # ---- The user wants comfort / encouragement (fampaherezana) ----
    INTENT_FAMPAHEREZANA: [
        "Malahelo aho, mila fampaherezana",
        "Kivy aho androany",
        "Manana alahelo be aho noho ny fahaverezan'olon-tiana",
        "Mila teny mampahery aho",
        "Matahotra ny ho avy aho",
        "Very fanantenana aho izao",
        "Sahirana be ny fiainako, ahoana no hatao?",
        "Marary aho ka mila hery avy amin'Andriamanitra",
        "Mitomany aho, omeo teny mampionona",
        "Tsy hitako izay hatao, kivy be aho",
        "Be ahiahy aho amin'ny asako",
        "Mila fanantenana sy fampaherezana aho",
        "Reraka sy trotraka ny aiko, ampaherezo aho",
        "Diso fanantenana aho amin'ny fiainana",
        "Manahy be momba ny ankohonako aho",
        "Maizina ny fiainako, mila hazavana",
        "Resy sy kivy aho noho ny olana ara-bola",
        "Mila teny avy amin'Andriamanitra hampahery ahy aho",
        "Manjombona ny androko, mila fankaherezana",
        "Tahotra sy tebiteby no mameno ahy",
        "Irery aho ary mila fampiononana",
        "Mila hery hiatrehana ny fizahan-toetra aho",
        "Kivy noho ny fahafatesan'ny havako aho",
        "Mila fiadanam-po sy fanantenana aho",
    ],
}
