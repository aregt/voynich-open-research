"""Thin adapter for the public BECDA HTTP /v2 contract (https://becda.com).

Standard library only. No BECDA code is imported. The engine is an external
service; this module knows only the documented endpoints:
GET /v2/health, POST /v2/tenants/{id}/learn-batch, POST .../predict-batch,
GET .../status. Limits: 1,000 records and 1 MiB per request body.

Pure deterministic mode (V6.0-V8.0): the operator starts the service with its
semantic (neural) layer switched off. No service-internal configuration name
is part of this public code. The caller may pass the name of a local
environment flag as ``semantic_env``; the adapter then refuses to start unless
that flag is set to "0" (an unset flag is refused too). The manifest states what was checked and whether a neural
layer was allowed, and every response that reports a semantic candidate
source fails unless ``allow_semantic=True``.
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

from voynich.evaluation.engine import (FIXED_DATE, Decision, canonical, fixed_date,
                                       tenant_id_check)

MIB = 1 << 20
FIELDS = ("code", "confidence", "auto_approved", "route", "reason", "audit")


class BecdaError(RuntimeError):
    def __init__(self, status, code, message):
        super().__init__(f"{status} {code}: {message}")
        self.status, self.code = status, code


class NeuralLayerError(RuntimeError):
    """The semantic/neural layer is or may be active. Forbidden until V9."""


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def split_batches(records, max_records=1000, max_bytes=MIB - 4096):
    """Greedy split, order preserved. Each body {"records": [...]} < max_bytes."""
    if not 1 <= max_records <= 1000 or max_bytes > MIB:
        raise ValueError("Batch limits exceed the /v2 contract")
    batch, size = [], len(b'{"records":[]}')
    for r in records:
        n = len(dumps(r).encode("utf8")) + 1
        if size + n > max_bytes - 1 and not batch:
            raise ValueError("Single record exceeds the body limit")
        if batch and (len(batch) == max_records or size + n > max_bytes - 1):
            yield batch
            batch, size = [], len(b'{"records":[]}')
        batch.append(r)
        size += n
    if batch:
        yield batch


class BecdaHttpV2Engine:
    name = "becda-http-v2"

    def __init__(self, base_url, api_key=None, client="voynich-research/6.0",
                 batch_records=1000, batch_bytes=MIB - 4096, timeout=60, retries=5,
                 allow_semantic=False, semantic_env: str | None = None):
        if not 500 <= batch_records <= 1000:
            raise ValueError("batch_records must be 500-1000")
        semantic = None if semantic_env is None else os.environ.get(semantic_env)
        if semantic_env is not None and semantic != "0" and not allow_semantic:
            raise NeuralLayerError(f"semantic flag is {semantic!r}; expected '0'")
        self.semantic_checked = semantic == "0"  # only a flag really set to "0"
        self.base = base_url.rstrip("/")
        self.key = api_key if api_key is not None else os.environ.get("BECDA_API_KEY", "")
        self.client, self.timeout, self.retries = client, timeout, retries
        self.batch_records, self.batch_bytes = batch_records, batch_bytes
        self.allow_semantic = allow_semantic
        self.requests = []  # (method, path, body bytes) for audit and tests

    def manifest(self):
        return dict(engine=self.name, api="v2", service="BECDA", url="https://becda.com",
                    client=self.client, batch_records=self.batch_records,
                    batch_bytes=self.batch_bytes,
                    semantic_flag_checked=self.semantic_checked,
                    semantic_expected="0", neural_allowed=bool(self.allow_semantic),
                    order="(folio_id, line_id, token_idx)")

    def _call(self, method, path, body=None, auth=True, idempotency=None):
        data = None if body is None else dumps(body).encode("utf8")
        if data is not None and len(data) >= MIB:
            raise ValueError("Request body reaches 1 MiB")
        headers = {"X-Becda-Client": self.client, "Accept": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        if auth:
            headers["Authorization"] = f"Bearer {self.key}"
        if idempotency:
            headers["Idempotency-Key"] = idempotency
        self.requests.append((method, path, data))
        for attempt in range(self.retries + 1):
            req = urllib.request.Request(self.base + path, data=data, headers=headers,
                                         method=method)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as res:
                    return json.loads(res.read())
            except urllib.error.HTTPError as e:
                payload = e.read()
                try:
                    err = json.loads(payload).get("error", {})
                except ValueError:
                    err = {}
                if e.code in (409, 503) and attempt < self.retries:
                    time.sleep(float(e.headers.get("Retry-After", "1")))
                    continue
                raise BecdaError(e.code, err.get("code", "http_error"),
                                 err.get("message", payload[:200].decode("utf8", "replace")))
        raise AssertionError("unreachable")

    def health(self):
        return self._call("GET", "/v2/health", auth=False)

    def status(self, tenant):
        tenant_id_check(tenant)
        return self._call("GET", f"/v2/tenants/{tenant}/status")

    def learn(self, tenant, examples, date=FIXED_DATE):
        tenant_id_check(tenant)
        date = fixed_date(date)
        records = []
        for e in canonical(examples):
            if e.code is None:
                raise ValueError(f"No code for {e.record_id}")
            r = dict(fields=e.fields, code=e.code, date=date, item_id=e.record_id)
            if e.text is not None:
                r["text"] = e.text
            records.append(r)
        summary = dict(status="learned", processed=0, succeeded=0, errors=[], batches=0)
        offset = 0
        for batch in split_batches(records, self.batch_records, self.batch_bytes):
            body = {"records": batch}
            key = hashlib.sha256(f"{tenant}|".encode() + dumps(body).encode("utf8")).hexdigest()
            res = self._call("POST", f"/v2/tenants/{tenant}/learn-batch", body,
                             idempotency=key)
            summary["batches"] += 1
            summary["processed"] += res.get("processed", len(batch))
            summary["succeeded"] += res.get("succeeded", 0)
            for i, item in enumerate(res.get("results", [])):
                if isinstance(item, dict) and "error" in item:
                    summary["errors"].append(dict(record_id=batch[i]["item_id"],
                                                  index=offset + i, error=item["error"]))
            offset += len(batch)
        return summary

    def predict(self, tenant, examples):
        tenant_id_check(tenant)
        ordered = canonical(examples)
        records = []
        for e in ordered:
            r = dict(fields=e.fields, item_id=e.record_id)
            if e.text is not None:
                r["text"] = e.text
            records.append(r)
        out = []
        for batch in split_batches(records, self.batch_records, self.batch_bytes):
            res = self._call("POST", f"/v2/tenants/{tenant}/predict-batch", {"records": batch})
            results = res.get("results", [])
            if len(results) != len(batch):
                raise BecdaError(200, "result_count_mismatch",
                                 f"{len(results)} results for {len(batch)} records")
            for r, item in zip(batch, results):
                out.append(self._decision(r["item_id"], item))
        return out

    def _decision(self, record_id, item):
        if "error" in item:
            return Decision(record_id, None, 0.0, False, "error", "", False, raw=item,
                            error=item["error"])
        missing = [k for k in FIELDS if k not in item]
        if missing:
            raise BecdaError(200, "incomplete_decision", f"{record_id} lacks {missing}")
        if not self.allow_semantic and any(
                s.get("source") == "semantic" for s in item.get("suggestions", []) or []):
            raise NeuralLayerError(f"Semantic candidate source in {record_id}")
        return Decision(record_id, item["code"], float(item["confidence"]),
                        bool(item["auto_approved"]), item["route"], item["reason"],
                        bool(item["audit"]), raw=item)
