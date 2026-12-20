"""Contextual word-boundary arbiter, task builders, and evaluation metrics (H12.1 / Exp15).

Implements:
- Pure 12-feature phonotactic & manuscript-context extraction (zero corpus-lookup leakage).
- Development-only PMI tables and deterministic T1 (internal split) / T2 (contextual bond)
  training set construction.
- ``OpenContextualArbiter``: an open, clean-clone reproducible, stdlib-only convex
  L2-regularized logistic regression DecisionEngine with selective abstention.
- ``BlindPrediction``: deterministic item_id/order masking wrapper for live BECDA runs.
- Calibrated abstention gate evaluation (B_strict >= 0.90, B_balanced >= 0.75, B_full),
  real vs. within-line shuffled selectivity, single-pass non-chaining resegmentation,
  matched-count random-merge permutation p-values, and H12.1 decision rules.
"""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
import math
from random import Random

from voynich.encodings.dr005_mechanisms import _mi_bits_from_pairs, compute_edge_mi
from voynich.evaluation.engine import (
    ABSTAIN,
    FIXED_DATE,
    Decision,
    Example,
    canonical,
    fixed_date,
    tenant_id_check,
)
from voynich.mapping import polarity_optimizer as popt

SEED = 20261225
PERM_DRAWS = 199
INNER_SHUF_DRAWS = 19

T1_PER_CLASS = 4000
T2_PMI1_POS = 1.00
T2_PMI2_POS = 1.25
T2_MIN_COUNT = 15
T2_PMI1_NEG = -0.25
T2_PMI2_NEG = 0.0

GATES = (
    ("B_strict", 0.90),
    ("B_balanced", 0.75),
    ("B_full", 0.0),
)

FEATURE_KEYS = ("l1", "l2", "r1", "r2", "e1", "e2", "lp", "rp", "lb", "rb", "hand", "section")


