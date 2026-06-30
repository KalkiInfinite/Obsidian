"""
common.py — shared helpers for the Predixion Obsidian Intelligence System.

Design goals:
  * Zero external dependencies required in --mock mode (graceful fallbacks).
  * One single source of truth for vault paths and the domain -> file routing table.
  * All markdown read/write goes through here so the sync scripts stay small.
"""
import json
import os
import re
from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
# The deliverable layout is:
#   obsidian-intelligence-system/
#     predixion-obsidian-sync/   <- this file lives here
#     Vault1-ClientIntelligence/
#     Vault2-DemandGen/
# On Vaibhav's real machine the vaults live elsewhere, so env vars override.
ROOT = Path(__file__).resolve().parent.parent
VAULT1 = Path(os.getenv("VAULT1_PATH", ROOT / "Vault1-ClientIntelligence"))
VAULT2 = Path(os.getenv("VAULT2_PATH", ROOT / "Vault2-DemandGen"))
FIXTURES = Path(__file__).resolve().parent / "fixtures"

# --------------------------------------------------------------------------
# Domain -> vault file routing table  (intern maintains this — see MAINTENANCE.md)
# Keys are email domains; values are markdown files relative to the vault roots.
# --------------------------------------------------------------------------
DOMAIN_TO_CLIENT = {
    # --- Clients (Vault 1) ---
    "muthootfin.com":       VAULT1 / "Clients/Muthoot-Finance/Overview.md",
    "smfgindiacredit.com":  VAULT1 / "Clients/SMFG-India-Credit/Overview.md",
    "snapmint.com":         VAULT1 / "Clients/Snapmint/Overview.md",
    "escortskubota.com":    VAULT1 / "Clients/Escorts-Kubota/Overview.md",
    "fpl.com":              VAULT1 / "Clients/OneCard-FPL/Overview.md",
    "ugsot.com":            VAULT1 / "Clients/upGrad-UGSOT/Overview.md",
    "aspirefinance.in":     VAULT1 / "Clients/Aspire-Finance/Overview.md",
    "seedsfincap.com":      VAULT1 / "Clients/Seeds-Fincap/Overview.md",
    "svastimf.com":         VAULT1 / "Clients/Svasti-MF/Overview.md",
    # --- Prospects (Vault 2) ---
    "mpokket.com":          VAULT2 / "Prospects/Active/mPokket.md",
    "lighthouselearning.in": VAULT2 / "Prospects/Active/Lighthouse-Learning.md",
    "rapidloans.in":        VAULT2 / "Prospects/Active/RapidLoans.md",
    "englishyaari.com":     VAULT2 / "Prospects/Active/EnglishYaari.md",
}

UNMATCHED_DIR = VAULT1 / "_Unmatched"


def route_domain(domain):
    """Return the vault file for an email domain, or None if unmatched."""
    return DOMAIN_TO_CLIENT.get(domain.lower().strip())


# --------------------------------------------------------------------------
# Frontmatter read/write — uses python-frontmatter if installed, else fallback
# --------------------------------------------------------------------------
try:
    import frontmatter as _frontmatter  # python-frontmatter

    def load_note(path):
        post = _frontmatter.load(path)
        return dict(post.metadata), post.content

    def save_note(path, metadata, content):
        post = _frontmatter.Post(content, **metadata)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(_frontmatter.dumps(post))

except ImportError:
    # Minimal YAML-ish fallback so --mock runs with no pip installs.
    def load_note(path):
        text = Path(path).read_text(encoding="utf-8")
        meta = {}
        body = text
        if text.startswith("---"):
            _, fm, body = text.split("---", 2)
            for line in fm.strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = body.lstrip("\n")
        return meta, body

    def save_note(path, metadata, content):
        lines = ["---"]
        for k, v in metadata.items():
            lines.append(f"{k}: {v}")
        lines.append("---\n")
        Path(path).write_text("\n".join(lines) + content, encoding="utf-8")


def update_frontmatter_field(path, key, value):
    """Update one frontmatter field in place (e.g. last_contact)."""
    meta, content = load_note(path)
    meta[key] = value
    save_note(path, meta, content)


# --------------------------------------------------------------------------
# Section append — drop new content under a "## Heading" in a note
# --------------------------------------------------------------------------
def append_to_section(path, section_heading, block):
    """
    Insert `block` immediately after the line `## <section_heading>` in the note.
    Keeps everything idempotent-friendly by appending at the top of the section.
    """
    text = Path(path).read_text(encoding="utf-8")
    pattern = re.compile(rf"(^##\s+{re.escape(section_heading)}\s*\n)", re.MULTILINE)
    m = pattern.search(text)
    if not m:
        # Section missing — append a new section at the end of the file.
        new_text = text.rstrip() + f"\n\n## {section_heading}\n{block}\n"
    else:
        insert_at = m.end()
        new_text = text[:insert_at] + block + "\n" + text[insert_at:]
    Path(path).write_text(new_text, encoding="utf-8")


# --------------------------------------------------------------------------
# Fixtures loader (mock mode)
# --------------------------------------------------------------------------
def load_fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Minimal .env loader (avoids a hard python-dotenv dependency)
# --------------------------------------------------------------------------
def load_env():
    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
