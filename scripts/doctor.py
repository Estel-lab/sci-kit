#!/usr/bin/env python3
"""Full-stack health check for science-pub (manifests, portability, CLIs, links, deps, books, tokens).

Usage:
  python3 scripts/doctor.py --repo-only     # CI / pre-commit safe (no local mounts required)
  python3 scripts/doctor.py                 # Full local WSL/Linux check
  python3 scripts/doctor.py --check-win     # Also check Windows Miniconda + OriginPro COM
"""

from __future__ import annotations

import argparse
import json
import os
import py_compile
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()

# Patterns forbidden in tracked repository files (constructed dynamically so this file stays clean)
FORBIDDEN_PATH_RE = re.compile(
    r"("
    + r"/home/" + r"estel"
    + r"|/mnt/c/Users/" + r"Estel"
    + r"|/mnt/e/" + r"LiuSN"
    + r"|paper-figure-" + r"origin-ppt"
    + r")"
)
FORBIDDEN_SECRET_RE = re.compile(
    r"("
    + r"(?:gh" + r"p_|gh" + r"o_)[A-Za-z0-9_]{16,}"
    + r"|sk-[A-Za-z0-9]{16,}"
    + r"|AIza[0-9A-Za-z_-]{20,}"
    + r"|AKIA[0-9A-Z]{16}"
    + r")"
)


class Doctor:
    def __init__(self) -> None:
        self.ok = 0
        self.warn = 0
        self.fail = 0

    def check(self, cond: bool, label: str, detail: str = "", warn_only: bool = False) -> None:
        if cond:
            self.ok += 1
            print(f"[PASS] {label}" + (f" — {detail}" if detail else ""))
        elif warn_only:
            self.warn += 1
            print(f"[WARN] {label}" + (f" — {detail}" if detail else ""))
        else:
            self.fail += 1
            print(f"[FAIL] {label}" + (f" — {detail}" if detail else ""))


def _tracked_files() -> list[Path]:
    res = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files"],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0:
        return [REPO_ROOT / ln for ln in res.stdout.splitlines() if ln.strip() and (REPO_ROOT / ln).is_file()]
    return [
        p for p in REPO_ROOT.rglob("*")
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
    ]


def check_portability_and_secrets(doc: Doctor) -> None:
    path_hits: list[str] = []
    secret_hits: list[str] = []
    for p in _tracked_files():
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".pdf", ".pptx", ".docx", ".opju", ".ico"}:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        rel = str(p.relative_to(REPO_ROOT))
        if FORBIDDEN_PATH_RE.search(text):
            path_hits.append(rel)
        if FORBIDDEN_SECRET_RE.search(text):
            secret_hits.append(rel)
    doc.check(not path_hits, "No hardcoded local user paths in tracked files", ", ".join(path_hits) if path_hits else "clean")
    doc.check(not secret_hits, "No leaked API keys/tokens in tracked files", ", ".join(secret_hits) if secret_hits else "clean")


def check_python_syntax(doc: Doctor) -> None:
    py_files = [
        REPO_ROOT / "bin/oa-prior-art",
        REPO_ROOT / "bin/audit-submission",
        REPO_ROOT / "bin/audit-visual",
        REPO_ROOT / "bin/lint-talk-typ",
        REPO_ROOT / "bin/sync-metrics",
        REPO_ROOT / "bin/rev-diff",
        *sorted(REPO_ROOT.glob("scripts/*.py")),
        *sorted(REPO_ROOT.glob("skills/*/scripts/*.py")),
        *sorted(REPO_ROOT.glob("tests/*.py")),
    ]
    bad: list[str] = []
    for p in py_files:
        if not p.is_file():
            continue
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as exc:
            bad.append(f"{p.relative_to(REPO_ROOT)}: {exc}")
    doc.check(not bad, f"Python syntax compile ({len(py_files)} scripts)", "; ".join(bad) if bad else "all valid")


def check_shell_syntax(doc: Doctor) -> None:
    sh_files = [
        REPO_ROOT / "bin/lint-manuscript",
        REPO_ROOT / "bin/word2pdf",
        REPO_ROOT / "bin/audit-docx-omml",
        REPO_ROOT / "bin/pan-docx",
        REPO_ROOT / "scripts/link_local.sh",
        REPO_ROOT / ".githooks/pre-commit",
    ]
    existing = [p for p in sh_files if p.is_file()]
    bad: list[str] = []
    for p in existing:
        res = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        if res.returncode != 0:
            bad.append(f"{p.relative_to(REPO_ROOT)}: {res.stderr.strip()}")
    doc.check(not bad, f"Shell syntax check ({len(existing)} scripts)", "; ".join(bad) if bad else "all valid")


