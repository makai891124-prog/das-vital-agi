"""Pentti Kanerva 10,240-bit Binary Hyperdimensional Computing / Vector-Symbolic Cortex.

Directly implements the `(ℤ₂)^D` group algebra certified in Zero-Import Lean 4 Module 9
(`AutopoieticOrganismAndHDC.lean`, instantiated at `D = 10,240` = `160 × uint64` words):
- Exact self-inverse Role-Filler XOR binding: `r ⊕ (r ⊕ f) = f` (0 floats, 0 matrix inversions)
- Exact Hamming isometry under XOR binding: `d_H(k ⊕ x, k ⊕ y) = d_H(x, y)`
- Non-commutative cyclic bit-permutation `Π^s(v)` for causal sequence & AST tree encoding
- Majority-vote bundling & sub-millisecond vectorized popcount associative episodic recall
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

HDC_BITS = 10240
HDC_WORDS = HDC_BITS // 64  # 160 x uint64 = 1,280 bytes per hypervector

# Precomputed 8-bit popcount lookup table for ultra-fast vectorized uint8 popcount in NumPy
_POPLUT8 = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def deterministic_hypervector(symbol: str, salt: str = "DAS-VITAL-HDC-V1") -> np.ndarray:
    """Deterministically expand `symbol` into a balanced 10,240-bit `uint64[160]` hypervector."""
    buf = bytearray()
    counter = 0
    prefix = f"{salt}::{symbol}::".encode("utf-8")
    while len(buf) < HDC_WORDS * 8:
        h = hashlib.blake2b(prefix + counter.to_bytes(4, "little"), digest_size=64).digest()
        buf.extend(h)
        counter += 1
    return np.frombuffer(bytes(buf[: HDC_WORDS * 8]), dtype=np.uint64).copy()


def hdc_bind(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Bitwise XOR binding `a ⊕ b` (exact self-inverse group operation on `(ℤ₂)^10240`)."""
    return np.bitwise_xor(a, b)


def hdc_permute(v: np.ndarray, shift: int = 1) -> np.ndarray:
    """Exact cyclic bit-permutation `Π^shift(v)` over all 10,240 bits (`uint64[160]`)."""
    total_shift = shift % HDC_BITS
    if total_shift == 0:
        return v.copy()
    word_shift = total_shift // 64
    bit_shift = total_shift % 64
    rolled = np.roll(v, word_shift)
    if bit_shift == 0:
        return rolled
    left = np.left_shift(rolled, np.uint64(bit_shift))
    right = np.right_shift(np.roll(rolled, 1), np.uint64(64 - bit_shift))
    return np.bitwise_or(left, right)


def hdc_unpermute(v: np.ndarray, shift: int = 1) -> np.ndarray:
    """Exact inverse cyclic bit-permutation `Π^{-shift}(v)`."""
    return hdc_permute(v, -shift)


def hdc_bundle(vectors: list[np.ndarray], tie_breaker_seed: str = "BUNDLE_TIE") -> np.ndarray:
    """Bitwise majority-vote bundling across a list of `uint64[160]` hypervectors."""
    if not vectors:
        return np.zeros(HDC_WORDS, dtype=np.uint64)
    if len(vectors) == 1:
        return vectors[0].copy()
    stack_u8 = np.stack([v.view(np.uint8) for v in vectors], axis=0)  # (N, 1280)
    # Unpack bits -> (N, 10240)
    bits = np.unpackbits(stack_u8, axis=1, bitorder="little")
    n = len(vectors)
    ones = bits.sum(axis=0)
    if n % 2 == 0:
        tie_hv = np.unpackbits(deterministic_hypervector(tie_breaker_seed).view(np.uint8), bitorder="little")
        maj = np.where(ones * 2 > n, 1, np.where(ones * 2 < n, 0, tie_hv)).astype(np.uint8)
    else:
        maj = (ones * 2 > n).astype(np.uint8)
    packed = np.packbits(maj, bitorder="little")
    return packed.view(np.uint64).copy()


def hdc_encode_sequence(tokens: list[np.ndarray]) -> np.ndarray:
    """Order-sensitive Kanerva VSA sequence encoder: `Bundle_i Π^{L-1-i}(tok_i)` & chained XOR."""
    if not tokens:
        return np.zeros(HDC_WORDS, dtype=np.uint64)
    L = len(tokens)
    pos_shifted = [hdc_permute(tok, L - 1 - idx) for idx, tok in enumerate(tokens)]
    # Combine bundled bag-of-positions with chained bigram binding for sharp order sensitivity
    bundled = hdc_bundle(pos_shifted)
    if L >= 2:
        chained = hdc_bind(hdc_permute(tokens[0], 1), tokens[1])
        for i in range(2, L):
            chained = hdc_bind(hdc_permute(chained, 1), tokens[i])
        return hdc_bundle([bundled, chained, pos_shifted[0]])
    return bundled


