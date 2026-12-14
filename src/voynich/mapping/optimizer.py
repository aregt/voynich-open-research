"""Deterministic, full-development character mapping and exact-prefix scoring."""
from collections import Counter
from hashlib import sha256
import json
import math
from random import Random

import numpy as np

SEED = 20261218
RESTARTS, STEPS, N_NULL = 8, 200, 50
UNKNOWN = "\ufffd"


def rng(*parts):
    return Random(int.from_bytes(sha256("|".join(map(str, (SEED, *parts))).encode()).digest(), "big"))


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode()


def shuffled(words, source, draw, split):
    r = rng("shuffle", source, draw, split)
    result = []
    for word in words:
        chars = list(word)
        r.shuffle(chars)
        result.append(tuple(chars))
    return result


def top(counts):
    return sorted(counts, key=lambda k: (-counts[k], k))[:8]


def slots(words, family):
    base = [("base", x) for x in sorted({c for w in words for c in w})]
    if family == "F1":
        return base
    if family != "F2":
        raise ValueError("Unknown family")
    pairs = Counter(pair for w in words for pair in zip(w, w[1:]))
    starts = Counter(w[0] for w in words)
    ends = Counter(w[-1] for w in words if len(w) > 1)
    extra = ([("pair", *x) for x in top(pairs)] +
             [("initial", x) for x in top(starts)] +
             [("final", x) for x in top(ends)])
    # Pad tiny synthetic fixtures to the same nominal budget; never used.
    extra += [("unused", str(i)) for i in range(24-len(extra))]
    return base + extra


def position(word, i, index):
    char = word[i]
    if i and ("pair", word[i-1], char) in index:
        return index[("pair", word[i-1], char)]
    tag = "initial" if i == 0 else "final" if i == len(word)-1 else ""
    return index.get((tag, char), index.get(("base", char), len(index)))


def transform(word, mapping, slot_list):
    index = {tuple(s): i for i, s in enumerate(slot_list)}
    return "".join(mapping[i] if i < len(mapping) else UNKNOWN
                   for i in (position(word, j, index) for j in range(len(word))))


class Prepared:
    """Compressed source types and ngrams; no validation accepted by fit()."""
    def __init__(self, words, slot_list):
        counts = Counter(map(tuple, words))
        if not counts or any(not w for w in counts):
            raise ValueError("Empty word collection")
        self.words = sorted(counts)
        self.weights = np.array([counts[w] for w in self.words], dtype=np.int64)
        self.n = int(self.weights.sum())
        self.slot_list = slot_list
        self.index = {tuple(s): i for i, s in enumerate(slot_list)}
        self.lengths = np.array(list(map(len, self.words)), dtype=np.int64)
        p = len(slot_list)
        seqs = [tuple(position(w, j, self.index) for j in range(len(w))) for w in self.words]
        self.matrix = np.full((len(seqs), max(self.lengths)), p, dtype=np.int32)
        grams = (Counter(), Counter())
        for i, (seq, weight) in enumerate(zip(seqs, self.weights)):
            self.matrix[i, :len(seq)] = seq
            for n, counter in zip((2,3), grams):
                for j in range(len(seq)-n+1):
                    counter[seq[j:j+n]] += int(weight)
        self.grams = []
        for n, counter in zip((2,3), grams):
            keys = sorted(counter)
            self.grams.append((np.array(keys, dtype=np.int32).reshape(-1,n),
                               np.array([counter[k] for k in keys], dtype=np.int64)))
        self.unseen = int(((self.matrix == p) &
                           (np.arange(self.matrix.shape[1])[None,:] < self.lengths[:,None])
                           ).astype(np.int64).T.dot(self.weights).sum())

    def evaluate(self, values, model, secondary=False):
        a = model.unknown
        padded = np.append(values, a)
        # Root trie has a dead state 0; after terminal hit, keep the hit.
        state = np.ones(len(self.words), dtype=np.int32)
        hits = np.zeros(len(self.words), dtype=bool)
        count = min(self.matrix.shape[1], model.depth)
        for j in range(count):
            state = model.trie[state, padded[self.matrix[:,j]]]
            hits |= model.terminal[state] & (self.lengths > j)
        x = int(self.weights[hits].sum()) / self.n
        y = int(hits.sum()) / len(hits)
        ce = []
        for (g, weights), table in zip(self.grams, model.loss):
            if len(g):
                ids = padded[g]
                ce.append(float(np.dot(table[tuple(ids.T)], weights)/weights.sum()))
            else:
                ce.append(0.)
        return dict(x=x, y=y, ce2=ce[0], ce3=ce[1],
                    utility=2*(x+y)-sum(ce)/2, tokens=self.n,
                    types=len(hits), unseen=self.unseen)

    def root_flags(self, values, model):
        padded = np.append(values, model.unknown)
        state = np.ones(len(self.words), dtype=np.int32)
        hits = np.zeros(len(self.words), dtype=bool)
        for j in range(min(self.matrix.shape[1], model.depth)):
            state = model.trie[state,padded[self.matrix[:,j]]]
            hits |= model.terminal[state] & (self.lengths>j)
        return dict(zip(self.words, map(bool,hits)))


