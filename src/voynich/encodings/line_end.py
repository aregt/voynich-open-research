"""Line-width-sensitive medieval scribal abbreviation and word-boundary
transition rules (H8.3 / Exp11).

All margin-width thresholds and boundary assimilation rules are calibrated
strictly on Development lines and frozen via canonical SHA-256 before any
Validation transform runs.
"""
from collections import Counter
from hashlib import sha256
import json

MARGIN_QUANTILE = 0.75
MIN_SUSPEND_WORD_LEN = 3
SUSPENSION_SIGN = "m"
CANDIDATE_MODELS = ("S01", "S02", "S03")


def _canonical_sha256(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("utf8")
    return sha256(raw).hexdigest()


def line_char_width(words):
    """Total line character width including single inter-word spaces."""
    if not words:
        return 0
    return sum(len(w) for w in words) + max(0, len(words) - 1)


def fit_line_end_params(
    dev_lines,
    *,
    quantile=MARGIN_QUANTILE,
    min_word_len=MIN_SUSPEND_WORD_LEN,
    suspension_sign=SUSPENSION_SIGN,
):
    """Calibrate right-margin line-end suspension threshold strictly on Dev."""
    widths = [
        line_char_width(ln["words"])
        for ln in dev_lines
        if ln["currier"] == "B" and ln["layer"] == "P" and not ln["is_para_end"] and ln["words"]
    ]
    if not widths:
        raise ValueError("No Currier B P-layer continuing lines in Development for margin calibration")
    widths.sort()
    idx = int(quantile * (len(widths) - 1))
    params = {
        "margin_width_q": int(widths[idx]),
        "quantile": float(quantile),
        "min_word_len": int(min_word_len),
        "suspension_sign": suspension_sign,
        "dev_cont_lines": len(widths),
    }
    return {"params": params, "sha256": _canonical_sha256(params)}


def apply_line_end_suspension(lines, frozen_params):
    """Apply deterministic right-margin line-end suspension without mutating input."""
    p = frozen_params["params"]
    margin_q = p["margin_width_q"]
    min_len = p["min_word_len"]
    sign = p["suspension_sign"]

    out = []
    for ln in lines:
        words = list(ln["words"])
        if (
            ln["currier"] == "B"
            and ln["layer"] == "P"
            and not ln["is_para_end"]
            and words
            and line_char_width(words) >= margin_q
            and len(words[-1]) >= min_len
        ):
            w = words[-1]
            if ord(w[-1]) >= 0xE600 or len(w) == min_len:
                words[-1] = w[:-1] + sign
            else:
                words[-1] = w[:-2] + sign
        new_ln = dict(ln)
        new_ln["words"] = words
        out.append(new_ln)
    return out


def fit_boundary_transition_params(dev_lines):
    """Calibrate within-line word-boundary assimilation strictly on Dev."""
    final_counts = Counter()
    init_counts = Counter()
    for ln in dev_lines:
        for w in ln["words"]:
            if not w:
                continue
            final_counts[w[-1]] += 1
            init_counts[w[0]] += 1
    if not final_counts or not init_counts:
        raise ValueError("Empty Development lines for boundary transition calibration")

    trigger_final = sorted(final_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    ranked_inits = sorted(init_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    target_init = ranked_inits[0][0]
    assimilated_inits = [s for s, _ in ranked_inits[1:3]]

    params = {
        "trigger_final": trigger_final,
        "target_init": target_init,
        "assimilated_inits": assimilated_inits,
    }
    return {"params": params, "sha256": _canonical_sha256(params)}


def apply_word_boundary_transition(lines, frozen_boundary_params):
    """Apply deterministic left-to-right word-boundary assimilation without mutating input."""
    p = frozen_boundary_params["params"]
    trigger = p["trigger_final"]
    target = p["target_init"]
    assimilated = set(p["assimilated_inits"])

    out = []
    for ln in lines:
        words = list(ln["words"])
        for i in range(len(words) - 1):
            if (
                words[i]
                and words[i][-1] == trigger
                and len(words[i + 1]) >= 2
                and words[i + 1][0] in assimilated
            ):
                words[i + 1] = target + words[i + 1][1:]
        new_ln = dict(ln)
        new_ln["words"] = words
        out.append(new_ln)
    return out
