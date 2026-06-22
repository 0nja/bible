"""Intent classification: scikit-learn model + a Malagasy keyword safety net.

The trained classifier is the primary decision-maker. A small keyword layer
overrides it when (a) the model is unsure, or (b) the message contains strong,
unambiguous cues — this keeps behaviour sensible despite the tiny training set.
"""
from __future__ import annotations

from ml import config
from ml.text_utils import normalize

from ..runtime import Runtime

# Strong Malagasy cues per intent (matched as substrings, so roots count too).
KEYWORDS: dict[str, tuple[str, ...]] = {
    config.INTENT_TORITENY: (
        "toriteny", "lahateny", "mitory", "hitory", "drafitra", "teboka", "fampianarana",
    ),
    config.INTENT_FANAZAVANA: (
        "hazavao", "manazava", "fanazava", "inona no", "dikan", "hevitr", "hevitry",
        "famakafaka", "votoatin", "fahatakara", "azoko ve",
    ),
    config.INTENT_FAMPAHEREZANA: (
        "malahelo", "kivy", "mampahery", "fampaherezana", "ampaherezo", "matahotra",
        "mitomany", "reraka", "trotraka", "ahiahy", "tebiteby", "manahy", "irery",
        "diso fanantenana", "fampionona", "mampionona", "sahirana",
    ),
}

DEFAULT_INTENT = config.INTENT_TORITENY


def _rule_scores(text: str) -> dict[str, int]:
    t = normalize(text)
    return {intent: sum(t.count(cue) for cue in cues) for intent, cues in KEYWORDS.items()}


def classify_intent(rt: Runtime, text: str) -> dict:
    rule = _rule_scores(text)
    rule_intent = max(rule, key=rule.get)
    rule_hits = rule[rule_intent]

    model_intent = None
    model_conf = 0.0
    scores: dict[str, float] = {}

    if rt.intent_ready:
        vec = rt.embedding.embed_text(text)
        proba = rt.intent_clf.predict_proba([vec])[0]
        labels = list(rt.intent_clf.classes_)
        scores = {lab: round(float(p), 4) for lab, p in zip(labels, proba)}
        model_intent = labels[int(proba.argmax())]
        model_conf = float(proba.max())

    # --- decide -----------------------------------------------------------
    method = "model"
    if model_intent is None:
        # No trained model available: rely on keywords (or default).
        intent = rule_intent if rule_hits > 0 else DEFAULT_INTENT
        method = "rule" if rule_hits > 0 else "default"
        confidence = 0.5 if rule_hits > 0 else 0.0
    else:
        intent = model_intent
        confidence = model_conf
        override = rule_hits > 0 and (
            model_conf < config.INTENT_CONFIDENCE_FLOOR
            or (rule_intent != model_intent and rule_hits >= 2 and rule[rule_intent] > rule[model_intent])
        )
        if override:
            intent = rule_intent
            method = "rule"
            confidence = max(confidence, 0.5)

    return {
        "intent": intent,
        "intent_label": config.INTENT_LABELS_MG.get(intent, intent),
        "confidence": round(confidence, 4),
        "method": method,
        "uncertain": confidence < config.INTENT_CONFIDENCE_FLOOR,
        "scores": scores,
        "keyword_hits": rule,
    }
