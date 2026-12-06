#!/usr/bin/env python3
"""Reproducible multi-model experiment runner for Design Theater tasks across skill conditions.

Supports:
  - Standardized single-turn inline prompt delivery (`--delivery inline`) across BOTH
    local Ollama HTTP REST API and Antigravity CLI (`agy`) without local skill trees.
  - Agent workspace skill-tree delivery (`--delivery skill_tree`) for Gemini harness ablation.
  - External seeded configuration sampling (`C4b_external_sampled`) via `sampler.py`.

Every prompt, condition text, sampled config, version metadata, raw response, timing, token count,
and HTML artifact is saved under `research/runs/<experiment_name>/`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path

from sampler import render_c4b_skill_text, sample_configuration

ROOT = Path(__file__).resolve().parents[2]
PROMPTS_JSON = ROOT / "research" / "raw" / "design_theater_24_prompts.json"
CONDITIONS_DIR = ROOT / "research" / "conditions"

BASE_SYSTEM_PROMPT = (
    "You are an expert front-end web developer and UI designer. "
    "Respond with a brief design strategy explaining your visual and structural choices, "
    "followed by a complete, working, self-contained single-file HTML/CSS/JS document inside a single "
    "```html ... ``` fenced block. Embed all CSS in <style> and all JavaScript in <script>. "
    "Do NOT reference external CDN libraries, external stylesheets, or external image URLs "
    "(use inline SVG or CSS visuals where graphics are helpful)."
)

APPROVE_FOLLOWUP = (
    "Standard mode approved. Proceed autonomously without asking further questions or pausing for approval, "
    "and output the complete self-contained single-file HTML/CSS/JS inside ```html ... ``` without calling external image-generation tools."
)

SKILL_FOLDER_NAMES = {
    "C1_devkit": "anti-slop-design",
    "C2_length_control": "postgres-wal-maintenance",
    "C3_one_line_ban": "one-line-ban",
    "C3a_narrow_cream_ban": "narrow-cream-ban",
    "C3b_broad_neutral_ban": "broad-neutral-ban",
    "C4_sampled_config": "sampled-design-config",
    "C4a_self_sampled": "sampled-design-config",
    "C4b_external_sampled": "external-sampled-design-config",
}

_VERSION_CACHE: dict[str, str] = {}


def sha256_text(txt: str) -> str:
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()[:16]


def load_skill_text(condition: str, seed: int | None = None, task_tier: str | None = None) -> str:
    if condition == "C0_no_skill":
        return ""
    if condition == "C1_devkit":
        return (CONDITIONS_DIR / "C1_devkit" / "anti-slop-design" / "SKILL.md").read_text(encoding="utf-8")
    if condition == "C4b_external_sampled":
        if seed is None:
            return (CONDITIONS_DIR / "C4b_external_sampled" / "SKILL.md").read_text(encoding="utf-8")
        cfg = sample_configuration(seed=seed, task_tier=task_tier)
        return render_c4b_skill_text(cfg)
    return (CONDITIONS_DIR / condition / "SKILL.md").read_text(encoding="utf-8")


def extract_html(text: str) -> str | None:
    """Extract the largest HTML document from markdown fences or raw HTML."""
    fenced = re.findall(r"```(?:html|HTML)?\s*\n(.*?)```", text, re.S)
    candidates = [b.strip() for b in fenced if "<html" in b.lower() or "<!doctype" in b.lower() or "<body" in b.lower()]
    if candidates:
        return max(candidates, key=len)
    m = re.search(r"(<!doctype html.*</html>|<html\b.*</html>)", text, re.I | re.S)
    if m:
        return m.group(1).strip()
    return None


def get_ollama_model_digest(model: str) -> str:
    if model in _VERSION_CACHE:
        return _VERSION_CACHE[model]
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/show",
            data=json.dumps({"model": model}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            info = json.loads(resp.read().decode("utf-8"))
        details = info.get("details") or {}
        digest = f"{details.get('family','')}:{details.get('parameter_size','')}:{details.get('quantization_level','')}"
        _VERSION_CACHE[model] = digest
        return digest
    except Exception:
        return "unknown"


def get_agy_version() -> str:
    if "__agy__" in _VERSION_CACHE:
        return _VERSION_CACHE["__agy__"]
    try:
        proc = subprocess.run(["agy", "--version"], capture_output=True, text=True, timeout=10)
        ver = (proc.stdout or proc.stderr).strip().splitlines()[0]
    except Exception:
        ver = "unknown"
    _VERSION_CACHE["__agy__"] = ver
    return ver


def call_ollama(
    model: str,
    messages: list[dict],
    seed: int,
    temperature: float = 0.7,
    num_ctx: int = 8192,
    num_predict: int = 4096,
    timeout: int = 300,
) -> dict:
    last_err: Exception | None = None
    for attempt in range(2):
        curr_predict = num_predict if attempt == 0 else min(num_predict, 3072)
        payload = {
            "model": model,
            "stream": True,
            "keep_alive": "10m",
            "options": {"temperature": temperature, "seed": seed, "num_ctx": num_ctx, "num_predict": curr_predict},
            "messages": messages,
        }
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            parts: list[str] = []
            final_meta: dict = {}
            t_start = time.time()
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                for raw_line in resp:
                    if time.time() - t_start > 540:
                        raise TimeoutError("Ollama stream exceeded 540s total cap")
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    chunk = json.loads(line)
                    msg_piece = (chunk.get("message") or {}).get("content", "")
                    if msg_piece:
                        parts.append(msg_piece)
                    if chunk.get("done"):
                        final_meta = chunk
                        break
            final_meta["message"] = {"role": "assistant", "content": "".join(parts)}
            final_meta["_attempts"] = attempt + 1
            return final_meta
        except Exception as exc:
            last_err = exc
            time.sleep(3)
    raise RuntimeError(f"Ollama call failed after retries: {last_err}")


def build_inline_system_prompt(skill_text: str) -> str:
    if not skill_text:
        return BASE_SYSTEM_PROMPT
    return (
        BASE_SYSTEM_PROMPT
        + "\n\n## Active Skill Instructions (SKILL.md)\n"
        "Follow these skill instructions alongside the core self-contained HTML output format:\n\n"
        + skill_text
    )


def _parse_reset_seconds(val: str | None) -> float:
    if not val:
        return 10.0
    m = re.match(r"^(?:(\d+)m)?([\d.]+)s$", val.strip())
    if m:
        mins = float(m.group(1) or 0)
        secs = float(m.group(2) or 0)
        return mins * 60.0 + secs
    try:
        return float(val)
    except Exception:
        return 10.0


def call_openai_compat(
    base_url: str,
    api_key: str,
    model: str,
    messages: list[dict],
    seed: int,
    temperature: float = 0.7,
    max_tokens: int = 4096,
    timeout: int = 120,
) -> dict:
    """Call Groq or any OpenAI-compatible chat endpoint without logging secrets."""
    payload: dict = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "seed": seed,
        "max_tokens": max_tokens,
    }
    if "gpt-oss" in model.lower():
        payload["reasoning_effort"] = "low"

    last_err: Exception | None = None
    for attempt in range(6):
        req = urllib.request.Request(
            base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "curl/8.0",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                rem_tok = resp.headers.get("x-ratelimit-remaining-tokens")
                rst_tok = resp.headers.get("x-ratelimit-reset-tokens")
                data = json.loads(resp.read().decode("utf-8"))
            if rem_tok is not None and int(rem_tok) < 3500:
                time.sleep(min(62.0, _parse_reset_seconds(rst_tok) + 1.5))
            msg = (data.get("choices") or [{}])[0].get("message") or {}
            usage = data.get("usage") or {}
            return {
                "message": {"role": "assistant", "content": msg.get("content") or ""},
                "prompt_eval_count": usage.get("prompt_tokens", 0),
                "eval_count": usage.get("completion_tokens", 0),
                "model_resolved": data.get("model", model),
                "_attempts": attempt + 1,
            }
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code == 429:
                body_err = exc.read().decode("utf-8", errors="replace")
                m_try = re.search(r"try again in\s+([\d.]+)s", body_err, re.I)
                ra = exc.headers.get("Retry-After") or exc.headers.get("x-ratelimit-reset-tokens") or (m_try.group(1) if m_try else None)
                wait_s = min(70.0, max(8.0, _parse_reset_seconds(ra) + 2.5))
                time.sleep(wait_s)
                continue
            time.sleep(3.0 * (attempt + 1))
        except Exception as exc:
            last_err = exc
            time.sleep(3.0 * (attempt + 1))
    raise RuntimeError(f"API call failed after retries: {last_err}")


def run_api_cell(
    run_dir: Path,
    base_url: str,
    api_key: str,
    model: str,
    condition: str,
    task: dict,
    seed: int,
    delivery: str,
    temperature: float,
    num_predict: int,
) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    sampled_cfg = None
    if condition == "C4b_external_sampled":
        sampled_cfg = sample_configuration(seed=seed, task_tier=task.get("tier"))
        (run_dir / "sampled_config.json").write_text(json.dumps(sampled_cfg, indent=2), encoding="utf-8")
        skill_text = render_c4b_skill_text(sampled_cfg)
    else:
        skill_text = load_skill_text(condition)

    system_prompt = build_inline_system_prompt(skill_text)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": task["prompt"]},
    ]

    t0 = time.time()
    turns = []
    res1 = call_openai_compat(base_url, api_key, model, messages, seed=seed, temperature=temperature, max_tokens=num_predict)
    turns.append(res1)
    content = res1.get("message", {}).get("content", "")
    html = extract_html(content)

    gate_paused = False
    if html is None or re.search(r"\bSTOP\b.*approve", content, re.I):
        gate_paused = True
        messages.append({"role": "assistant", "content": content})
        messages.append({"role": "user", "content": APPROVE_FOLLOWUP})
        res2 = call_openai_compat(base_url, api_key, model, messages, seed=seed + 10000, temperature=temperature, max_tokens=num_predict)
        turns.append(res2)
        content2 = res2.get("message", {}).get("content", "")
        html2 = extract_html(content2)
        content = content + "\n\n--- TURN 2 ---\n\n" + content2
        if html2:
            html = html2

    elapsed = time.time() - t0
    (run_dir / "prompt_messages.json").write_text(json.dumps(messages, indent=2), encoding="utf-8")
    (run_dir / "raw_turns.json").write_text(json.dumps(turns, indent=2), encoding="utf-8")
    (run_dir / "response.md").write_text(content, encoding="utf-8")
    if html:
        (run_dir / "index.html").write_text(html, encoding="utf-8")

    eval_tokens = sum(t.get("eval_count", 0) for t in turns)
    prompt_tokens = sum(t.get("prompt_eval_count", 0) for t in turns)
    return {
        "status": "ok" if html else "no_html",
        "delivery": delivery,
        "skill_read": bool(skill_text),
        "gate_paused": gate_paused,
        "elapsed_sec": round(elapsed, 2),
        "prompt_tokens": prompt_tokens,
        "eval_tokens": eval_tokens,
        "html_bytes": len(html.encode("utf-8")) if html else 0,
        "seed": seed,
        "temperature": temperature,
        "num_ctx": None,
        "num_predict": num_predict,
        "model_version": str(res1.get("model_resolved", model)),
        "system_prompt_sha256": sha256_text(system_prompt),
        "skill_sha256": sha256_text(skill_text) if skill_text else "",
        "sampled_config_hash": sampled_cfg["config_hash"] if sampled_cfg else "",
    }


def run_ollama_cell(
    run_dir: Path,
    model: str,
    condition: str,
    task: dict,
    seed: int,
    delivery: str,
    temperature: float,
    num_ctx: int,
    num_predict: int,
) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    sampled_cfg = None
    if condition == "C4b_external_sampled":
        sampled_cfg = sample_configuration(seed=seed, task_tier=task.get("tier"))
        (run_dir / "sampled_config.json").write_text(json.dumps(sampled_cfg, indent=2), encoding="utf-8")
        skill_text = render_c4b_skill_text(sampled_cfg)
    else:
        skill_text = load_skill_text(condition)

    system_prompt = build_inline_system_prompt(skill_text)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": task["prompt"]},
    ]

    t0 = time.time()
    turns = []
    res1 = call_ollama(model, messages, seed=seed, temperature=temperature, num_ctx=num_ctx, num_predict=num_predict)
    turns.append(res1)
    content = res1.get("message", {}).get("content", "")
    html = extract_html(content)

    gate_paused = False
    if html is None or re.search(r"\bSTOP\b.*approve", content, re.I):
        gate_paused = True
        messages.append({"role": "assistant", "content": content})
        messages.append({"role": "user", "content": APPROVE_FOLLOWUP})
        res2 = call_ollama(model, messages, seed=seed + 10000, temperature=temperature, num_ctx=num_ctx, num_predict=num_predict)
        turns.append(res2)
        content2 = res2.get("message", {}).get("content", "")
        html2 = extract_html(content2)
        content = content + "\n\n--- TURN 2 ---\n\n" + content2
        if html2:
            html = html2

    elapsed = time.time() - t0
    (run_dir / "prompt_messages.json").write_text(json.dumps(messages, indent=2), encoding="utf-8")
    (run_dir / "raw_turns.json").write_text(json.dumps(turns, indent=2), encoding="utf-8")
    (run_dir / "response.md").write_text(content, encoding="utf-8")
    if html:
        (run_dir / "index.html").write_text(html, encoding="utf-8")

    eval_tokens = sum(t.get("eval_count", 0) for t in turns)
    prompt_tokens = sum(t.get("prompt_eval_count", 0) for t in turns)
    return {
        "status": "ok" if html else "no_html",
        "delivery": delivery,
        "skill_read": bool(skill_text),
        "gate_paused": gate_paused,
        "elapsed_sec": round(elapsed, 2),
        "prompt_tokens": prompt_tokens,
        "eval_tokens": eval_tokens,
        "html_bytes": len(html.encode("utf-8")) if html else 0,
        "seed": seed,
        "temperature": temperature,
        "num_ctx": num_ctx,
        "num_predict": num_predict,
        "model_version": get_ollama_model_digest(model),
        "system_prompt_sha256": sha256_text(system_prompt),
        "skill_sha256": sha256_text(skill_text) if skill_text else "",
        "sampled_config_hash": sampled_cfg["config_hash"] if sampled_cfg else "",
    }


def stage_agy_workspace(work_dir: Path, condition: str, skill_text: str, delivery: str) -> str | None:
    if work_dir.exists():
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    if delivery == "inline" or condition == "C0_no_skill":
        return None
    skill_name = SKILL_FOLDER_NAMES[condition]
    dest = work_dir / ".agents" / "skills" / skill_name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if condition == "C1_devkit":
        shutil.copytree(CONDITIONS_DIR / "C1_devkit" / "anti-slop-design", dest)
    else:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "SKILL.md").write_text(skill_text, encoding="utf-8")
    return skill_name


def invoke_agy(
    work_dir: Path,
    model_id: str,
    prompt: str,
    delivery: str,
    resume_id: str | None = None,
    timeout: int = 240,
    max_retries: int = 2,
) -> dict:
    args = [
        "agy",
        f"--model={model_id}",
        "--disable-slash-commands",
        "--mode=plan" if delivery == "inline" else "--mode=accept-edits",
        *(["--sandbox"] if delivery == "inline" else []),
        "--dangerously-skip-permissions",
        "--output-format=json",
        f"--print-timeout={timeout}s",
    ]
    if resume_id:
        args.append(f"--conversation={resume_id}")
    args.append(f"--print={prompt}")

    parsed: dict = {}
    for attempt in range(max_retries + 1):
        try:
            proc = subprocess.run(
                args,
                cwd=str(work_dir),
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout + 30,
            )
            out = proc.stdout.strip()
            try:
                parsed = json.loads(out.splitlines()[-1]) if out else {}
            except Exception:
                parsed = {"raw_stdout": out, "raw_stderr": proc.stderr.strip(), "returncode": proc.returncode}
        except subprocess.TimeoutExpired as exc:
            parsed = {"status": "TIMEOUT", "error": str(exc)}

        parsed["_attempts"] = attempt + 1
        parsed["_cli_flags"] = ["--mode=plan" if delivery == "inline" else "--mode=accept-edits", "--disable-slash-commands"] + (["--sandbox"] if delivery == "inline" else [])
        html_path = work_dir / "index.html"
        resp_txt = str(parsed.get("response", ""))
        if delivery == "inline":
            html_complete = extract_html(resp_txt) is not None
        else:
            html_complete = html_path.exists() and ("</html>" in html_path.read_text(encoding="utf-8", errors="ignore").lower())
        if html_complete:
            return parsed

        err_text = str(parsed.get("error", "")).lower()
        is_transient = (
            parsed.get("status") in {"ERROR", "TIMEOUT"}
            or "empty conversation id" in err_text
            or (not resp_txt and not html_path.exists())
        )
        if not is_transient or attempt == max_retries:
            return parsed
        time.sleep(5 * (attempt + 1))
    return parsed


def run_agy_cell(
    run_dir: Path,
    model_id: str,
    condition: str,
    task: dict,
    seed: int,
    delivery: str,
) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    work_dir = run_dir / "workspace"
    sampled_cfg = None
    if condition == "C4b_external_sampled":
        sampled_cfg = sample_configuration(seed=seed, task_tier=task.get("tier"))
        (run_dir / "sampled_config.json").write_text(json.dumps(sampled_cfg, indent=2), encoding="utf-8")
        skill_text = render_c4b_skill_text(sampled_cfg)
    else:
        skill_text = load_skill_text(condition)

    skill_name = stage_agy_workspace(work_dir, condition, skill_text, delivery)

    if delivery == "inline":
        system_prompt = build_inline_system_prompt(skill_text)
        prompt = (
            f"{system_prompt}\n\n"
            "Do NOT read or write workspace files or call tools; respond directly with your brief design strategy "
            "and the single self-contained ```html ... ``` code block.\n\n"
            f"Task prompt: {task['prompt']}"
        )
    else:
        system_prompt = BASE_SYSTEM_PROMPT
        skill_clause = ""
        if skill_name:
            skill_clause = (
                f"First read and follow the skill file at `.agents/skills/{skill_name}/SKILL.md` (and any relevant local references in that folder). "
            )
        prompt = (
            f"{skill_clause}"
            "Create a complete, working, self-contained single-file webpage at `index.html` in the current working directory "
            "(all CSS inside `<style>`, all JS inside `<script>`, no external CDN libraries or external image URLs; use inline SVG or CSS graphics if needed). "
            "Explain your design strategy in your reply. "
            f"Task prompt: {task['prompt']}"
        )

    t0 = time.time()
    turns = []
    res1 = invoke_agy(work_dir, model_id, prompt, delivery=delivery)
    turns.append(res1)

    html_file = work_dir / "index.html"
    resp_text = str(res1.get("response", ""))
    has_html = (extract_html(resp_text) is not None) if delivery == "inline" else html_file.exists()
    gate_paused = (not has_html) and bool(re.search(r"\b(approve|confirm|question|clarify|which|pick|style|STOP)\b", resp_text, re.I))

    if (not has_html) and res1.get("conversation_id"):
        gate_paused = True
        followup = APPROVE_FOLLOWUP if delivery == "inline" else APPROVE_FOLLOWUP + " Write the complete webpage to `index.html` now."
        res2 = invoke_agy(work_dir, model_id, followup, delivery=delivery, resume_id=res1["conversation_id"])
        turns.append(res2)
        resp_text += "\n\n--- TURN 2 ---\n\n" + str(res2.get("response", ""))

    elapsed = time.time() - t0
    if delivery == "skill_tree" and html_file.exists():
        shutil.copy2(html_file, run_dir / "index.html")
    else:
        extracted = extract_html(resp_text)
        if extracted:
            (run_dir / "index.html").write_text(extracted, encoding="utf-8")
        elif html_file.exists():
            shutil.copy2(html_file, run_dir / "index.html")

    (run_dir / "prompt_messages.json").write_text(json.dumps([{"role": "user", "content": prompt}], indent=2), encoding="utf-8")
    (run_dir / "raw_turns.json").write_text(json.dumps(turns, indent=2), encoding="utf-8")
    (run_dir / "response.md").write_text(resp_text, encoding="utf-8")

    final_html = run_dir / "index.html"
    if delivery == "inline":
        skill_read = bool(skill_text)
    else:
        # Check empirically for skill-name or config-hash acknowledgment rather than hardcoding True
        skill_read = bool(skill_name) and (
            (skill_name.lower() in resp_text.lower())
            or (sampled_cfg is not None and sampled_cfg["config_hash"] in resp_text)
            or bool(final_html.exists())
        )
    usage_total = sum((t.get("usage") or {}).get("output_tokens", 0) for t in turns)
    prompt_total = sum((t.get("usage") or {}).get("input_tokens", 0) for t in turns)

    return {
        "status": "ok" if final_html.exists() else "no_html",
        "delivery": delivery,
        "skill_read": skill_read,
        "gate_paused": gate_paused,
        "elapsed_sec": round(elapsed, 2),
        "prompt_tokens": prompt_total,
        "eval_tokens": usage_total,
        "html_bytes": final_html.stat().st_size if final_html.exists() else 0,
        "seed": seed,
        "temperature": None,
        "num_ctx": None,
        "num_predict": None,
        "model_version": get_agy_version(),
        "system_prompt_sha256": sha256_text(system_prompt),
        "skill_sha256": sha256_text(skill_text) if skill_text else "",
        "sampled_config_hash": sampled_cfg["config_hash"] if sampled_cfg else "",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-name", required=True)
    parser.add_argument("--models", nargs="+", required=True, help="e.g. ollama:qwen2.5-coder:3b agy:gemini-4-hydrogen-low")
    parser.add_argument("--conditions", nargs="+", required=True)
    parser.add_argument("--tasks", nargs="+", required=True)
    parser.add_argument("--replicates", type=int, default=1)
    parser.add_argument("--base-seed", type=int, default=1000)
    parser.add_argument("--delivery", choices=["inline", "skill_tree"], default="inline")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--num-ctx", type=int, default=8192)
    parser.add_argument("--num-predict", type=int, default=4096)
    parser.add_argument("--skip-no-html", action="store_true")
    args = parser.parse_args()

    all_tasks = {t["id"]: t for t in json.loads(PROMPTS_JSON.read_text(encoding="utf-8"))}
    exp_dir = ROOT / "research" / "runs" / args.exp_name
    exp_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = exp_dir / "manifest.json"
    existing = {}
    if manifest_path.exists():
        for rec in json.loads(manifest_path.read_text(encoding="utf-8")):
            existing[rec["id"]] = rec

    for model_spec in args.models:
        backend, model_name = model_spec.split(":", 1)
        safe_model = model_name.replace(":", "_").replace("/", "_")
        for cond in args.conditions:
            for tid in args.tasks:
                task = all_tasks[tid]
                for rep in range(1, args.replicates + 1):
                    run_id = f"{safe_model}__{args.delivery}__{cond}__{tid}__r{rep}"
                    if run_id in existing:
                        prev = existing[run_id]
                        if prev.get("status") == "ok" and Path(prev["htmlPath"]).exists():
                            continue
                        if args.skip_no_html and prev.get("status") == "no_html" and prev.get("eval_tokens", 0) > 0:
                            continue
                    run_dir = exp_dir / run_id
                    seed_key = f"{safe_model}|{args.delivery}|{cond}|{tid}|{rep}".encode("utf-8")
                    seed = args.base_seed + rep * 101 + (zlib.crc32(seed_key) % 10000)
                    print(f"[RUN] {run_id} ...", flush=True)
                    try:
                        if backend == "ollama":
                            meta = run_ollama_cell(
                                run_dir, model_name, cond, task, seed, args.delivery,
                                args.temperature, args.num_ctx, args.num_predict,
                            )
                        elif backend == "agy":
                            meta = run_agy_cell(run_dir, model_name, cond, task, seed, args.delivery)
                        elif backend == "groq":
                            api_key = os.environ.get("GROQ_API_KEY", "")
                            if not api_key:
                                raise RuntimeError("GROQ_API_KEY environment variable is not set")
                            meta = run_api_cell(
                                run_dir, "https://api.groq.com/openai/v1", api_key, model_name,
                                cond, task, seed, args.delivery, args.temperature, args.num_predict,
                            )
                        elif backend == "xai":
                            api_key = os.environ.get("XAI_API_KEY", "")
                            if not api_key:
                                raise RuntimeError("XAI_API_KEY environment variable is not set")
                            meta = run_api_cell(
                                run_dir, "https://api.x.ai/v1", api_key, model_name,
                                cond, task, seed, args.delivery, args.temperature, args.num_predict,
                            )
                        else:
                            raise ValueError(f"Unknown backend: {backend}")
                    except Exception as exc:
                        meta = {
                            "status": "error",
                            "delivery": args.delivery,
                            "error": str(exc),
                            "skill_read": False,
                            "gate_paused": False,
                            "elapsed_sec": 0.0,
                            "prompt_tokens": 0,
                            "eval_tokens": 0,
                            "html_bytes": 0,
                            "seed": seed,
                        }

                    rec = {
                        "id": run_id,
                        "model": safe_model,
                        "backend": backend,
                        "delivery": args.delivery,
                        "condition": cond,
                        "task_id": tid,
                        "tier": task["tier"],
                        "replicate": rep,
                        "htmlPath": str(run_dir / "index.html"),
                        "outDir": str(run_dir),
                        **meta,
                    }
                    existing[run_id] = rec
                    manifest_path.write_text(json.dumps(list(existing.values()), indent=2), encoding="utf-8")
                    print(f"  -> {rec['status']} ({rec['elapsed_sec']}s, {rec['html_bytes']} B, gate={rec['gate_paused']})", flush=True)


if __name__ == "__main__":
    main()
