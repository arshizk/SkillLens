"""Turn free text into tokens and show extracted spans (used by the API and the dashboard)."""
from __future__ import annotations

import html
import re

from .schemas import Span

# Same tokenizer as the USAJOBS extraction notebook, so results match.
WORD = re.compile(r"[Cc]\+\+|[CcFf]#|\.NET|\w+(?:[-'.&]\w+)*|[^\w\s]")


def tokenize(text: str) -> list[str]:
    return WORD.findall(text or "")


def spans_to_dicts(tokens: list[str], spans: list[Span]) -> list[dict]:
    return [{"text": " ".join(tokens[s.start:s.end]), "label": s.label, "start": s.start, "end": s.end}
            for s in spans]


def highlight_html(tokens: list[str], spans: list[Span]) -> str:
    """Tokens joined by spaces, with Skill and Knowledge spans wrapped in <mark> tags."""
    starts = {s.start: s for s in spans}
    out, i = [], 0
    while i < len(tokens):
        s = starts.get(i)
        if s:
            words = html.escape(" ".join(tokens[s.start:s.end]))
            out.append(f"<mark class='{s.label.lower()}'>{words}</mark>")
            i = s.end
        else:
            out.append(html.escape(tokens[i]))
            i += 1
    return " ".join(out)


_EDGE = re.compile(r"^[^\w+#]+|[^\w+#]+$")


def locate(tokens: list[str], phrase: str, taken: set | None = None) -> tuple[int, int] | None:
    """Find a typed phrase in the sentence as a token span (case-insensitive, edge punctuation ignored)."""
    taken = taken or set()
    want = [w for w in (_EDGE.sub("", t.lower()) for t in tokenize(phrase)) if w]
    have = [_EDGE.sub("", t.lower()) for t in tokens]
    n = len(want)
    if not n:
        return None
    # match word by word; pure-punctuation tokens inside the sentence (commas, brackets) are skipped
    for i in range(len(have)):
        if have[i] != want[0]:
            continue
        j, w = i, 0
        while j < len(have) and w < n:
            if have[j] == "":
                j += 1
                continue
            if have[j] != want[w]:
                break
            j, w = j + 1, w + 1
        if w == n and (i, j) not in taken:
            return (i, j)
    return None


def phrases_to_spans(tokens: list[str], skills: list[str], knowledge: list[str]) -> tuple[list[Span], list[str]]:
    """Typed phrases -> spans; also returns the phrases that could not be found in the sentence."""
    spans, missing = [], []
    for label, items in (("Skill", skills), ("Knowledge", knowledge)):
        taken: set = set()
        for ph in items:
            loc = locate(tokens, ph, taken)
            if loc is None:
                missing.append(ph)
                continue
            taken.add(loc)
            spans.append(Span(loc[0], loc[1], label))
    return spans, missing
