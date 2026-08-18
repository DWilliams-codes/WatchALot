#!/usr/bin/env python3
"""Validate Watchalot agent-kit contracts without live calls or installs."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []
PDF = "Watchalot_Complete_Master_PRD_Sections_1-63.pdf"
PROFILES = {
    "architect.toml": ("architect", "read-only", "gpt-5.6-sol", "high"),
    "builder.toml": ("builder", "workspace-write", "gpt-5.6-terra", "high"),
    "reviewer.toml": ("reviewer", "read-only", None, "high"),
}
SKILLS = {
    "feature-delivery": "Feature Delivery",
    "repository-audit": "Repository Audit",
    "ai-generation-evals": "AI Generation Evals",
    "watchalot-evaluation": "Watchalot Evaluation",
    "quality-gate": "Quality Gate",
    "security-review": "Security Review",
}
REQUIRED_FILES = (
    "AGENTS.md",
    "AGENT_KIT_SETUP.md",
    "PLANS.md",
    ".codex/config.toml",
    ".github/pull_request_template.md",
    ".github/workflows/verify.yml",
    "docs/PLANS.md",
    "docs/exec-plans/README.md",
    "docs/agents/AGENT_ROSTER.md",
    "docs/agents/WORKFLOW_AUDIT.md",
    "docs/PRODUCTION_CLOSED_BETA.md",
    "docs/OBSERVABILITY.md", "docs/BACKUP_RESTORE.md", "docs/INCIDENT_RESPONSE.md",
    "scripts/verify.py",
    "scripts/test_verify.py",
    "scripts/verify.ps1",
    "scripts/verify.sh",
    PDF,
)
MVP_REQUIRED_FILES = (
    ".gitignore", "backend/manage.py", "backend/requirements.txt", "backend/config/settings.py",
    "backend/core/models.py", "backend/core/policies.py", "backend/core/urls.py",
    "backend/core/providers/registry.py", "backend/core/middleware.py", "backend/core/throttle.py", "backend/core/services/listings.py",
    "backend/core/migrations/0001_initial.py", "backend/core/migrations/0002_listing_aftermarket_disclosure_and_more.py", "backend/core/migrations/0003_contract_repairs.py", "backend/core/migrations/0004_watch_item_owner_metadata.py", "backend/core/migrations/0005_closed_beta_foundation.py",
    "backend/config/env.py", "backend/config/settings_production.py", "backend/core/feature_flags.py", "backend/core/checks.py", "backend/core/proxy_trust.py", "backend/core/readiness.py", "backend/core/observability.py", "backend/core/operations/sqlite_backup.py", "backend/core/operations/media_manifest.py", "backend/core/operations/status.py",
    "backend/core/management/commands/seed_demo.py", "backend/core/tests/test_complete_journey.py", "backend/core/tests/test_closed_beta_foundation.py",
    "backend/core/tests/test_auth_csrf.py", "backend/core/tests/test_profiles_privacy.py",
    "backend/core/tests/test_collection_uploads.py", "backend/core/tests/test_offer_state_machine.py",
    "backend/core/tests/test_idempotency.py", "backend/core/tests/test_moderation.py", "backend/core/tests/test_transaction_state_machine.py", "backend/core/tests/test_reviews_notifications.py",
    "frontend/package.json", "frontend/package-lock.json", "frontend/vite.config.js",
    "frontend/src/App.jsx", "frontend/src/api/client.js", "frontend/src/components/AppShell.jsx",
    "frontend/src/components/DemoSafetyBanner.jsx", "frontend/src/pages/LoginPage.jsx",
    "frontend/src/pages/RegisterPage.jsx", "frontend/src/pages/FeedPage.jsx",
    "frontend/src/pages/ProfilePage.jsx", "frontend/src/pages/CollectionPage.jsx",
    "frontend/src/pages/WatchFormPage.jsx", "frontend/src/pages/MarketplacePage.jsx",
    "frontend/src/pages/ListingPage.jsx", "frontend/src/pages/TransactionsPage.jsx",
    "frontend/src/pages/TransactionPage.jsx", "frontend/src/pages/NotificationsPage.jsx",
    "frontend/src/pages/SearchPage.jsx", "frontend/src/pages/DemoAboutPage.jsx",
    "frontend/src/tests/auth.test.jsx", "frontend/src/tests/workflows.test.jsx",
    "docs/LOCAL_DEMO.md", "docs/ARCHITECTURE.md", "docs/API.md", "SECURITY.md",
)
DOCUMENT_TERMS = {
    "AGENTS.md": (
        "Watchalot",
        "$watchalot-evaluation",
        "Python/Django",
        "React JavaScript",
        "server-authoritative",
        "48-hour",
        "24 hours",
        "qualified legal",
        "CONFORMS",
        "APPROVE",
    ),
    "PLANS.md": ("Watchalot", "first repository write", "CONFORMS", "APPROVE"),
    "docs/PLANS.md": ("Watchalot", "WA-###", "active/", "completed/"),
    "docs/exec-plans/README.md": ("Watchalot", "WA-###", "completed/"),
    "docs/agents/AGENT_ROSTER.md": (
        "Watchalot",
        "Role matrix",
        "Capability map",
        "Model routing",
        "gpt-5.6-terra",
        "gpt-5.6-sol",
    ),
    "docs/agents/WORKFLOW_AUDIT.md": (
        "Watchalot",
        "Observed repository facts",
        "Django",
        "React JavaScript",
        "professional",
    ),
    ".github/pull_request_template.md": (
        "Watchalot trust",
        "$watchalot-evaluation",
        "CONFORMS",
        "APPROVE",
    ),
}
STALE_TERMS = (
    "TF-",
    "TestForge",
    "testforge-evaluation",
    "Java 21",
    "Spring Boot",
    "PostgreSQL",
    "Flyway",
    "seven CI jobs",
    "manual-test-generation",
    "automation-generation.jsonl",
    "docker-compose",
)


def fail(path: str | Path, message: str) -> None:
    ERRORS.append(f"{path}: {message}")


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def validate_required_files() -> None:
    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            fail(relative, "required file is missing")
    active = list((ROOT / "docs/exec-plans/active").glob("WA-*.md"))
    completed = list((ROOT / "docs/exec-plans/completed").glob("WA-*.md"))
    if not active and not completed:
        fail("docs/exec-plans", "at least one versioned WA ExecPlan is required")
    for relative in MVP_REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            fail(relative, "required local MVP file is missing")


def validate_pdf() -> None:
    path = ROOT / PDF
    if not path.is_file():
        return
    data = path.read_bytes()
    if not data.startswith(b"%PDF-"):
        fail(PDF, "must begin with a PDF header")
    if not data.rstrip().endswith(b"%%EOF"):
        fail(PDF, "must end with a PDF EOF marker")
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    if pages != 13:
        fail(PDF, f"must contain 13 page objects; found {pages}")


def validate_config() -> None:
    try:
        config = tomllib.loads(read(".codex/config.toml"))
    except tomllib.TOMLDecodeError as error:
        fail(".codex/config.toml", f"cannot parse TOML ({error})")
        return
    if config.get("model") != "gpt-5.6-terra":
        fail(".codex/config.toml", "primary model must remain gpt-5.6-terra")
    agents = config.get("agents")
    if not isinstance(agents, dict):
        fail(".codex/config.toml", "[agents] must be a mapping")
        return
    expected = {
        "enabled": True,
        "max_concurrent_threads_per_session": 3,
        "default_subagent_model": "gpt-5.6-terra",
        "default_subagent_reasoning_effort": "medium",
    }
    for key, value in expected.items():
        if agents.get(key) != value:
            fail(".codex/config.toml", f"{key} must remain {value!r}")


def validate_profiles() -> None:
    directory = ROOT / ".codex/agents"
    actual = {path.name for path in directory.glob("*.toml")}
    if actual != set(PROFILES):
        fail(".codex/agents", f"profiles must be exactly {sorted(PROFILES)}")
    names: list[str] = []
    for filename, (name, mode, model, effort) in PROFILES.items():
        path = directory / filename
        if not path.is_file():
            continue
        try:
            profile: dict[str, Any] = tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as error:
            fail(path.relative_to(ROOT), f"cannot parse TOML ({error})")
            continue
        if profile.get("name") != name or profile.get("sandbox_mode") != mode:
            fail(path.relative_to(ROOT), "name or sandbox mode violates role boundary")
        if profile.get("model_reasoning_effort") != effort:
            fail(path.relative_to(ROOT), "reasoning effort changed")
        if model is None:
            if "model" in profile:
                fail(path.relative_to(ROOT), "Reviewer must inherit its model")
        elif profile.get("model") != model:
            fail(path.relative_to(ROOT), f"model must remain {model}")
        instructions = profile.get("developer_instructions")
        if not isinstance(instructions, str) or "AGENTS.md" not in instructions:
            fail(path.relative_to(ROOT), "must require AGENTS.md")
        if name in {"architect", "reviewer"} and "Do not modify" not in str(instructions):
            fail(path.relative_to(ROOT), "read-only role must prohibit modification")
        if name == "builder" and "first repository write" not in str(instructions):
            fail(path.relative_to(ROOT), "Builder must preserve first-write plan rule")
        names.append(str(profile.get("name")))
    if len(names) != len(set(names)):
        fail(".codex/agents", "profile names must be unique")


def validate_skills() -> None:
    directory = ROOT / ".agents/skills"
    actual = {path.name for path in directory.iterdir() if path.is_dir()}
    if actual != set(SKILLS):
        fail(".agents/skills", f"skills must be exactly {sorted(SKILLS)}")
    names: list[str] = []
    for folder, display_name in SKILLS.items():
        skill_path = directory / folder / "SKILL.md"
        manifest = directory / folder / "agents/openai.yaml"
        if not skill_path.is_file() or not manifest.is_file():
            fail(f".agents/skills/{folder}", "SKILL.md and manifest are required")
            continue
        text = skill_path.read_text(encoding="utf-8")
        frontmatter = re.search(r"\A---\s*\nname:\s*([^\n]+)", text)
        if not frontmatter or frontmatter.group(1).strip() != folder:
            fail(skill_path.relative_to(ROOT), "frontmatter name must match folder")
        names.append(frontmatter.group(1).strip() if frontmatter else "")
        manifest_text = manifest.read_text(encoding="utf-8")
        if f'display_name: "{display_name}"' not in manifest_text:
            fail(manifest.relative_to(ROOT), "display name does not match approved skill")
        if f"${folder}" not in manifest_text:
            fail(manifest.relative_to(ROOT), "default prompt must route to this skill")
    if len(names) != len(set(names)):
        fail(".agents/skills", "skill names must be unique")


def validate_documentation() -> None:
    for relative, terms in DOCUMENT_TERMS.items():
        if not (ROOT / relative).is_file():
            continue
        text = read(relative)
        for term in terms:
            if term not in text:
                fail(relative, f"missing required contract term {term!r}")
    surfaces = [*DOCUMENT_TERMS, "AGENT_KIT_SETUP.md"]
    surfaces.extend(
        str(path.relative_to(ROOT))
        for path in (ROOT / ".agents/skills").rglob("*")
        if path.is_file()
    )
    surfaces.extend(
        str(path.relative_to(ROOT))
        for path in (ROOT / ".codex/agents").glob("*.toml")
    )
    for relative in surfaces:
        text = read(relative)
        for stale in STALE_TERMS:
            if stale.lower() in text.lower():
                fail(relative, f"stale unsupported product claim {stale!r}")


def validate_mvp_contracts() -> None:
    """Keep the harness tied to observable local-MVP safety contracts."""
    contracts = {
        "backend/config/settings.py": ("core.middleware.ApiJsonMiddleware", "AUTH_PASSWORD_VALIDATORS"),
        "backend/core/policies.py": ("collection_visibility", '"PARTIAL"', '"FOLLOWERS"'),
        "backend/core/services/idempotency.py": ("IdempotencyConflict", "select_for_update"),
        "backend/core/services/offers.py": ("def decline", "offer_declined"),
        "backend/core/services/listings.py": ("select_for_update", "ListingExists"),
        "backend/core/services/transactions.py": ("complete_due_inspection", "inspection_auto_completed"),
        "backend/core/models.py": ("AuditEventQuerySet", "unique_idempotency_operation_key", "owner_value", "ownership_disclosure"),
        "frontend/src/api/client.js": ("X-CSRFToken", "credentials"),
        "frontend/src/pages/WorkflowPages.jsx": ("Profile visibility", "CommentList", "Report listing", "Unlike"),
        "backend/config/settings_production.py": ("DEBUG = False", "WATCHALOT_DATABASE_PATH", "WATCHALOT_MEDIA_ROOT", "WATCHALOT_THROTTLE_HMAC_KEY", "django.middleware.security.SecurityMiddleware", "core.feature_flags.ProductionCapabilityMiddleware"),
        "backend/core/feature_flags.py": ("ProductionCapabilityMiddleware", "capability_disabled"),
        "backend/core/throttle.py": ("hmac.new", '"offers"', '"reports"'),
        "backend/core/readiness.py": ("persistent_paths_ready", "MEDIA_ROOT"),
        "backend/core/observability.py": ("X-Request-ID", "request_complete", "token_hex"),
        "backend/core/operations/sqlite_backup.py": ("backup", "foreign_key_check", "hmac"),
        "backend/core/operations/media_manifest.py": ("Media manifest", "hmac"),
    }
    for relative, terms in contracts.items():
        text = read(relative)
        for term in terms:
            if term not in text:
                fail(relative, f"missing local MVP contract {term!r}")


def validate_ci_workflow() -> None:
    """Keep candidate-SHA CI least-privilege, pinned, and deterministic."""
    relative = ".github/workflows/verify.yml"
    if not (ROOT / relative).is_file():
        return
    text = read(relative)
    required = (
        "pull_request:",
        "candidate/**",
        "permissions:\n  contents: read",
        "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
        "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
        "actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020",
        'python-version: "3.14"',
        'node-version: "22.17.1"',
        "python -m venv .venv",
        "pip install -r backend/requirements-dev.txt",
        "npm ci --prefix frontend",
        "./scripts/verify.ps1",
        "github.sha",
    )
    for term in required:
        if term not in text:
            fail(relative, f"missing required CI contract {term!r}")
    if not candidate_sha_run_block_is_well_formed(text):
        fail(relative, "Report candidate SHA must use the approved indented block scalar form")
    forbidden = ("secrets.", "deploy", "publish", "stripe", "kyc", "openai", "marketplace")
    lowered = text.lower()
    for term in forbidden:
        if term in lowered:
            fail(relative, f"forbidden CI capability {term!r}")


def candidate_sha_run_block_is_well_formed(text: str) -> bool:
    """Narrow structural check for one approved workflow fragment, not YAML parsing."""
    return bool(re.search(
        r'^      - name: Report candidate SHA\r?\n'
        r'^        shell: pwsh\r?\n'
        r'^        run: \|\r?\n'
        r'^          Write-Host "Candidate SHA: \$\{\{ github\.sha \}\}"\r?$',
        text,
        flags=re.MULTILINE,
    ))


def main() -> int:
    validate_required_files()
    validate_pdf()
    validate_config()
    validate_profiles()
    validate_skills()
    validate_documentation()
    validate_mvp_contracts()
    validate_ci_workflow()
    if ERRORS:
        print("Watchalot harness validation failed:", file=sys.stderr)
        for error in ERRORS:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("Watchalot harness validation passed: 3 specialist profiles, 6 skills, and canonical 13-page PRD.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
