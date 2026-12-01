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
