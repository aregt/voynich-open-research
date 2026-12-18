"""Deterministic blind masked pseudo-log-likelihood (PLL) scorer and sign-flip tests.

Implements ADR-003 Layer 2: LLaDA2.1-mini is used strictly in eval() mode with
no text generation to score paired real vs. word-order-shuffled lines.
"""
from hashlib import sha256
from random import Random


SEED = 20261219


def deterministic_derangement(words, seed_key):
    """Return a deterministic permutation guaranteed to differ from `words` when possible."""
    seq = list(words)
    if len(set(seq)) <= 1:
        return seq
    r = Random(int.from_bytes(sha256(f"{SEED}|{seed_key}".encode("utf-8")).digest(), "big"))
    out = seq[:]
    for _ in range(32):
        r.shuffle(out)
        if out != seq:
            return out
    return seq[1:] + seq[:1]


def paired_sign_flip(diffs, seed_key, n_flips=10000):
    """One-sided paired sign-flip test for mean(diffs) > 0 with (k+1)/(N+1) p-value."""
    n = len(diffs)
    if n == 0:
        raise ValueError("Empty difference vector")
    obs = sum(diffs) / n
    r = Random(int.from_bytes(sha256(f"{SEED}|signflip|{seed_key}".encode("utf-8")).digest(), "big"))
    ge = 0
    for _ in range(n_flips):
        s = 0.0
        for d in diffs:
            s += d if r.getrandbits(1) else -d
        if (s / n) >= obs - 1e-15:
            ge += 1
    p = (ge + 1) / (n_flips + 1)
    sd = (sum((d - obs) ** 2 for d in diffs) / n) ** 0.5
    return dict(n=n, mean=obs, sd=sd, k=ge, n_flips=n_flips, p=p)


def adjust_multiple(pvals):
    """Return (bh_q_list, bonferroni_list) preserving input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [0.0] * m
    prev = 1.0
    for rank in range(m, 0, -1):
        idx = order[rank - 1]
        val = min(prev, pvals[idx] * m / rank)
        q[idx] = val
        prev = val
    bonf = [min(1.0, p * m) for p in pvals]
    return q, bonf


class LladaBlindScorer:
    """Blind bidirectional PLL scorer wrapping local LLaDA2.1-mini weights."""

    def __init__(self, model_dir, max_gpu_mem="6GiB", max_cpu_mem="48GiB"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.model_dir = str(model_dir)
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_dir, trust_remote_code=True, local_files_only=True
        )
        self.mask_id = self.tokenizer.mask_token_id
        if self.mask_id is None:
            raise ValueError("Tokenizer has no mask_token_id")
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_dir,
            trust_remote_code=True,
            local_files_only=True,
            dtype=torch.bfloat16,
            device_map="auto",
            max_memory={0: max_gpu_mem, "cpu": max_cpu_mem},
        )
        self.model.eval()
        self.device = next(self.model.parameters()).device

    def score_line(self, text):
        """Return (mean_pll, n_subword_tokens) for a single line using exact single-token masking."""
        torch = self.torch
        ids = self.tokenizer.encode(text, add_special_tokens=False)
        n = len(ids)
        if n < 2:
            return 0.0, n
        batch = torch.tensor([ids] * n, dtype=torch.long)
        for i in range(n):
            batch[i, i] = self.mask_id
        batch = batch.to(self.device)
        attn = torch.zeros((n, 1, n, n), dtype=torch.bfloat16, device=self.device)
        with torch.no_grad():
            logits = self.model(input_ids=batch, attention_mask=attn).logits
        log_probs = torch.log_softmax(logits.float(), dim=-1)
        total = 0.0
        for i, tid in enumerate(ids):
            total += float(log_probs[i, i, tid].item())
        return total / n, n
