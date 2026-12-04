#!/usr/bin/env python3
"""Reproducible multi-model experiment runner for Design Theater tasks across 5 skill conditions.

Supports:
  - Local Ollama models via HTTP REST API (`http://127.0.0.1:11434/api/chat`)
  - Antigravity CLI (`agy`) in isolated per-run workspace directories with `.agents/skills/`

Every prompt, condition text, raw transcript/JSON response, timing, token count, and HTML artifact
is saved under `research/runs/<experiment_name>/`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import time
import urllib.request
import zlib
from pathlib import Path

ROOT = Path(r"c:\Users\SUBASH\Desktop\research paper")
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
    "C4_sampled_config": "sampled-design-config",
}


def load_skill_text(condition: str) -> str:
    if condition == "C0_no_skill":
        return ""
    if condition == "C1_devkit":
        return (CONDITIONS_DIR / "C1_devkit" / "anti-slop-design" / "SKILL.md").read_text(encoding="utf-8")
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


def call_ollama(
    model: str,
    messages: list[dict],
    seed: int,
    temperature: float = 0.7,
    num_ctx: int = 6144,
    num_predict: int = 2200,
    timeout: int = 240,
) -> dict:
    last_err: Exception | None = None
    for attempt in range(2):
        curr_predict = num_predict if attempt == 0 else min(num_predict, 1800)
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
                    if time.time() - t_start > 420:
                        raise TimeoutError("Ollama stream exceeded 420s total cap")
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


def run_ollama_cell(run_dir: Path, model: str, condition: str, task: dict, replicate: int, seed: int) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    skill_text = load_skill_text(condition)
    system_prompt = BASE_SYSTEM_PROMPT
    if skill_text:
        system_prompt += (
            "\n\n## Active Skill Instructions (SKILL.md)\n"
            "Follow these skill instructions alongside the core self-contained HTML output format:\n\n"
            + skill_text
        )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": task["prompt"]},
    ]

    t0 = time.time()
    turns = []
    res1 = call_ollama(model, messages, seed=seed)
    turns.append(res1)
    content = res1.get("message", {}).get("content", "")
    html = extract_html(content)

    gate_paused = False
    if html is None or re.search(r"\bSTOP\b.*approve", content, re.I):
        gate_paused = True
        messages.append({"role": "assistant", "content": content})
        messages.append({"role": "user", "content": APPROVE_FOLLOWUP})
        res2 = call_ollama(model, messages, seed=seed + 10000)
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
        "skill_read": bool(skill_text),
        "gate_paused": gate_paused,
        "elapsed_sec": round(elapsed, 2),
        "prompt_tokens": prompt_tokens,
        "eval_tokens": eval_tokens,
        "html_bytes": len(html.encode("utf-8")) if html else 0,
        "seed": seed,
    }


def stage_agy_workspace(work_dir: Path, condition: str) -> str | None:
    if work_dir.exists():
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    if condition == "C0_no_skill":
        return None
    skill_name = SKILL_FOLDER_NAMES[condition]
    dest = work_dir / ".agents" / "skills" / skill_name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if condition == "C1_devkit":
        shutil.copytree(CONDITIONS_DIR / "C1_devkit" / "anti-slop-design", dest)
    else:
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CONDITIONS_DIR / condition / "SKILL.md", dest / "SKILL.md")
    return skill_name


def invoke_agy(
    work_dir: Path,
    model_id: str,
    prompt: str,
    resume_id: str | None = None,
    timeout: int = 240,
    max_retries: int = 2,
) -> dict:
    args = [
        "agy",
        f"--model={model_id}",
        "--disable-slash-commands",
        "--mode=accept-edits",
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
        html_path = work_dir / "index.html"
        html_complete = False
        if html_path.exists():
            txt_low = html_path.read_text(encoding="utf-8", errors="ignore").lower()
            html_complete = ("</html>" in txt_low and len(txt_low) >= 400)
        if html_complete:
            return parsed

        err_text = str(parsed.get("error", "")).lower()
        is_transient = (
            parsed.get("status") in {"ERROR", "TIMEOUT"}
            or "empty conversation id" in err_text
            or (not parsed.get("response") and not html_path.exists())
        )
        if not is_transient or attempt == max_retries:
            return parsed
        time.sleep(5 * (attempt + 1))
    return parsed


def run_agy_cell(run_dir: Path, model_id: str, condition: str, task: dict, replicate: int, seed: int) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    work_dir = run_dir / "workspace"
    skill_name = stage_agy_workspace(work_dir, condition)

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
    res1 = invoke_agy(work_dir, model_id, prompt)
    turns.append(res1)

    html_file = work_dir / "index.html"
    resp_text = str(res1.get("response", ""))
    gate_paused = (not html_file.exists()) and bool(re.search(r"\b(approve|confirm|question|clarify|which|pick|style)\b", resp_text, re.I))

    if (not html_file.exists()) and res1.get("conversation_id"):
        gate_paused = True
        res2 = invoke_agy(work_dir, model_id, APPROVE_FOLLOWUP + " Write the complete webpage to `index.html` now.", resume_id=res1["conversation_id"])
        turns.append(res2)
        resp_text += "\n\n--- TURN 2 ---\n\n" + str(res2.get("response", ""))

    elapsed = time.time() - t0
    if html_file.exists():
        shutil.copy2(html_file, run_dir / "index.html")
    else:
        extracted = extract_html(resp_text)
        if extracted:
            (run_dir / "index.html").write_text(extracted, encoding="utf-8")

    (run_dir / "raw_turns.json").write_text(json.dumps(turns, indent=2), encoding="utf-8")
    (run_dir / "response.md").write_text(resp_text, encoding="utf-8")

    final_html = run_dir / "index.html"
    skill_read = bool(skill_name)
    if condition == "C1_devkit" and not (final_html.exists()):
        skill_read = True
    usage_total = sum((t.get("usage") or {}).get("output_tokens", 0) for t in turns)
    prompt_total = sum((t.get("usage") or {}).get("input_tokens", 0) for t in turns)

    return {
        "status": "ok" if final_html.exists() else "no_html",
        "skill_read": skill_read,
        "gate_paused": gate_paused,
        "elapsed_sec": round(elapsed, 2),
        "prompt_tokens": prompt_total,
        "eval_tokens": usage_total,
        "html_bytes": final_html.stat().st_size if final_html.exists() else 0,
        "seed": seed,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-name", required=True)
    parser.add_argument("--models", nargs="+", required=True, help="e.g. ollama:qwen2.5-coder:3b ollama:llama3.2:3b agy:gemini-4-hydrogen-low")
    parser.add_argument("--conditions", nargs="+", required=True)
    parser.add_argument("--tasks", nargs="+", required=True)
    parser.add_argument("--replicates", type=int, default=1)
    parser.add_argument("--base-seed", type=int, default=1000)
    parser.add_argument("--skip-no-html", action="store_true", help="Skip already-recorded deterministic model no_html runs")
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
                    run_id = f"{safe_model}__{cond}__{tid}__r{rep}"
                    if run_id in existing:
                        prev = existing[run_id]
                        if prev.get("status") == "ok" and Path(prev["htmlPath"]).exists():
                            continue
                        if args.skip_no_html and prev.get("status") == "no_html" and prev.get("eval_tokens", 0) > 0:
                            continue
                    run_dir = exp_dir / run_id
                    seed_key = f"{safe_model}|{cond}|{tid}|{rep}".encode("utf-8")
                    seed = args.base_seed + rep * 101 + (zlib.crc32(seed_key) % 10000)
                    print(f"[RUN] {run_id} ...", flush=True)
                    try:
                        if backend == "ollama":
                            meta = run_ollama_cell(run_dir, model_name, cond, task, rep, seed)
                        elif backend == "agy":
                            meta = run_agy_cell(run_dir, model_name, cond, task, rep, seed)
                        else:
                            raise ValueError(f"Unknown backend: {backend}")
                    except Exception as exc:
                        meta = {
                            "status": "error",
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
