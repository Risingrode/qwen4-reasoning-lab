#!/usr/bin/env python3
"""Put the finished runs on the homepage: their tables and figures between the results markers, and one line of status between
the status markers. Everything else in README.md stays true before and after, so nobody has to edit it by hand.

    python scripts/update_readme_results.py results/baseline-gpu --nothink results/baseline-gpu-nothink --trained results/trained-gpu
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from compare_results import load
from figure_style import NAMES, picture
from results_table import hardware_line, pct, top_k

from qwen4lab.evaluation import paired_compare

START, END = "<!-- results:start -->", "<!-- results:end -->"
STATUS = ("<!-- status:start -->", "<!-- status:end -->")


def read(run_dir: Path) -> dict:
    return json.loads((run_dir / "summary.json").read_text())


def one_mode_table(sets: dict) -> list[str]:
    lines = ["| Benchmark | Problems | Accuracy | 95% CI | Format OK | Hit token limit | Mean tokens |",
             "|:--|--:|--:|:-:|--:|--:|--:|"]
    for name, s in sets.items():
        lo, hi = s["ci95"]
        lines.append(f"| {NAMES.get(name, name)} | {s['n_problems']:,} | **{pct(s['accuracy'])}%** | "
                     f"{pct(lo)} - {pct(hi)} | {pct(s['format_rate'])}% | {pct(s['length_cutoff_rate'])}% | "
                     f"{s['mean_completion_tokens']:,.0f} |")
    return lines


def two_mode_table(sets: dict, off: dict) -> list[str]:
    lines = ["| Benchmark | Problems | Thinking | 95% CI | Tokens | Direct | 95% CI | Tokens |",
             "|:--|--:|--:|:-:|--:|--:|:-:|--:|"]
    for name, s in sets.items():
        cells = [f"**{pct(m['accuracy'])}%** | {pct(m['ci95'][0])} - {pct(m['ci95'][1])} | {m['mean_completion_tokens']:,.0f}"
                 for m in (s, off[name])]
        lines.append(f"| {NAMES.get(name, name)} | {s['n_problems']:,} | {' | '.join(cells)} |")
    return lines


def thinking_gain(run_dir: Path, nothink_dir: Path, names) -> str:
    base, tuned = ([r for n in names for r in load(d / f"samples_{n}.jsonl")] for d in (nothink_dir, run_dir))
    r = paired_compare(base, tuned)
    lo, hi = r["diff_ci95"]
    p = "< 0.001" if r["p"] < 0.001 else f"= {r['p']:.3f}"
    return (f"**What thinking buys:** {100 * r['diff']:+.1f} points over all {r['n_problems']:,} problems "
            f"(95% CI {100 * lo:+.1f} to {100 * hi:+.1f}, {r['test']} p {p}).")


def pooled(summary: dict, names) -> tuple[float, float]:
    """Weighted accuracy, and mean answer length in tokens, over the named sets of a run."""
    sets = [s for n, s in summary["sets"].items() if n in names and s.get("n_problems")]
    n = sum(s["n_problems"] for s in sets)
    return (sum(s["accuracy"] * s["n_problems"] for s in sets) / n,
            sum(s["mean_completion_tokens"] * s["n_problems"] for s in sets) / n)


def trained_numbers(nothink_dir: Path, trained_dir: Path) -> dict | None:
    """The paired trained-vs-untouched comparison over the official sets, plus the token saving on the same problems."""
    names = [p.name[len("samples_"):-len(".jsonl")] for p in sorted(nothink_dir.glob("samples_*.jsonl"))]
    if not names:
        return None
    base, tuned = ([r for n in names for r in load(d / f"samples_{n}.jsonl")] for d in (nothink_dir, trained_dir))
    _, base_tokens = pooled(read(nothink_dir), names)
    _, tuned_tokens = pooled(read(trained_dir), names)
    return {"paired": paired_compare(base, tuned), "base_tokens": base_tokens, "tuned_tokens": tuned_tokens}


def block(run_dir: Path, readme_dir: Path, nothink_dir: Path | None = None) -> str:
    summary = read(run_dir)
    sets = {n: s for n, s in summary["sets"].items() if s.get("n_problems")}
    env_path = run_dir / "environment.json"
    env = json.loads(env_path.read_text()) if env_path.exists() else None
    rel = run_dir.resolve().relative_to(readme_dir.resolve()).as_posix()
    a = summary["args"]
    started = (summary.get("provenance") or {}).get("started_utc", "")[:10]
    sampling = f"temperature {a['temperature']}, top-p {a['top_p']}{top_k(a)}"
    links = f"[`{rel}/`]({rel}/) · full table: [`RESULTS.md`]({rel}/RESULTS.md)"
    notes = []
    if nothink_dir:
        off_summary = read(nothink_dir)
        o, off_rel = off_summary["args"], nothink_dir.resolve().relative_to(readme_dir.resolve()).as_posix()
        lines = two_mode_table(sets, off_summary["sets"])
        notes.append(thinking_gain(run_dir, nothink_dir, sets))
        notes.append(f"Base model, one sample per problem, max {a['max_tokens']:,} completion tokens"
                     + (f", run {started}" if started else "") + f". Thinking: reasoning effort `{a.get('reasoning_effort')}`, "
                     f"{sampling}. Direct: effort `{o.get('reasoning_effort')}`, temperature {o['temperature']}, top-p {o['top_p']}{top_k(o)}.")
        links += f" · direct: [`{off_rel}/`]({off_rel}/)"
    else:
        lines = one_mode_table(sets)
        notes.append(f"Base model, one sample per problem, {sampling}, max {a['max_tokens']:,} completion tokens, "
                     f"reasoning effort `{a.get('reasoning_effort') or '-'}`" + (f", run {started}" if started else "") + ".")
    if env:
        notes.append(hardware_line(env))
    if a.get("limit"):
        notes.append(f"**Partial run:** first {a['limit']} problems of each benchmark.")
    notes.append(f"Every output with its score: {links}")
    figure = ""
    if (run_dir / "accuracy_by_tokens-light.svg").exists():
        figure = picture(f"{rel}/accuracy_by_tokens", "Share of problems answered correctly within a token budget, "
                                                      "per benchmark, thinking and direct") + "\n\n"
    if (readme_dir / "results/gpu-smoke/README.md").exists():
        notes.append("The first run of this pipeline on the real model used a 2-bit build on one GPU: [`results/gpu-smoke/`](results/gpu-smoke/)")
    return f"### Baseline on {scope(summary)}\n\n" + "\n".join(lines) + "\n\n" + figure + "\n\n".join(notes)


def trained_block(run_dir: Path, readme_dir: Path, nothink_dir: Path | None, trained_dir: Path) -> str:
    summary = read(trained_dir)
    sets = {n: s for n, s in summary["sets"].items() if s.get("n_problems")}
    env_path = trained_dir / "environment.json"
    env = json.loads(env_path.read_text()) if env_path.exists() else None
    rel = trained_dir.resolve().relative_to(readme_dir.resolve()).as_posix()
    a = summary["args"]
    started = (summary.get("provenance") or {}).get("started_utc", "")[:10]
    sampling = f"temperature {a['temperature']}, top-p {a['top_p']}{top_k(a)}"
    lines = one_mode_table(sets)
    notes = []
    if nothink_dir:
        t = trained_numbers(nothink_dir, trained_dir)
        if t:
            r = t["paired"]
            lo, hi = r["diff_ci95"]
            p = "< 0.001" if r["p"] < 0.001 else f"= {r['p']:.3f}"
            cut = 100 * (1 - t["tuned_tokens"] / t["base_tokens"])
            names = [p.name[len("samples_"):-len(".jsonl")] for p in sorted(nothink_dir.glob("samples_*.jsonl"))]
            gap = pooled(read(run_dir), names)[0] - pooled(read(nothink_dir), names)[0]
            notes.append(f"**What training bought:** {100 * r['diff']:+.1f} points over the {r['n_problems']:,} problems of the "
                        f"four official sets (95% CI {100 * lo:+.1f} to {100 * hi:+.1f}, {r['test']} p {p}): "
                        f"{100 * r['diff'] / gap:.0f}% of the {100 * gap:+.1f}-point thinking gap, in direct answers alone. "
                        f"Answers got {cut:.0f}% shorter on the same problems ({t['base_tokens']:.0f} to {t['tuned_tokens']:.0f} tokens on "
                        f"average), so the trained model also answers about {cut:.0f}% faster.")
    adapter = re.search(r"^(\S+) merged", (env or {}).get("model", ""))
    ckpt = re.search(r"checkpoint-(\d+)", (env or {}).get("serve_command", ""))
    if adapter and ckpt:
        notes.append(f"GRPO adapter [`{adapter.group(1)}`](https://huggingface.co/{adapter.group(1)}), LoRA r16, checkpoint-{ckpt.group(1)}, "
                     f"merged into the weights before serving. One sample per problem, {sampling}, max {a['max_tokens']:,} completion "
                     f"tokens, reasoning effort `{a.get('reasoning_effort') or '-'}`" + (f", run {started}" if started else "") + ".")
    else:
        notes.append(f"Trained model, one sample per problem, {sampling}, max {a['max_tokens']:,} completion tokens, reasoning effort "
                     f"`{a.get('reasoning_effort') or '-'}`" + (f", run {started}" if started else "") + ".")
    if env:
        notes.append(hardware_line(env))
    notes.append(f"Every output with its score: [`{rel}/`]({rel}/) · full table: [`RESULTS.md`]({rel}/RESULTS.md) · "
                 f"paired comparison: [`COMPARE.md`]({rel}/COMPARE.md)")
    figure = ""
    if (trained_dir / "accuracy_by_tokens-light.svg").exists():
        figure = picture(f"{rel}/accuracy_by_tokens", "Share of problems answered correctly within a token budget, per benchmark, "
                                                      "trained model, direct answers") + "\n\n"
    return f"### Trained model on {scope(summary)}\n\n" + "\n".join(lines) + "\n\n" + figure + "\n\n".join(notes)


def scope(summary: dict) -> str:
    limit = summary["args"].get("limit")
    n = sum(s["n_problems"] for s in summary["sets"].values() if s.get("n_problems"))
    return f"the first {limit} problems of each benchmark" if limit else f"all {n:,} problems"


def status(run_dir: Path, both_modes: bool, trained_dir: Path | None = None, nothink_dir: Path | None = None) -> str:
    summary, env_path = read(run_dir), run_dir / "environment.json"
    env = json.loads(env_path.read_text()) if env_path.exists() else {}
    gpus, n = env.get("gpus") or [], env.get("tensor_parallel") or 1
    started = (summary.get("provenance") or {}).get("started_utc", "")[:10]
    head = ("> [!NOTE]\n> **Status.** The untouched model is scored on " + scope(summary) + (", thinking and direct" if both_modes else "")
            + (f", on {({1: 'one', 2: 'two', 4: 'four', 8: 'eight'}).get(n, n)} {gpus[0]['name']}" if gpus else "") + (f" ({started})" if started else "")
            + ".")
    if not trained_dir:
        return head + " Qwen4 has not been trained yet."
    ts = read(trained_dir)
    tenv_path = trained_dir / "environment.json"
    tenv = json.loads(tenv_path.read_text()) if tenv_path.exists() else {}
    tgpus, tn = tenv.get("gpus") or [], tenv.get("tensor_parallel") or 1
    tstarted = (ts.get("provenance") or {}).get("started_utc", "")[:10]
    n_suite = sum(s["n_problems"] for s in ts["sets"].values() if s.get("n_problems"))
    t = trained_numbers(nothink_dir, trained_dir) if nothink_dir else None
    tail = " The GRPO-trained adapter is scored on all" + f" {n_suite:,} problems of the measurement suite"
    if tenv and tgpus:
        tail += f", direct mode, on one {tgpus[0]['name']}" + (f" ({tstarted})" if tstarted else "")
    tail += "."
    if t:
        cut = 100 * (1 - t["tuned_tokens"] / t["base_tokens"])
        tail += f" Training bought {100 * t['paired']['diff']:+.1f} points of accuracy over the four official sets and {cut:.0f}% shorter answers."
    return head + tail + " The next stage needs more compute."



def inject(readme: str, new_block: str, markers: tuple[str, str] = (START, END)) -> str:
    start, end = markers
    if readme.count(start) != 1 or readme.count(end) != 1 or readme.index(start) > readme.index(end):
        raise SystemExit(f"README needs exactly one {start} ... {end} pair, in that order")
    head, rest = readme.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{new_block.strip()}\n{end}{tail}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", help="directory written by scripts/evaluate.py (and gpu_baseline.sh)")
    ap.add_argument("--nothink", default="", help="the same benchmarks with thinking switched off")
    ap.add_argument("--trained", default="", help="the trained model scored on the whole suite, e.g. results/trained-gpu")
    ap.add_argument("--readme", default="README.md")
    a = ap.parse_args()
    readme = Path(a.readme)
    nothink = Path(a.nothink) if a.nothink else None
    trained = Path(a.trained) if a.trained else None
    new_block = block(Path(a.run_dir), readme.parent, nothink)
    if trained:
        new_block += "\n\n" + trained_block(Path(a.run_dir), readme.parent, nothink, trained)
    text = inject(readme.read_text(), new_block)
    if STATUS[0] in text:
        text = inject(text, status(Path(a.run_dir), bool(a.nothink), trained, nothink), STATUS)
    readme.write_text(text)
    print(f"updated {readme} from {a.run_dir}")


if __name__ == "__main__":
    main()
