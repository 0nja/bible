"""Small-talk / conversational layer.

Not every message is a request for Scripture. A greeting like "salama" (hello)
should get a natural reply, not a verse. This detects greetings, thanks, goodbyes,
identity and help questions and returns a conversational Malagasy reply; anything
that looks like a real request (a theme, a verse reference, a sermon/explanation/
comfort cue) returns None so the sermon pipeline handles it.
"""
from __future__ import annotations

from typing import Optional

from ml.text_utils import normalize

# Cues that mean "the user actually wants Scripture" — never treat as small talk.
CONTENT_CUES = (
    "toriteny", "lahateny", "mitory", "hazavao", "manazava", "fanazava", "andininy",
    "andinin", "momba", "mikasika", "fampaherezana", "ampaherezo", "dikan", "hevitr",
    ":",  # a verse reference like 3:16
)

GREETINGS = (
    "salama", "manao ahoana", "manaoana", "manakory", "manahoana", "miarahaba",
    "akory", "salam", "bonjour", "hello", "hi", "salut", "coucou",
)
THANKS = ("misaotra", "mankasitraka", "merci", "thanks")
BYE = ("veloma", "mandra-pihaona", "mandrapihaona", "au revoir", "bye")
IDENTITY = ("iza ianao", "iza moa ianao", "inona ianao", "iza no anaranao", "who are you", "iza ity", "iza no miteny")
HELP = ("inona no azonao atao", "inona no vitanao", "fanampiana", "ahoana no", "inona no atao", "azonao atao ve", "aide")

GREETING_REPLY = (
    "Salama tompoko! Izaho no Mpanampy Mpitandrina AI. Afaka manampy anao amin'ny "
    "famoronana toriteny, fanazavana andinin-teny, na teny fampaherezana aho. "
    "Inona no lohahevitra na andinin-teny tianao hodinihina androany?"
)
THANKS_REPLY = (
    "Tsy misy fisaorana, tompoko! Faly aho raha nahasoa anao. Raha mila toriteny, "
    "fanazavana, na fampaherezana hafa ianao, ampahafantaro ahy fotsiny."
)
BYE_REPLY = (
    "Veloma, ary hotahin'Andriamanitra ianao! Miverena rehefa mila fanampiana amin'ny "
    "tenin'Andriamanitra."
)
IDENTITY_REPLY = (
    "Izaho dia Mpanampy Mpitandrina AI — mpanampy miorina amin'ny Baiboly Malagasy. "
    "Mamorona toriteny, manazava andinin-teny, ary manome teny fampaherezana aho, amin'ny "
    "alalan'ny fianarana lalina (deep learning) mandeha eto an-toerana amin'ny processeur. "
    "Inona no azoko atao ho anao?"
)
HELP_REPLY = (
    "Ireto no azoko atao ho anao:\n"
    "• Toriteny voarindra — ohatra: «Toriteny Lioka 15:11-24» na «Toriteny momba ny fitiavana»\n"
    "• Fanazavana andinin-teny — ohatra: «Hazavao ny Jaona 3:16»\n"
    "• Teny fampaherezana — lazao fotsiny ny olana misy anao\n"
    "Soraty eto izay ilainao."
)


def reply_for(text: str) -> Optional[str]:
    t = normalize(text).strip(" ?!.,")
    if not t:
        return None

    # A real Scripture request -> let the sermon pipeline handle it.
    if any(cue in t for cue in CONTENT_CUES):
        return None

    words = t.split()
    short = len(words) <= 5

    def starts(group):
        return any(t == g or t.startswith(g + " ") for g in group)

    def contains_word(group):
        return any(g in words for g in group) or any(" " in g and g in t for g in group)

    if short and (starts(GREETINGS) or any(g in words for g in GREETINGS)):
        return GREETING_REPLY
    if contains_word(THANKS) or starts(THANKS):
        return THANKS_REPLY
    if contains_word(BYE) or starts(BYE):
        return BYE_REPLY
    if any(p in t for p in IDENTITY):
        return IDENTITY_REPLY
    if any(p in t for p in HELP):
        return HELP_REPLY
    return None
