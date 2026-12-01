"""Pre-build checks on the content. Run alone with: python checks.py  (build.py runs it too)."""
import re
from pathlib import Path

import content
import references

FIG_DIR = Path(__file__).parent / "figures"
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def all_text(blocks=None):
    parts = [content.TITLE, content.ABSTRACT, content.KEYWORDS] if blocks is None else []
    for b in (content.BODY if blocks is None else blocks):
        if b[0] == "table":
            parts += [b[1]["title"], b[1].get("note", "")] + [c for row in b[1]["rows"] for c in row]
        elif b[0] == "fig":
            parts.append(b[3])
        elif b[0] != "pagebreak":
            parts.append(b[1])
    return "\n".join(parts)


def body_prose():
    return "\n".join(b[1] for b in content.BODY if b[0] in ("p", "h1", "h2")) + content.ABSTRACT


def check_appendix(errors):
    """Appendix tables are 'Tabel A.n' in order; every one must be cited and no citation may dangle."""
    prose = "\n".join(b[1] for b in content.APPENDIX if b[0] == "p")
    n_tab = sum(b[0] == "table" for b in content.APPENDIX)
    cited = set(re.findall(r"Tabel A\.(\d+)\b", prose))
    for i in range(1, n_tab + 1):
        if str(i) not in cited:
            errors.append(f"Tabel A.{i} is never referenced in the appendix text")
    for r in cited - {str(i) for i in range(1, n_tab + 1)}:
        errors.append(f"appendix text references missing Tabel A.{r}")
    for b in content.APPENDIX:
        if b[0] == "table" and any(len(r) != len(b[1]["widths"]) for r in b[1]["rows"]):
            errors.append(f"table '{b[1]['title']}': row length != number of widths")
        if b[0] == "table" and abs(sum(b[1]["widths"]) - 16) > 0.05:
            errors.append(f"table '{b[1]['title']}': widths sum {sum(b[1]['widths'])} != 16 cm")


def run():
    errors = []
    text = all_text() + all_text(content.APPENDIX) + "\n".join(references.REFS)
    if "—" in text:
        errors.append("em dash (—) found; use comma, colon, parentheses, or split the sentence")
    if re.search(r"\{[A-Z][A-Z0-9_]*\}", body_prose()):
        errors.append("unfilled {PLACEHOLDER} left in body text")
    check_appendix(errors)
    import economics
    economics.check()

    prose = body_prose() + "\n".join(b[1].get("note", "") for b in content.BODY if b[0] == "table")
    n_tab = sum(b[0] == "table" for b in content.BODY)
    n_fig = sum(b[0] == "fig" for b in content.BODY)
    cited_tabs = set(re.findall(r"Tabel ([IVX]+)\b", prose))
    cited_figs = set(re.findall(r"Gambar (\d+)\b", prose))
    for i in range(n_tab):
        if ROMAN[i] not in cited_tabs:
            errors.append(f"Tabel {ROMAN[i]} is never referenced in the text")
    for r in cited_tabs - set(ROMAN[:n_tab]):
        errors.append(f"text references missing Tabel {r}")
    for i in range(1, n_fig + 1):
        if str(i) not in cited_figs:
            errors.append(f"Gambar {i} is never referenced in the text")
    for r in cited_figs - {str(i) for i in range(1, n_fig + 1)}:
        errors.append(f"text references missing Gambar {r}")
    for b in content.BODY:
        if b[0] == "fig" and not (FIG_DIR / b[1]).exists():
            errors.append(f"figure file missing: {b[1]}")
        if b[0] == "table":
            t = b[1]
            if any(len(r) != len(t["widths"]) for r in t["rows"]):
                errors.append(f"table '{t['title']}': row length != number of widths")

    # every reference must be cited somewhere (author surname or first words of the title)
    low = (prose + all_text() + all_text(content.APPENDIX)).lower()
    for ref in references.REFS:
        key = ref.split("(")[0].strip().rstrip(".")
        words = key.replace(",", "").split()
        if " ".join(words[:3]).lower() not in low and words[0].lower() not in low:
            errors.append(f"reference never cited in text: {key[:60]}")
    def apa_key(ref):  # APA 7: letter by letter, punctuation ignored, "n.d." before dated works
        return re.sub(r"[^\w ]", "", ref.replace("(n.d.", "(0000").lower())
    if references.REFS != sorted(references.REFS, key=apa_key):
        errors.append("references are not in alphabetical order")

    if errors:
        raise SystemExit("CHECKS FAILED:\n  - " + "\n  - ".join(errors))
    print(f"checks ok: {n_tab} tables, {n_fig} figures, {len(references.REFS)} references, no em dash")


if __name__ == "__main__":
    run()