def canonical_bytes(obj):
    return (
        json.dumps(
            obj,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def canonical_sha256(obj):
    return sha256(canonical_bytes(obj)).hexdigest()


def stream_rng(seed, *parts):
    key = "|".join(map(str, (seed, *parts)))
    return Random(int.from_bytes(sha256(key.encode("utf-8")).digest(), "big"))


def length_bin(word):
    n = len(word)
    if n <= 1:
        return "1"
    if n == 2:
        return "2"
    if n == 3:
        return "3"
    if n == 4:
        return "4"
    if n <= 6:
        return "5_6"
    return "7p"


def pair_features(left_word, right_word, hand, section):
    """Extract the 12 preregistered pure phonotactic & context features (zero mseen)."""
    l1 = left_word[-1]
    l2 = left_word[-2:] if len(left_word) >= 2 else left_word
    r1 = right_word[0]
    r2 = right_word[:2] if len(right_word) >= 2 else right_word
    lp = left_word[:2] if len(left_word) >= 2 else left_word
    rp = right_word[-2:] if len(right_word) >= 2 else right_word
    return {
        "l1": l1,
        "l2": l2,
        "r1": r1,
        "r2": r2,
        "e1": f"{l1}|{r1}",
        "e2": f"{l2}|{r2}",
        "lp": lp,
        "rp": rp,
        "lb": length_bin(left_word),
        "rb": length_bin(right_word),
        "hand": str(hand),
        "section": str(section),
    }


def compute_dev_pmi(dev_p_lines):
    """Compute 1-char and 2-char adjacent-word PMI tables strictly on Development P-lines."""
    c_l1, c_r1, c_p1 = Counter(), Counter(), Counter()
    c_l2, c_r2, c_p2 = Counter(), Counter(), Counter()
    n1 = 0
    n2 = 0
    for ln in dev_p_lines:
        ws = ln["words"]
        for a, b in zip(ws, ws[1:]):
            if a and b:
                c_l1[a[-1]] += 1
                c_r1[b[0]] += 1
                c_p1[(a[-1], b[0])] += 1
                n1 += 1
            if len(a) >= 2 and len(b) >= 2:
                c_l2[a[-2:]] += 1
                c_r2[b[:2]] += 1
                c_p2[(a[-2:], b[:2])] += 1
                n2 += 1

    pmi1 = {}
    if n1 > 0:
        for (l, r), cnt in sorted(c_p1.items()):
            pmi1[(l, r)] = (cnt, math.log2((cnt * n1) / (c_l1[l] * c_r1[r])))

    pmi2 = {}
    if n2 > 0:
        for (l, r), cnt in sorted(c_p2.items()):
            pmi2[(l, r)] = (cnt, math.log2((cnt * n2) / (c_l2[l] * c_r2[r])))

    digest_payload = {
        "n1": n1,
        "n2": n2,
        "pmi1": [[l, r, c, round(v, 12)] for (l, r), (c, v) in sorted(pmi1.items())],
        "pmi2": [[l, r, c, round(v, 12)] for (l, r), (c, v) in sorted(pmi2.items())],
    }
    return {
        "n1": n1,
        "n2": n2,
        "pmi1": pmi1,
        "pmi2": pmi2,
        "sha256": canonical_sha256(digest_payload),
    }


def build_t1_training(dev_p_lines, *, seed=SEED, n_per_class=T1_PER_CLASS):
    """Build balanced T1 (word-internal split vs. independent word pairs) on Development."""
    long_tokens = []
    all_tokens = []
    for li, ln in enumerate(dev_p_lines):
        page = ln["page"]
        raw_line = ln["raw_line"]
        hand = ln["hand"]
        section = ln["section"]
        for wi, w in enumerate(ln["words"]):
            if not w:
                continue
            item = (page, raw_line, wi, li, hand, section, w)
            all_tokens.append(item)
            if len(w) >= 4:
                long_tokens.append(item)

    if len(long_tokens) < n_per_class:
        raise ValueError(f"Not enough Development words (len>=4): {len(long_tokens)} < {n_per_class}")

    rng_pos = stream_rng(seed, "T1_pos")
    pos_indices = rng_pos.sample(range(len(long_tokens)), n_per_class)
    examples = []
    for idx in pos_indices:
        page, raw_line, wi, _, hand, section, w = long_tokens[idx]
        k = rng_pos.randint(2, len(w) - 2)
        left, right = w[:k], w[k:]
        examples.append(
            Example(
                folio_id=page,
                line_id=raw_line,
                token_idx=2 * wi,
                fields=pair_features(left, right, hand, section),
                code="MERGE",
            )
        )

    rng_neg = stream_rng(seed, "T1_neg")
    n_all = len(all_tokens)
    neg_built = 0
    while neg_built < n_per_class:
        ia = rng_neg.randrange(n_all)
        ib = rng_neg.randrange(n_all)
        a_rec = all_tokens[ia]
        b_rec = all_tokens[ib]
        if a_rec[3] == b_rec[3]:
            continue  # require distinct lines
        page, raw_line, _, _, hand, section, wa = a_rec
        wb = b_rec[6]
        examples.append(
            Example(
                folio_id=page,
                line_id=raw_line,
                token_idx=10000 + neg_built,
                fields=pair_features(wa, wb, hand, section),
                code="SEPARATE",
            )
        )
        neg_built += 1

    return canonical(examples)


def build_t2_training(dev_p_lines, dev_pmi):
    """Build T2 (high-contrast contextual bond vs. repulsion tail) on Development."""
    pmi1 = dev_pmi["pmi1"]
    pmi2 = dev_pmi["pmi2"]
    examples = []
    n_pos = 0
    n_neg = 0
    n_neutral = 0

    for ln in dev_p_lines:
        page = ln["page"]
        raw_line = ln["raw_line"]
        hand = ln["hand"]
        section = ln["section"]
        ws = ln["words"]
        for pi, (a, b) in enumerate(zip(ws, ws[1:])):
            cnt1, v_pmi1 = pmi1[(a[-1], b[0])]
            if len(a) >= 2 and len(b) >= 2:
                cnt2, v_pmi2 = pmi2[(a[-2:], b[:2])]
            else:
                cnt2, v_pmi2 = 0, 0.0

            is_pos = (v_pmi1 >= T2_PMI1_POS and cnt1 >= T2_MIN_COUNT) or (
                v_pmi2 >= T2_PMI2_POS and cnt2 >= T2_MIN_COUNT
            )
            is_neg = (v_pmi1 <= T2_PMI1_NEG) and (v_pmi2 <= T2_PMI2_NEG)
            if is_pos and not is_neg:
                code = "MERGE"
                n_pos += 1
            elif is_neg and not is_pos:
                code = "SEPARATE"
                n_neg += 1
            else:
                n_neutral += 1
                continue

            examples.append(
                Example(
                    folio_id=page,
                    line_id=raw_line,
                    token_idx=pi,
                    fields=pair_features(a, b, hand, section),
                    code=code,
                )
            )

    return canonical(examples), {
        "n_pos": n_pos,
        "n_neg": n_neg,
        "n_neutral_omitted": n_neutral,
        "n_total_adj_pairs": n_pos + n_neg + n_neutral,
    }


def build_validation_eval_pairs(val_p_lines, *, seed=SEED):
    """Build real adjacent pairs and one deterministic within-line shuffled copy on Validation."""
    rng = stream_rng(seed, "val_within_line_shuffle")
    real_examples = []
    shuf_examples = []
    real_index = {}  # record_id -> (line_idx, pair_idx)

    for li, ln in enumerate(val_p_lines):
        page = ln["page"]
        raw_line = ln["raw_line"]
        hand = ln["hand"]
        section = ln["section"]
        ws = ln["words"]
        if len(ws) < 2:
            continue

        for pi, (a, b) in enumerate(zip(ws, ws[1:])):
            ex = Example(
                folio_id=page,
                line_id=raw_line,
                token_idx=2 * pi,
                fields=pair_features(a, b, hand, section),
                code=None,
            )
            real_examples.append(ex)
            real_index[ex.record_id] = (li, pi)

        shuf_ws = list(ws)
        rng.shuffle(shuf_ws)
        for pi, (a, b) in enumerate(zip(shuf_ws, shuf_ws[1:])):
            ex = Example(
                folio_id=page,
                line_id=raw_line,
                token_idx=2 * pi + 1,
                fields=pair_features(a, b, hand, section),
                code=None,
            )
            shuf_examples.append(ex)

    real_can = canonical(real_examples)
    shuf_can = canonical(shuf_examples)
    combined_can = canonical(real_can + shuf_can)
    return {
        "real_examples": real_can,
        "shuf_examples": shuf_can,
        "combined_examples": combined_can,
        "real_index": real_index,
        "real_ids": {e.record_id for e in real_can},
        "shuf_ids": {e.record_id for e in shuf_can},
    }


# ---------------------------------------------------------------------------
# Open Deterministic Reference Engine (OpenContextualArbiter)
# ---------------------------------------------------------------------------

def _expanded_feature_tokens(fields):
    """12 base categorical fields + 3 bounded contextual conjunctions."""
    feats = [f"{k}={fields[k]}" for k in FEATURE_KEYS if k in fields]
    e1 = fields.get("e1", "")
    hand = fields.get("hand", "")
    section = fields.get("section", "")
    lb = fields.get("lb", "")
    rb = fields.get("rb", "")
    feats.append(f"e1_hand={e1}|{hand}")
    feats.append(f"e1_section={e1}|{section}")
    feats.append(f"e1_len={e1}|{lb}|{rb}")
    return feats


def _sigmoid(z):
    if z >= 0.0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


class OpenContextualArbiter:
    """Open, stdlib-only convex L2-regularized logistic regression DecisionEngine.

    Deterministic across PYTHONHASHSEED values. Supports calibrated selective abstention
    and exposes the exact DecisionEngine protocol alongside BecdaHttpV2Engine.
    """

    name = "open-contextual-arbiter"
    version = "1.0"

    def __init__(
        self,
        *,
        l2_lambda=2.0,
        epochs=160,
        lr=0.25,
        confident_at=0.90,
        known_at=0.75,
        positive_code="MERGE",
        negative_code="SEPARATE",
    ):
        self.l2_lambda = float(l2_lambda)
        self.epochs = int(epochs)
        self.lr = float(lr)
        self.confident_at = float(confident_at)
        self.known_at = float(known_at)
        self.positive_code = positive_code
        self.negative_code = negative_code
        self._models = {}

    def manifest(self):
        return {
            "engine": self.name,
            "version": self.version,
            "l2_lambda": self.l2_lambda,
            "epochs": self.epochs,
            "lr": self.lr,
            "confident_at": self.confident_at,
            "known_at": self.known_at,
            "neural": False,
        }

    def health(self):
        return {"status": "ok", "tenant_count": len(self._models)}

    def status(self, tenant):
        tenant_id_check(tenant)
        m = self._models.get(tenant)
        obs = m["observations"] if m else 0
        return {"tenant_id": tenant, "observations": obs, "cold_start": obs == 0}

    def learn(self, tenant, examples, date=FIXED_DATE):
        fixed_date(date)
        tenant_id_check(tenant)
        ordered = canonical(examples)
        if not ordered:
            raise ValueError("Cannot train on empty example list")

        # Build canonical sorted feature vocabulary strictly from training examples.
        vocab_set = set()
        raw_rows = []
        n_pos = 0
        for ex in ordered:
            if ex.code not in (self.positive_code, self.negative_code):
                raise ValueError(f"Unsupported code {ex.code!r} for {ex.record_id}")
            y = 1.0 if ex.code == self.positive_code else 0.0
            if y > 0.5:
                n_pos += 1
            ftoks = _expanded_feature_tokens(ex.fields)
            vocab_set.update(ftoks)
            raw_rows.append((y, ftoks))

        vocab = sorted(vocab_set)
        f2i = {f: idx for idx, f in enumerate(vocab)}
        rows = [(y, [f2i[f] for f in ftoks]) for y, ftoks in raw_rows]

        n = len(rows)
        d = len(vocab)
        inv_n = 1.0 / n
        reg = self.l2_lambda * inv_n
        step = self.lr

        # Initialize intercept to log-odds prior; weights to 0.
        p0 = min(max(n_pos / n, 1e-6), 1.0 - 1e-6)
        b = math.log(p0 / (1.0 - p0))
        w = [0.0] * d
        v_w = [0.0] * d
        v_b = 0.0

        # Deterministic batch Nesterov-accelerated gradient descent on strictly convex L2 logistic loss.
        # Lipschitz constant of mean loss gradient <= 0.25 * (15 + 1) + reg ~ 4.0 -> lr=0.25 safe.
        prev_loss = None
        for ep in range(self.epochs):
            beta = (ep / (ep + 3.0)) if ep > 0 else 0.0
            # Lookahead parameters y_w = w + beta * (w - w_prev) = w + beta * v_w
            yw = [w[j] + beta * v_w[j] for j in range(d)]
            yb = b + beta * v_b

            gw = [reg * yw[j] for j in range(d)]
            gb = 0.0
            loss_sum = 0.0
            for y, idxs in rows:
                z = yb
                for j in idxs:
                    z += yw[j]
                p = _sigmoid(z)
                err = p - y
                gb += err
                for j in idxs:
                    gw[j] += err
                # Softplus log-loss
                if z > 0.0:
                    loss_sum += z + math.log1p(math.exp(-z)) - y * z
                else:
                    loss_sum += math.log1p(math.exp(z)) - y * z

            gb *= inv_n
            for j in range(d):
                gw[j] = (gw[j] - reg * yw[j]) * inv_n + reg * yw[j]

            loss = loss_sum * inv_n + 0.5 * reg * sum(x * x for x in yw)

            # Adaptive momentum restart if Nesterov overshoots.
            if prev_loss is not None and loss > prev_loss + 1e-12:
                v_w = [0.0] * d
                v_b = 0.0
                # Take plain gradient step from current (w, b) on next epoch.
                gw_c = [reg * w[j] for j in range(d)]
                gb_c = 0.0
                for y, idxs in rows:
                    z = b
                    for j in idxs:
                        z += w[j]
                    err = _sigmoid(z) - y
                    gb_c += err
                    for j in idxs:
                        gw_c[j] += err
                gb_c *= inv_n
                for j in range(d):
                    gw_c[j] = (gw_c[j] - reg * w[j]) * inv_n + reg * w[j]
                new_b = b - step * gb_c
                new_w = [w[j] - step * gw_c[j] for j in range(d)]
                w, b = new_w, new_b
                prev_loss = None
                continue

            new_b = yb - step * gb
            new_w = [yw[j] - step * gw[j] for j in range(d)]
            v_b = new_b - b
            v_w = [new_w[j] - w[j] for j in range(d)]
            w, b = new_w, new_b
            prev_loss = loss

        self._models[tenant] = {
            "vocab": vocab,
            "f2i": f2i,
            "weights": w,
            "bias": b,
            "observations": n,
            "n_pos": n_pos,
            "n_neg": n - n_pos,
            "final_loss": prev_loss if prev_loss is not None else loss,
        }
        return {"status": "learned", "observations": n, "features": d}

    def state_sha256(self, tenant):
        m = self._models[tenant]
        payload = {
            "vocab": m["vocab"],
            "weights": [round(x, 12) for x in m["weights"]],
            "bias": round(m["bias"], 12),
            "observations": m["observations"],
        }
        return canonical_sha256(payload)

    def predict(self, tenant, examples):
        tenant_id_check(tenant)
        m = self._models.get(tenant)
        ordered = canonical(examples)
        if m is None:
            return [
                Decision(e.record_id, None, 0.0, False, "no_suggestion", "No model trained.", False)
                for e in ordered
            ]
        f2i = m["f2i"]
        w = m["weights"]
        b = m["bias"]
        out = []
        for ex in ordered:
            ftoks = _expanded_feature_tokens(ex.fields)
            seen = 0
            z = b
            for tok in ftoks:
                idx = f2i.get(tok)
                if idx is not None:
                    z += w[idx]
                    seen += 1
            if seen == 0:
                out.append(
                    Decision(
                        ex.record_id, None, 0.0, False, "no_suggestion",
                        "Zero trained features matched.", False,
                    )
                )
                continue
            p_pos = _sigmoid(z)
            if p_pos >= 0.5:
                code = self.positive_code
                conf = round(p_pos, 6)
            else:
                code = self.negative_code
                conf = round(1.0 - p_pos, 6)
            if conf >= self.confident_at:
                route, auto = "confident", True
            elif conf >= self.known_at:
                route, auto = "known_pattern", False
            else:
                route, auto = "ask_human", False
            out.append(
                Decision(
                    ex.record_id,
                    code,
                    conf,
                    auto,
                    route,
                    f"p_merge={p_pos:.6f};seen={seen}/{len(ftoks)}",
                    False,
                )
            )
        return out


class BlindPrediction:
    """Mask folio_id, line_id, and real/shuf order on predict() via deterministic permutation."""

    def __init__(self, engine, *, seed=SEED, tag="blind"):
        self.engine = engine
        self.name = f"blind:{engine.name}"
        self.seed = seed
        self.tag = tag
        self._call_idx = 0

    def manifest(self):
        return dict(self.engine.manifest(), blind_prediction=True)

    def health(self):
        return self.engine.health()

    def status(self, tenant):
        return self.engine.status(tenant)

    def learn(self, tenant, examples, date=FIXED_DATE):
        return self.engine.learn(tenant, examples, date=date)

    def predict(self, tenant, examples):
        self._call_idx += 1
        n = len(examples)
        order = list(range(n))
        rng = stream_rng(self.seed, "blind_order", self.tag, tenant, self._call_idx, n)
        rng.shuffle(order)
        masked = [
            Example("blind", 0, pos, dict(examples[orig_i].fields), code=None)
            for pos, orig_i in enumerate(order, 1)
        ]
        decisions = self.engine.predict(tenant, masked)
        restored = [None] * n
        for orig_i, d in zip(order, decisions, strict=True):
            restored[orig_i] = replace(d, record_id=examples[orig_i].record_id)
        return restored


# ---------------------------------------------------------------------------
# Resegmentation Application, Matched-Count Permutation & Gate Evaluation
# ---------------------------------------------------------------------------

def apply_arbiter_merges(lines, merge_pair_indices_by_line):
    """Apply gate MERGE proposals left-to-right, single pass, max 1 merge/pair (no chaining)."""
    out = []
    per_line_applied = []
    total_applied = 0
    for li, ln in enumerate(lines):
        ws = ln["words"]
        hits = merge_pair_indices_by_line.get(li, set())
        merged = []
        i = 0
        n = len(ws)
        line_merges = 0
        while i < n:
            if i + 1 < n and i in hits:
                merged.append(ws[i] + ws[i + 1])
                line_merges += 1
                total_applied += 1
                i += 2
                continue
            merged.append(ws[i])
            i += 1
        new_ln = dict(ln)
        new_ln["words"] = merged
        out.append(new_ln)
        per_line_applied.append(line_merges)
    return out, total_applied, per_line_applied


def _quick_delta_i_edge(lines, rng, inner_draws=INNER_SHUF_DRAWS):
    """Fast Delta_I_edge estimate for one random-merge permutation draw."""
    multi = [[(w[0], w[-1]) for w in ln["words"] if w] for ln in lines]
    multi = [e for e in multi if len(e) >= 2]
    obs_pairs = [(e[i][1], e[i + 1][0]) for e in multi for i in range(len(e) - 1)]
    i_obs = _mi_bits_from_pairs(obs_pairs)
    shuf_sum = 0.0
    for _ in range(inner_draws):
        sp = []
        for e in multi:
            s = list(e)
            rng.shuffle(s)
            for i in range(len(s) - 1):
                sp.append((s[i][1], s[i + 1][0]))
        shuf_sum += _mi_bits_from_pairs(sp)
    return i_obs - (shuf_sum / inner_draws)


def matched_count_reduction_perm_p(
    raw_lines,
    raw_delta_i,
    obs_delta_i,
    per_line_applied,
    key,
    *,
    seed=SEED,
    draws=PERM_DRAWS,
    inner_draws=INNER_SHUF_DRAWS,
):
    """One-sided permutation test comparing observed Delta_I_edge reduction against
    `draws` uniform random non-chaining merge passes with identical per-line merge counts.
    """
    total_applied = sum(per_line_applied)
    if total_applied == 0 or raw_delta_i <= 0.0:
        return 1.0, 0.0
    obs_reduction = raw_delta_i - obs_delta_i
    rng = stream_rng(seed, "matched_count_red_perm", key)
    ge = 0
    rand_reds = []
    for _ in range(draws):
        rand_lines = []
        for ln, k in zip(raw_lines, per_line_applied):
            ws = ln["words"]
            if k <= 0:
                rand_lines.append(ln)
                continue
            n = len(ws)
            # Uniform bijection over all valid non-chaining placements of k merges in n tokens.
            plan = [True] * k + [False] * (n - 2 * k)
            rng.shuffle(plan)
            merged = []
            idx = 0
            for do_merge in plan:
                if do_merge:
                    merged.append(ws[idx] + ws[idx + 1])
                    idx += 2
                else:
                    merged.append(ws[idx])
                    idx += 1
            rand_lines.append({"words": merged})
        rand_delta = _quick_delta_i_edge(rand_lines, rng, inner_draws=inner_draws)
        rand_red = raw_delta_i - rand_delta
        rand_reds.append(rand_red)
        if rand_red >= obs_reduction - 1e-12:
            ge += 1
    perm_p = (1 + ge) / (1 + draws)
    mean_rand_red_pct = 100.0 * (sum(rand_reds) / len(rand_reds)) / raw_delta_i
    return perm_p, mean_rand_red_pct


def evaluate_r1_baseline(val_p_lines, frozen_rules, r0_metrics, val_bundle, *, seed=SEED, draws=PERM_DRAWS):
    """Evaluate V12.0 R1_pmi17 on Validation using identical selectivity & efficiency metrics."""
    r1_set = {tuple(x) for x in frozen_rules["rules_1"]}
    r2_set = {tuple(x) for x in frozen_rules["rules_2"]}

    def _rule_hits(examples):
        hits = []
        for ex in examples:
            f = ex.fields
            l1, r1 = f["l1"], f["r1"]
            l2, r2 = f["l2"], f["r2"]
            is_hit = (l1, r1) in r1_set or (
                f["lb"] != "1" and f["rb"] != "1" and (l2, r2) in r2_set
            )
            hits.append(is_hit)
        return hits

    real_hits = _rule_hits(val_bundle["real_examples"])
    shuf_hits = _rule_hits(val_bundle["shuf_examples"])
    n_real = len(real_hits)
    n_shuf = len(shuf_hits)
    real_merges = sum(real_hits)
    shuf_merges = sum(shuf_hits)
    real_rate = real_merges / n_real if n_real else 0.0
    shuf_rate = shuf_merges / n_shuf if n_shuf else 0.0
    selectivity = (real_rate / shuf_rate) if shuf_merges > 0 else None
    selectivity_smoothed = ((real_merges + 0.5) / (shuf_merges + 0.5)) * (n_shuf / n_real) if n_real else 0.0

    r1_lines, n_applied = popt.apply_r1_merge(val_p_lines, frozen_rules)
    per_line_applied = [len(a["words"]) - len(b["words"]) for a, b in zip(val_p_lines, r1_lines)]
    struct = popt.structural_metrics(r1_lines, "val/R1_pmi17", seed=seed, draws=draws)
    base_delta = r0_metrics["Delta_I_edge_bits"]
    red_pct = 100.0 * (base_delta - struct["Delta_I_edge_bits"]) / base_delta if base_delta > 0 else 0.0
    red_perm_p, rand_mean_red_pct = matched_count_reduction_perm_p(
        val_p_lines, base_delta, struct["Delta_I_edge_bits"], per_line_applied,
        "val/R1_pmi17", seed=seed, draws=draws,
    )
    real_rate_pct = 100.0 * real_rate
    unit_eff = (red_pct / real_rate_pct) if real_rate_pct > 0.0 else 0.0

    return {
        "n_real_pairs": n_real,
        "n_shuf_pairs": n_shuf,
        "real_merges_proposed": real_merges,
        "shuf_merges_proposed": shuf_merges,
        "applied_merges": n_applied,
        "real_merge_rate": real_rate,
        "real_merge_rate_pct": real_rate_pct,
        "shuf_merge_rate": shuf_rate,
        "shuf_merge_rate_pct": 100.0 * shuf_rate,
        "applied_merge_rate_pct": (100.0 * n_applied / n_real) if n_real else 0.0,
        "selectivity": selectivity,
        "selectivity_smoothed": selectivity_smoothed,
        "gate_abstention_rate": 0.0,
        "structural": struct,
        "delta_i_edge_reduction_pct": red_pct,
        "matched_random_mean_reduction_pct": rand_mean_red_pct,
        "reduction_perm_p": red_perm_p,
        "unit_efficiency": unit_eff,
    }


def _native_route_summary(decisions):
    routes = Counter(d.route for d in decisions)
    n = len(decisions)
    n_err = sum(1 for d in decisions if d.error is not None)
    n_abs = sum(1 for d in decisions if d.abstained)
    n_merge_native = sum(1 for d in decisions if (not d.abstained) and d.code == "MERGE")
    n_sep_native = sum(1 for d in decisions if (not d.abstained) and d.code == "SEPARATE")
    return {
        "records": n,
        "errors": n_err,
        "routes": dict(sorted(routes.items())),
        "native_abstained": n_abs,
        "native_abstention_rate": (n_abs / n) if n else 0.0,
        "native_merge": n_merge_native,
        "native_separate": n_sep_native,
    }


def evaluate_arbiter_task(
    task_name,
    engine_name,
    val_p_lines,
    r0_metrics,
    r1_eval,
    val_bundle,
    decisions_by_id,
    *,
    seed=SEED,
    draws=PERM_DRAWS,
):
    """Evaluate all 3 calibrated gates (B_strict, B_balanced, B_full) + H12.1 decision rules."""
    real_examples = val_bundle["real_examples"]
    shuf_examples = val_bundle["shuf_examples"]
    real_index = val_bundle["real_index"]

    real_decs = [decisions_by_id[e.record_id] for e in real_examples]
    shuf_decs = [decisions_by_id[e.record_id] for e in shuf_examples]

    n_real = len(real_decs)
    n_shuf = len(shuf_decs)
    base_delta = r0_metrics["Delta_I_edge_bits"]

    native_real = _native_route_summary(real_decs)
    native_shuf = _native_route_summary(shuf_decs)

    gates_out = {}
    for gate_name, thresh in GATES:
        merge_by_line = {}
        real_merges = 0
        real_seps = 0
        real_abs = 0
        for ex, d in zip(real_examples, real_decs):
            if d.code is None or d.confidence < thresh:
                real_abs += 1
            elif d.code == "MERGE":
                real_merges += 1
                li, pi = real_index[ex.record_id]
                merge_by_line.setdefault(li, set()).add(pi)
            else:
                real_seps += 1

        shuf_merges = 0
        shuf_seps = 0
        shuf_abs = 0
        for d in shuf_decs:
            if d.code is None or d.confidence < thresh:
                shuf_abs += 1
            elif d.code == "MERGE":
                shuf_merges += 1
            else:
                shuf_seps += 1

        real_rate = real_merges / n_real if n_real else 0.0
        shuf_rate = shuf_merges / n_shuf if n_shuf else 0.0
        selectivity = (real_rate / shuf_rate) if shuf_merges > 0 else None
        selectivity_smoothed = (
            ((real_merges + 0.5) / (shuf_merges + 0.5)) * (n_shuf / n_real) if n_real else 0.0
        )

        merged_lines, n_applied, per_line_applied = apply_arbiter_merges(val_p_lines, merge_by_line)
        key = f"val/{engine_name}/{task_name}/{gate_name}"
        struct = popt.structural_metrics(merged_lines, key, seed=seed, draws=draws)
        red_pct = (
            100.0 * (base_delta - struct["Delta_I_edge_bits"]) / base_delta
            if base_delta > 0.0
            else 0.0
        )
        red_perm_p, rand_mean_red_pct = matched_count_reduction_perm_p(
            val_p_lines, base_delta, struct["Delta_I_edge_bits"], per_line_applied,
            key, seed=seed, draws=draws,
        )
        real_rate_pct = 100.0 * real_rate
        unit_eff = (red_pct / real_rate_pct) if real_rate_pct > 0.0 else 0.0

        gates_out[gate_name] = {
            "threshold": thresh,
            "n_real_pairs": n_real,
            "n_shuf_pairs": n_shuf,
            "real_merges_proposed": real_merges,
            "real_separates": real_seps,
            "real_abstained": real_abs,
            "shuf_merges_proposed": shuf_merges,
            "shuf_separates": shuf_seps,
            "shuf_abstained": shuf_abs,
            "applied_merges": n_applied,
            "real_merge_rate": real_rate,
            "real_merge_rate_pct": real_rate_pct,
            "shuf_merge_rate": shuf_rate,
            "shuf_merge_rate_pct": 100.0 * shuf_rate,
            "applied_merge_rate_pct": (100.0 * n_applied / n_real) if n_real else 0.0,
            "gate_abstention_rate": (real_abs / n_real) if n_real else 0.0,
            "shuf_gate_abstention_rate": (shuf_abs / n_shuf) if n_shuf else 0.0,
            "selectivity": selectivity,
            "selectivity_smoothed": selectivity_smoothed,
            "structural": struct,
            "delta_i_edge_reduction_pct": red_pct,
            "matched_random_mean_reduction_pct": rand_mean_red_pct,
            "reduction_perm_p": red_perm_p,
            "unit_efficiency": unit_eff,
        }

    # Apply locked H12.1 decision rules.
    def _eff_sel(g):
        return g["selectivity"] if g["selectivity"] is not None else g["selectivity_smoothed"]

    if task_name == "T2_contextual_bond":
        g_strict = gates_out["B_strict"]
        g_bal = gates_out["B_balanced"]
        g_full = gates_out["B_full"]
        r1_eff = r1_eval["unit_efficiency"]

        c1 = bool(g_strict["real_merges_proposed"] >= 10 and _eff_sel(g_strict) >= 3.0)

        def _c3_gate(g):
            return bool(
                g["delta_i_edge_reduction_pct"] >= 45.0
                or (
                    g["delta_i_edge_reduction_pct"] >= 20.0
                    and g["unit_efficiency"] > r1_eff
                )
            )

        qualifying_c3 = [name for name, g in (("B_balanced", g_bal), ("B_full", g_full)) if _c3_gate(g)]
        c3 = bool(qualifying_c3)
        c2 = bool(
            r0_metrics["perm_p"] <= 0.01
            and any(gates_out[name]["reduction_perm_p"] <= 0.01 for name in qualifying_c3)
        )
        if c1 and c2 and c3:
            verdict = "S2_SELECTIVE_BOND_PASS"
        else:
            partial_sel = any(
                gates_out[n]["real_merges_proposed"] >= 10 and _eff_sel(gates_out[n]) >= 2.0
                for n in ("B_strict", "B_balanced")
            )
            partial_red = any(
                gates_out[n]["delta_i_edge_reduction_pct"] >= 20.0
                and gates_out[n]["reduction_perm_p"] <= 0.01
                for n in ("B_balanced", "B_full")
            )
            verdict = "PARTIAL_CONTEXTUAL_PASS" if (partial_sel and partial_red) else "H0_RETAINED"
        decision_detail = {
            "verdict": verdict,
            "C1_strict_selectivity": c1,
            "C2_perm_sig": c2,
            "C3_meaningful_reduction": c3,
            "qualifying_c3_gates": qualifying_c3,
            "r1_pmi17_unit_efficiency": r1_eff,
        }
    else:
        t1_like = any(
            gates_out[n]["real_merge_rate_pct"] >= 10.0
            and _eff_sel(gates_out[n]) >= 1.5
            and gates_out[n]["reduction_perm_p"] <= 0.01
            for n in ("B_strict", "B_balanced")
        )
        verdict = (
            "T1_SPACES_LIKE_INTERNAL_SPLITS"
            if t1_like
            else "T1_SPACES_DISTINCT_FROM_RANDOM_SPLITS"
        )
        decision_detail = {"verdict": verdict, "t1_like_internal_splits": t1_like}

    return {
        "task": task_name,
        "engine": engine_name,
        "native_routes_real": native_real,
        "native_routes_shuf": native_shuf,
        "gates": gates_out,
        "decision": decision_detail,
    }