def _has_disable_model_invocation(skill_md: Path) -> bool:
    text = skill_md.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return False
    end = text.find("\n---\n", 4)
    if end < 0:
        return False
    frontmatter = text[4:end]
    return bool(re.search(r"(?m)^disable-model-invocation\s*:\s*true\s*$", frontmatter))


def main() -> int:
    ap = argparse.ArgumentParser(description="Health check for science-pub plugin, skills, CLIs, books, and Python deps.")
    ap.add_argument("--repo-only", action="store_true", help="CI/pre-commit mode: validate manifests, syntax, portability, and repo CLI --help without requiring local mounts.")
    ap.add_argument("--check-win", action="store_true", help="Also verify Windows Miniconda Python packages via winpy/python.exe.")
    args = ap.parse_args()

    doc = Doctor()

    # 1. Manifests & owned skill paths
    owned_skills = ("science-pub", "physics-paper-craft", "paper-figure-style", "origin-ppt-ole", "research-talk-ppt")
    plugin_cmd_skills = ("paper", "figure", "ole", "talk", "doc", "prior-art", "lint", "rebuttal", "review", "doctor")
    all_owned_skills = owned_skills + plugin_cmd_skills
    for rel in ("plugin.json", ".claude-plugin/plugin.json", "dependencies.json"):
        p = REPO_ROOT / rel
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            doc.check(isinstance(data, dict), f"Manifest {rel}")
        except Exception as exc:
            doc.check(False, f"Manifest {rel}", str(exc))

    missing_owned = [s for s in all_owned_skills if not (REPO_ROOT / "skills" / s / "SKILL.md").is_file()]
    doc.check(not missing_owned, f"Owned skill SKILL.md ({len(all_owned_skills) - len(missing_owned)}/{len(all_owned_skills)})", ", ".join(missing_owned) if missing_owned else "all present")

    missing_manual_cmd = [
        c for c in plugin_cmd_skills
        if (REPO_ROOT / "skills" / c / "SKILL.md").is_file()
        and not _has_disable_model_invocation(REPO_ROOT / "skills" / c / "SKILL.md")
    ]
    doc.check(
        not missing_manual_cmd,
        f"Plugin /science-pub:<cmd> manual-only ({len(plugin_cmd_skills) - len(missing_manual_cmd)}/{len(plugin_cmd_skills)})",
        ("missing disable-model-invocation: " + ", ".join(missing_manual_cmd)) if missing_manual_cmd else "all zero-context-load",
    )

    # 2. Repo portability, secrets & Python/Shell syntax
    check_portability_and_secrets(doc)
    check_python_syntax(doc)
    check_shell_syntax(doc)

    # 3. Repo CLI & script --help smoke tests (directly against REPO_ROOT)
    smoke_cmds = [
        ("oa-prior-art --help", ["python3", str(REPO_ROOT / "bin/oa-prior-art"), "--help"]),
        ("audit-submission --help", ["python3", str(REPO_ROOT / "bin/audit-submission"), "--help"]),
        ("audit-visual --help", ["python3", str(REPO_ROOT / "bin/audit-visual"), "--help"]),
        ("lint-talk-typ --help", ["python3", str(REPO_ROOT / "bin/lint-talk-typ"), "--help"]),
        ("sync-metrics --help", ["python3", str(REPO_ROOT / "bin/sync-metrics"), "--help"]),
        ("rev-diff --help", ["python3", str(REPO_ROOT / "bin/rev-diff"), "--help"]),
        ("extract_palette.py --help", ["python3", str(REPO_ROOT / "skills/paper-figure-style/scripts/extract_palette.py"), "--help"]),
        ("build_style_gallery.py --help", ["python3", str(REPO_ROOT / "skills/paper-figure-style/scripts/build_style_gallery.py"), "--help"]),
        ("audit_figure_layout.py --help", ["python3", str(REPO_ROOT / "skills/paper-figure-style/scripts/audit_figure_layout.py"), "--help"]),
        ("embed_origin_ole.py --help", ["python3", str(REPO_ROOT / "skills/origin-ppt-ole/scripts/embed_origin_ole.py"), "--help"]),
        ("crop_pdf_evidence.py --help", ["python3", str(REPO_ROOT / "skills/research-talk-ppt/scripts/crop_pdf_evidence.py"), "--help"]),
        ("audit_pptx_deck.py --help", ["python3", str(REPO_ROOT / "skills/research-talk-ppt/scripts/audit_pptx_deck.py"), "--help"]),
        ("audit_physics_prose.py --help", ["python3", str(REPO_ROOT / "skills/physics-paper-craft/scripts/audit_physics_prose.py"), "--help"]),
        ("audit_rebuttal.py --help", ["python3", str(REPO_ROOT / "skills/physics-paper-craft/scripts/audit_rebuttal.py"), "--help"]),
        ("omml_helper.py --help", ["python3", str(REPO_ROOT / "skills/physics-paper-craft/scripts/omml_helper.py"), "--help"]),
        ("audit_docx_omml.py --help", ["python3", str(REPO_ROOT / "skills/physics-paper-craft/scripts/audit_docx_omml.py"), "--help"]),
        ("word2pdf --help", ["bash", str(REPO_ROOT / "bin/word2pdf"), "--help"]),
        ("audit-docx-omml --help", ["bash", str(REPO_ROOT / "bin/audit-docx-omml"), "--help"]),
        ("pan-docx --help", ["bash", str(REPO_ROOT / "bin/pan-docx"), "--help"]),
        ("build_reference_docx.py --help", ["python3", str(REPO_ROOT / "scripts/build_reference_docx.py"), "--help"]),
    ]
    for tmpl in ("templates/ucas_reference.docx", "templates/academic_reference.docx", "templates/ucas_article.tex", "templates/revtex_prl_4page.tex", "templates/modern_report.typ", "templates/ucas_note.typ", "templates/touying_talk.typ"):
        tp = REPO_ROOT / tmpl
        doc.check(tp.is_file() and tp.stat().st_size > 500, f"Document template {tmpl}")
    for label, cmd in smoke_cmds:
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
            doc.check(True, f"CLI smoke: {label}")
        except Exception as exc:
            doc.check(False, f"CLI smoke: {label}", str(exc))

    if args.repo_only:
        print(f"\nSummary (--repo-only): PASS={doc.ok}, WARN={doc.warn}, FAIL={doc.fail}")
        return 1 if doc.fail > 0 else 0

    # 4. Plugin mount & owned skill symlinks + no duplicate dirs in ~/.gemini/config/skills
    plug = HOME / ".gemini/config/plugins/science-pub"
    doc.check(plug.is_symlink() and plug.resolve() == REPO_ROOT.resolve(), "Antigravity plugin mount", str(plug))

    for s in owned_skills:
        sym = HOME / ".agents/skills" / s
        dup = HOME / ".gemini/config/skills" / s
        doc.check(sym.is_symlink() and sym.resolve() == (REPO_ROOT / "skills" / s).resolve(), f"Shared skill link ~/.agents/skills/{s}")
        doc.check(not dup.exists() and not dup.is_symlink(), f"No duplicate ~/.gemini/config/skills/{s}", "already mounted via plugin", warn_only=True)

    shadowed_cmds = [
        c for c in plugin_cmd_skills
        if (HOME / ".agents/skills" / c).exists()
        or (HOME / ".agents/skills" / c).is_symlink()
        or (HOME / ".gemini/config/skills" / c).exists()
        or (HOME / ".gemini/config/skills" / c).is_symlink()
    ]
    doc.check(
        not shadowed_cmds,
        f"Plugin /science-pub:<cmd> unshadowed ({len(plugin_cmd_skills) - len(shadowed_cmds)}/{len(plugin_cmd_skills)})",
        ("shadowed by standalone skill: " + ", ".join(shadowed_cmds)) if shadowed_cmds else "all plugin-namespaced",
    )

    # 5. Referenced external & companion skills
    deps = json.loads((REPO_ROOT / "dependencies.json").read_text(encoding="utf-8"))
    missing_refs: list[str] = []
    drifted_manual: list[str] = []
    total_refs = 0
    total_manual = 0
    for grp in ("companion_repos", "external_skills"):
        for item in deps.get(grp, []):
            total_refs += 1
            lp = Path(item["local_path"]).expanduser()
            skill_md = lp / "SKILL.md"
            if not skill_md.is_file():
                missing_refs.append(f"{item['name']} ({lp})")
                continue
            if str(item.get("invocation", "")).lower().startswith("manual"):
                total_manual += 1
                if not _has_disable_model_invocation(skill_md):
                    drifted_manual.append(item["name"])
    doc.check(not missing_refs, f"Referenced skills ({total_refs - len(missing_refs)}/{total_refs})", ", ".join(missing_refs) if missing_refs else "all present")
    doc.check(
        not drifted_manual,
        f"Manual-only skills disable-model-invocation ({total_manual - len(drifted_manual)}/{total_manual})",
        ("missing flag (upstream overwrite?): " + ", ".join(drifted_manual)) if drifted_manual else "all locked",
    )
    ppt_guard = HOME / ".agents/skills/ppt-master/scripts/attribution_guard.py"
    if ppt_guard.is_file():
        res = subprocess.run([sys.executable, str(ppt_guard)], capture_output=True, text=True, timeout=15)
        doc.check(res.returncode == 0, "ppt-master attribution_guard.py", "OK" if res.returncode == 0 else res.stderr.strip()[:120])

    # 6. Local CLI symlinks
    for cli in ("oa-prior-art", "lint-manuscript", "lint-talk-typ", "sync-metrics", "rev-diff", "word2pdf", "audit-docx-omml", "pan-docx", "audit-submission", "audit-visual"):
        lp = HOME / ".local/bin" / cli
        doc.check(lp.is_symlink() and lp.resolve() == (REPO_ROOT / "bin" / cli).resolve(), f"CLI link ~/.local/bin/{cli}")

    # 7. WSL Python packages & Vale
    wsl_mods = ["matplotlib", "pymupdf", "pptx", "lxml", "PIL", "yaml", "cmcrameri", "palettable", "tol_colors", "scienceplots", "tueplots", "pathops", "uharfbuzz", "xlsxwriter"]
    missing_mods = []
    for m in wsl_mods:
        try:
            __import__(m)
        except Exception:
            missing_mods.append(m)
    doc.check(not missing_mods, f"WSL Python packages ({len(wsl_mods) - len(missing_mods)}/{len(wsl_mods)})", ", ".join(missing_mods) if missing_mods else "all installed")
    doc.check(shutil.which("vale") is not None, "Vale linter binary", shutil.which("vale") or "not on PATH", warn_only=True)
    doc.check(shutil.which("pandoc") is not None, "Pandoc binary (native OMML)", shutil.which("pandoc") or "not on PATH", warn_only=True)
    doc.check(shutil.which("typst") is not None, "Typst binary (fast PDF notes)", shutil.which("typst") or "not installed (optional)", warn_only=True)
    win_lmk = sorted(Path("/").glob("mnt/c/texlive/*/bin/windows/latexmk.exe"))
    lmk_info = shutil.which("latexmk") or (str(win_lmk[-1]) if win_lmk else "not installed (optional)")
    doc.check(shutil.which("latexmk") is not None or bool(win_lmk), "latexmk (.tex -> PDF via WSL or Win TeX Live)", lmk_info, warn_only=True)

    # 8. NASA ADS token & permissions
    ads_file = HOME / ".config/oa-prior-art/ads_token"
    has_env = bool(os.environ.get("ADS_API_KEY") or os.environ.get("NASA_ADS_TOKEN"))
    if ads_file.is_file():
        mode = stat.S_IMODE(ads_file.stat().st_mode)
        doc.check(bool(ads_file.read_text(encoding="utf-8").strip()), "NASA ADS token file", f"mode={oct(mode)}")
        doc.check((mode & 0o077) == 0, "NASA ADS token permissions (0600)", f"actual={oct(mode)}", warn_only=True)
    else:
        doc.check(has_env, "NASA ADS token", "env set" if has_env else "not configured (optional)", warn_only=True)

    # 9. Local 6-book corpus via book_lookup.py
    lookup_py = HOME / "src/sci-writing-craft/scripts/book_lookup.py"
    if lookup_py.is_file():
        res = subprocess.run(["python3", str(lookup_py), "--list"], capture_output=True, text=True)
        books = [ln for ln in res.stdout.splitlines() if ln.strip().startswith("- ")]
        doc.check(res.returncode == 0 and len(books) >= 6, f"Local textbook corpus ({len(books)} books)", "booth/gastel/glasman/higham/rougier/schimel")
    else:
        doc.check(False, "sci-writing-craft book_lookup.py", str(lookup_py), warn_only=True)

    # 10. Optional Windows Miniconda check
    if args.check_win:
        candidates: list[Path] = []
        if os.environ.get("WIN_PYTHON"):
            candidates.append(Path(os.environ["WIN_PYTHON"]))
        winpy_bin = shutil.which("winpy")
        for pat in (
            "/mnt/c/Users/*/miniconda3/python.exe",
            "/mnt/c/Users/*/anaconda3/python.exe",
        ):
            candidates.extend(sorted(Path("/").glob(pat.lstrip("/"))))
        win_py = next((p for p in candidates if p.is_file()), None)
        if win_py is not None:
            cmd = [str(win_py), "-c", "import matplotlib, pptx, cmcrameri, palettable, tol_colors, originpro, win32com.client; print('OK')"]
            res = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20)
            doc.check(res.returncode == 0, "Windows Miniconda scientific + COM stack", res.stdout.strip() or res.stderr.strip()[:120])
        elif winpy_bin:
            cmd = [winpy_bin, "-c", "import matplotlib, pptx, cmcrameri, palettable, tol_colors, originpro, win32com.client; print('OK')"]
            res = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20)
            doc.check(res.returncode == 0, "Windows Miniconda scientific + COM stack", res.stdout.strip() or res.stderr.strip()[:120])
        else:
            doc.check(False, "Windows Miniconda python.exe", "not found (set WIN_PYTHON)", warn_only=True)

    print(f"\nSummary: PASS={doc.ok}, WARN={doc.warn}, FAIL={doc.fail}")
    return 1 if doc.fail > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
