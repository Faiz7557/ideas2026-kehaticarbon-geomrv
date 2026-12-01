"""Proposal state machine (App Flow §4.1)."""

# (from, to) -> roles allowed; admin may perform any legal transition.
TRANSITIONS: dict[tuple[str, str], set[str]] = {
    ("draft", "land_review"): {"perencana"},
    ("land_review", "hsse_review"): {"lahan"},
    ("land_review", "draft"): {"lahan"},
    ("hsse_review", "mgmt_review"): {"hsse"},
    ("hsse_review", "draft"): {"hsse"},
    ("mgmt_review", "approved"): {"manajer"},
    ("mgmt_review", "rejected"): {"manajer"},
}
NOTE_REQUIRED = {("land_review", "draft"), ("hsse_review", "draft"), ("mgmt_review", "rejected")}

# state -> (assignee role, title_id, title_en, due days); None = no open task
NEXT_TASK: dict[str, tuple[str, str, str, int] | None] = {
    "draft": ("perencana", "Perbaiki dan ajukan ulang lokasi", "Revise and resubmit the site", 3),
    "land_review": ("lahan", "Tinjau status lahan lokasi", "Review the site's land status", 3),
    "hsse_review": ("hsse", "Tinjau aspek HSSE lokasi", "Review the site's HSSE aspects", 3),
    "mgmt_review": ("manajer", "Setujui atau tolak lokasi", "Approve or reject the site", 2),
    "approved": None,
    "rejected": None,
}


def allowed(frm: str, to: str, role: str) -> bool:
    roles = TRANSITIONS.get((frm, to))
    return roles is not None and (role in roles or role == "admin")


def next_task(state: str) -> tuple[str, str, str, int] | None:
    return NEXT_TASK.get(state)
