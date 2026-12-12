"""Explainable skill-exchange matching. No external AI is used.

The score is built from clear rules:
- a two-way skill exchange is the strongest signal;
- one-way skill help, shared interests, format, city and availability add points.
Each suggestion carries the reasons in plain Bulgarian.
"""

import re

from . import blocks, offers, users

STOP_WORDS = {
    "и",
    "за",
    "на",
    "с",
    "със",
    "в",
    "във",
    "от",
    "до",
    "по",
    "или",
    "как",
    "като",
    "това",
    "който",
    "която",
    "което",
    "които",
    "съм",
    "си",
    "е",
    "са",
    "да",
    "не",
    "се",
    "ще",
    "при",
    "през",
    "над",
    "под",
    "без",
    "the",
    "and",
    "for",
    "with",
}


def _words(text):
    """Lower-case meaningful words from a title or a list of interests."""
    raw = re.findall(r"[0-9A-Za-zА-Яа-яЁё]+", (text or "").lower())
    return {word for word in raw if len(word) >= 3 and word not in STOP_WORDS}


def _skill_words(offer):
    words = _words(offer["title"]) | _words(offer["category_name"])
    words.discard("")
    return words


def _interests(user):
    return {
        item.strip().lower()
        for item in (user["interests"] or "").split(",")
        if len(item.strip()) >= 2
    }


def _best_pair(my_offers, their_offers):
    """Find the offer pair with the most shared skill words."""
    best = None
    best_score = 0
    for mine in my_offers:
        mine_words = _skill_words(mine)
        for theirs in their_offers:
            overlap = mine_words & _skill_words(theirs)
            score = len(overlap) * 10
            if mine["category_id"] and mine["category_id"] == theirs["category_id"]:
                score += 6
            if score > best_score:
                best_score = score
                best = (mine, theirs, sorted(overlap))
    return best, best_score


def _format_compatible(left, right):
    if "both" in (left, right):
        return True
    return left == right


def score_pair(me, other, my_offers, their_offers):
    """Return (score 0..100, list of Bulgarian reasons) for two people."""
    my_teach = [o for o in my_offers if o["kind"] == "teach"]
    my_learn = [o for o in my_offers if o["kind"] == "learn"]
    their_teach = [o for o in their_offers if o["kind"] == "teach"]
    their_learn = [o for o in their_offers if o["kind"] == "learn"]

    score = 0
    reasons = []

    forward, forward_score = _best_pair(my_teach, their_learn)
    backward, backward_score = _best_pair(their_teach, my_learn)

    if forward and forward_score >= 6:
        skills = " / ".join(forward[2]) if forward[2] else forward[0]["title"]
        reasons.append(
            f"Ти можеш да преподаваш „{forward[0]['title']}“, "
            f"а този човек иска да научи нещо в тази област ({skills})."
        )
    if backward and backward_score >= 6:
        skills = " / ".join(backward[2]) if backward[2] else backward[0]["title"]
        reasons.append(
            f"Този човек може да преподава „{backward[0]['title']}“, "
            f"а ти искаш да научиш нещо в тази област ({skills})."
        )

    if forward_score >= 6 and backward_score >= 6:
        score += 45
        reasons.append("Това е истински двупосочен обмен на умения.")
    elif forward_score >= 6 or backward_score >= 6:
        score += 22
    else:
        score += min(25, max(forward_score, backward_score))

    shared_interests = _interests(me) & _interests(other)
    if shared_interests:
        score += min(15, 5 * len(shared_interests))
        shown = ", ".join(sorted(shared_interests)[:3])
        reasons.append(f"Имате общи интереси: {shown}.")

    if _format_compatible(me["preferred_format"], other["preferred_format"]):
        score += 10
        reasons.append("Предпочитате сходен начин на обучение.")

    if me["availability_slot"] == other["availability_slot"]:
        score += 8
        slot_names = {
            "weekdays": "делници",
            "weekends": "почивни дни",
            "evenings": "вечерни часове",
            "flexible": "гъвкаво време",
        }
        slot = slot_names.get(me["availability_slot"], "гъвкаво")
        reasons.append(f"И двамата сте свободни {slot}.")

    score += 5
    reasons.append("И двамата сте от Добрич.")

    if other["verified_adult"]:
        score += 2
        reasons.append("Проверен доброволец за работа с младежи.")

    return min(100, score), reasons


def for_user(user_id, limit=20):
    """Return the best matches for one person, each with a score and reasons."""
    me = users.get_by_id(user_id)
    if not me:
        return []

    my_offers = offers.list_for_user(user_id, include_removed=False)
    results = []
    for other in users.list_people(exclude_id=user_id):
        if blocks.is_blocked(user_id, other["id"]) or blocks.is_blocked(
            other["id"], user_id
        ):
            continue
        if not other["profile_public"] or other["is_blocked"]:
            continue
        their_offers = offers.list_for_user(other["id"], include_removed=False)
        _, forward_score = _best_pair(
            [o for o in my_offers if o["kind"] == "teach"],
            [o for o in their_offers if o["kind"] == "learn"],
        )
        _, backward_score = _best_pair(
            [o for o in their_offers if o["kind"] == "teach"],
            [o for o in my_offers if o["kind"] == "learn"],
        )
        shared = _interests(me) & _interests(other)
        if max(forward_score, backward_score) < 6 and not shared:
            continue
        score, reasons = score_pair(me, other, my_offers, their_offers)
        if score < 18:
            continue
        results.append(
            {
                "user": other,
                "score": score,
                "reasons": reasons,
                "offer_count": len(their_offers),
            }
        )

    results.sort(key=lambda item: (-item["score"], -item["user"]["rating"]))
    return results[:limit]
