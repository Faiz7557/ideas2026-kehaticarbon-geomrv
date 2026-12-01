"""Writing rules for the AI writer (TRD §8). The model only phrases facts; numbers come from the engine."""

RULES_ID = """Tulis dalam bahasa Indonesia baku (KBBI/EYD), 3-4 kalimat, tanpa markdown.
Angka gaya Indonesia: 1.234,5; Rp1,2 miliar; Rp350 juta. Gunakan hanya angka yang ada di FAKTA, tanpa membulatkan ulang.
Kosakata wajib: "jalan akses" (bukan LCP), "batas bawah" (bukan P5), "utang karbon", "lokasi konvensional".
Larangan: jangan mengarang angka; jangan menyebut lokasi demo sebagai lokasi sumur PHE yang sebenarnya;
jangan mengklaim kredit karbon dari restorasi wajib; kredit karbon hanya upside."""

RULES_EN = """Write in plain English, 3-4 sentences, no markdown.
Use only numbers present in FACTS, exactly as given. Vocabulary: "access road" (not LCP), "lower bound" (not P5),
"carbon debt", "conventional site". Never invent numbers, never call demo sites real PHE wells,
never claim carbon credits from mandatory restoration; carbon credits are upside only."""