class Model:
    def __init__(self, alphabet, corpus, roots):
        self.alphabet = tuple(alphabet)
        ix = {c:i for i,c in enumerate(alphabet)}
        self.unknown = len(ix)
        a = len(ix)+1
        self.loss = []
        for n in (2,3):
            counts = np.ones((a,)*n, dtype=np.float64)
            for w in corpus:
                ids = [ix.get(c, self.unknown) for c in w]
                for j in range(len(ids)-n+1):
                    counts[tuple(ids[j:j+n])] += 1
            self.loss.append(-np.log2(counts/counts.sum(axis=-1,keepdims=True)))
        trie = [{}, {}]
        terminal = [False,False]
        valid = sorted(k for k in set(roots) if len(k)>=3 and all(c in ix for c in k))
        self.depth = max(map(len,valid), default=0)
        for word in valid:
            state=1
            for char in word:
                i=ix[char]
                if i not in trie[state]:
                    trie[state][i]=len(trie)
                    trie.append({});terminal.append(False)
                state=trie[state][i]
            terminal[state]=True
        self.trie=np.zeros((len(trie),a),dtype=np.int32)
        for state, edges in enumerate(trie):
            for char, dest in edges.items():
                self.trie[state,char]=dest
        self.terminal=np.array(terminal,dtype=bool)


def fit(prepared, model, source, draw, family, trace=None, restarts=RESTARTS, steps=STEPS):
    """Fixed schedule; only a Development Prepared object is accepted by caller."""
    a=len(model.alphabet)
    if a<2 or restarts<1 or steps<2:
        raise ValueError("Invalid budget")
    h=sha256(); entries=0
    def log(row):
        nonlocal entries
        b=canonical(row);h.update(b);entries+=1
        if trace is not None:
            trace.write(b)
    best=None; best_values=None; selected=None
    for restart in range(restarts):
        r=rng("anneal",source,draw,family,restart)
        values=np.array([r.randrange(a) for _ in prepared.slot_list],dtype=np.int32)
        score=prepared.evaluate(values,model)["utility"]
        log(["initial",restart,values.tolist(),score])
        if best is None or score>best:
            best,best_values,selected=score,values.copy(),[restart,-1]
        for step in range(steps):
            j=r.randrange(len(values)); old=int(values[j])
            nxt=r.randrange(a-1);nxt+=nxt>=old
            values[j]=nxt
            candidate=prepared.evaluate(values,model)["utility"]
            temp=.5*(.01/.5)**(step/(steps-1))
            u=r.random()
            accept=candidate>=score or u<math.exp((candidate-score)/temp)
            log(["proposal",restart,step,j,nxt,candidate,accept])
            if accept:
                score=candidate
                if score>best:
                    best,best_values,selected=score,values.copy(),[restart,step]
            else:
                values[j]=old
    return dict(slots=prepared.slot_list, values=best_values.tolist(),
                mapping="".join(model.alphabet[i] for i in best_values),
                D=prepared.evaluate(best_values,model), selected=selected,
                evaluations=entries, trace_sha256=h.hexdigest())


def score(words, learned, model):
    return Prepared(words,learned["slots"]).evaluate(np.array(learned["values"]),model)