def hdc_hamming_distance(a: np.ndarray, b: np.ndarray) -> int:
    """Exact bit-level Hamming distance `d_H(a, b) ∈ [0, 10240]`."""
    diff_u8 = np.bitwise_xor(a, b).view(np.uint8)
    return int(_POPLUT8[diff_u8].sum(dtype=np.int64))


def hdc_normalized_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine-analog bipolar similarity `1 - 2 * d_H(a, b) / D ∈ [-1.0, +1.0]`.
    Pseudo-orthogonal random hypervectors cluster tightly around `0.0 ± 0.0099` (`1/sqrt(10240)`).
    """
    return 1.0 - 2.0 * (hdc_hamming_distance(a, b) / HDC_BITS)


@dataclass
class HDCEpisodeRecord:
    episode_id: int
    timestamp: float
    domain: str
    role_fillers: dict[str, str]
    surprise: float
    payload: dict[str, Any] = field(default_factory=dict)


class KanervaAssociativeCortex:
    """10,240-bit CPU-native Hyperdimensional Working & Episodic Associative Memory."""

    def __init__(self, max_episodes: int = 8192) -> None:
        self.max_episodes = max_episodes
        self.item_cache: dict[str, np.ndarray] = {}
        self.episodes: list[HDCEpisodeRecord] = []
        self._matrix_u8 = np.zeros((0, HDC_WORDS * 8), dtype=np.uint8)
        self._next_id = 1

    def symbol_hv(self, name: str) -> np.ndarray:
        hv = self.item_cache.get(name)
        if hv is None:
            hv = deterministic_hypervector(name)
            self.item_cache[name] = hv
        return hv

    def encode_record(self, role_fillers: dict[str, str], sequence_tokens: list[str] | None = None) -> np.ndarray:
        """Encode structured `{(Role_k: Filler_k)}` + optional ordered token list into 10,240 bits."""
        bound_pairs: list[np.ndarray] = []
        for role, filler in sorted(role_fillers.items()):
            r_hv = self.symbol_hv(f"ROLE::{role}")
            f_hv = self.symbol_hv(f"VAL::{filler}")
            bound_pairs.append(hdc_bind(r_hv, f_hv))
        if sequence_tokens:
            seq_hv = hdc_encode_sequence([self.symbol_hv(f"TOK::{t}") for t in sequence_tokens])
            bound_pairs.append(hdc_bind(self.symbol_hv("ROLE::__SEQ__"), seq_hv))
        return hdc_bundle(bound_pairs)

    def unbind_role_query(self, composite_hv: np.ndarray, role: str, candidate_values: list[str]) -> tuple[str, float]:
        """Query `r ⊕ Composite` against candidate filler hypervectors to recover bound filler."""
        probe = hdc_bind(self.symbol_hv(f"ROLE::{role}"), composite_hv)
        best_val = ""
        best_sim = -2.0
        for val in candidate_values:
            sim = hdc_normalized_similarity(probe, self.symbol_hv(f"VAL::{val}"))
            if sim > best_sim:
                best_sim = sim
                best_val = val
        return best_val, best_sim

    def store_episode(
        self,
        domain: str,
        role_fillers: dict[str, str],
        surprise: float,
        sequence_tokens: list[str] | None = None,
        payload: dict[str, Any] | None = None,
    ) -> int:
        hv = self.encode_record(role_fillers, sequence_tokens=sequence_tokens)
        ep_id = self._next_id
        self._next_id += 1
        rec = HDCEpisodeRecord(
            episode_id=ep_id,
            timestamp=time.time(),
            domain=domain,
            role_fillers=dict(role_fillers),
            surprise=float(surprise),
            payload=dict(payload or {}),
        )
        hv_u8 = hv.view(np.uint8)[None, :]
        if len(self.episodes) >= self.max_episodes:
            # Evict lowest-surprise old episode to preserve homeostatic memory bound
            min_idx = int(np.argmin([e.surprise for e in self.episodes[: self.max_episodes // 2]]))
            self.episodes.pop(min_idx)
            self._matrix_u8 = np.delete(self._matrix_u8, min_idx, axis=0)
        self.episodes.append(rec)
        self._matrix_u8 = np.vstack([self._matrix_u8, hv_u8]) if len(self._matrix_u8) else hv_u8.copy()
        return ep_id

    def query_associative(
        self,
        query_role_fillers: dict[str, str],
        sequence_tokens: list[str] | None = None,
        top_k: int = 5,
    ) -> dict[str, Any]:
        """Vectorized popcount resonance scan across all stored 10,240-bit episodes."""
        t0 = time.perf_counter()
        if not self.episodes:
            return {"matches": [], "latency_ms": 0.0, "scanned": 0}
        q_u8 = self.encode_record(query_role_fillers, sequence_tokens=sequence_tokens).view(np.uint8)
        xor_mat = np.bitwise_xor(self._matrix_u8, q_u8[None, :])
        dists = _POPLUT8[xor_mat].sum(axis=1, dtype=np.int32)
        sims = 1.0 - 2.0 * (dists.astype(np.float64) / HDC_BITS)
        k = min(top_k, len(self.episodes))
        top_idx = np.argpartition(-sims, k - 1)[:k]
        top_idx = top_idx[np.argsort(-sims[top_idx])]
        latency_ms = (time.perf_counter() - t0) * 1000.0
        matches = [
            {
                "episode_id": self.episodes[int(i)].episode_id,
                "domain": self.episodes[int(i)].domain,
                "similarity": round(float(sims[int(i)]), 5),
                "hamming_dist": int(dists[int(i)]),
                "surprise": round(self.episodes[int(i)].surprise, 4),
                "role_fillers": self.episodes[int(i)].role_fillers,
                "payload": self.episodes[int(i)].payload,
            }
            for i in top_idx
        ]
        return {"matches": matches, "latency_ms": round(latency_ms, 4), "scanned": len(self.episodes)}

    def verify_algebraic_laws(self) -> dict[str, Any]:
        """Empirically cross-check Lean 4 Module 9 HDC theorems at `D = 10,240`."""
        r = self.symbol_hv("VERIFY_ROLE")
        f = self.symbol_hv("VERIFY_FILLER")
        x = self.symbol_hv("VERIFY_X")
        y = self.symbol_hv("VERIFY_Y")

        # 1. Exact self-inverse unbinding: r ⊕ (r ⊕ f) == f
        unbound = hdc_bind(r, hdc_bind(r, f))
        exact_unbind = bool(np.array_equal(unbound, f))

        # 2. Exact Hamming isometry: d_H(r ⊕ x, r ⊕ y) == d_H(x, y)
        d_raw = hdc_hamming_distance(x, y)
        d_bound = hdc_hamming_distance(hdc_bind(r, x), hdc_bind(r, y))
        exact_isometry = d_raw == d_bound

        # 3. Permutation distributivity: Π(x ⊕ y) == Π(x) ⊕ Π(y)
        lhs = hdc_permute(hdc_bind(x, y), 37)
        rhs = hdc_bind(hdc_permute(x, 37), hdc_permute(y, 37))
        exact_distrib = bool(np.array_equal(lhs, rhs))

        # 4. Non-commutative sequence order sensitivity: Seq([A, B, C]) vs Seq([C, B, A])
        s_abc = hdc_encode_sequence([r, f, x])
        s_cba = hdc_encode_sequence([x, f, r])
        order_cross_sim = abs(hdc_normalized_similarity(s_abc, s_cba))

        # 5. Multi-role compositional unbinding capacity test (7 bundled role-filler pairs, Miller 7±2!)
        roles = [f"slot_{i}" for i in range(7)]
        vals = [f"concept_{i}" for i in range(7)]
        distractors = [f"distractor_{j}" for j in range(25)]
        candidates = vals + distractors
        frame = self.encode_record(dict(zip(roles, vals)))
        recovered = 0
        for rk, vk in zip(roles, vals):
            pred, _ = self.unbind_role_query(frame, rk, candidates)
            if pred == vk:
                recovered += 1

        return {
            "dimension_bits": HDC_BITS,
            "exact_unbinding": exact_unbind,
            "exact_hamming_isometry": exact_isometry,
            "hamming_xy": d_raw,
            "exact_perm_distributivity": exact_distrib,
            "reversed_sequence_orthogonality_abs_sim": round(float(order_cross_sim), 5),
            "miller_7slot_unbind_accuracy": f"{recovered}/7",
            "all_passed": exact_unbind and exact_isometry and exact_distrib and (order_cross_sim < 0.15) and (recovered == 7),
        }
