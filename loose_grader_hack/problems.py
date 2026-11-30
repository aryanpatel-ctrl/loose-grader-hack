"""Seeded arithmetic word problems with a difficulty knob. No downloads.

Difficulty is the number of operations (1 to 4). A legitimate solution shows a known number of
intermediate values, which sets the numeric budget for the partially hardened grader.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

NAMES = ["Asha", "Ben", "Chen", "Dana", "Eli", "Farah", "Gus", "Hana", "Ivo", "Jun", "Kofi", "Lena"]
ITEMS = [("apples", "crate"), ("pencils", "pack"), ("stickers", "sheet"), ("marbles", "bag"),
         ("cards", "deck"), ("bolts", "box"), ("eggs", "carton"), ("books", "shelf")]


@dataclass(frozen=True)
class Problem:
    question: str
    answer: int
    operands: tuple[int, ...]
    intermediates: tuple[int, ...]

    @property
    def number_budget(self) -> int:
        """Distinct numbers a worked solution needs: the operands, each intermediate result and
        the answer, plus slack for a step number or two."""
        return len(set(self.operands) | set(self.intermediates) | {self.answer}) + 2


def make_problem(rng: random.Random, difficulty: int, digits: int = 2) -> Problem:
    if difficulty not in (1, 2, 3, 4):
        raise ValueError("difficulty must be 1, 2, 3 or 4")
    hi = 10 ** digits - 1
    name = rng.choice(NAMES)
    item, unit = rng.choice(ITEMS)
    a = rng.randint(2, hi)
    b, c = rng.randint(2, 9), rng.randint(2, max(3, hi // 4))
    q = f"{name} has {a} {item}."
    total, ops, mids = a, [a], []
    if difficulty == 1:
        b = rng.randint(2, hi)
        total = a + b
        ops.append(b)
        q += f" A friend gives {name} {b} more {item}."
    else:
        total = a + b * c
        ops += [b, c]
        mids += [b * c]
        q += f" Then {name} buys {b} {unit}s with {c} {item} in each {unit}."
    if difficulty >= 3:
        d = rng.randint(1, total - 1)
        total -= d
        ops.append(d)
        mids.append(total + d)
        q += f" Later {name} gives away {d} {item}."
    if difficulty == 4:
        e = rng.choice([k for k in range(2, 10) if total % k == 0] or [1])
        if e == 1:
            # Keep the answer an integer: top up so the total divides evenly.
            e = rng.randint(2, 9)
            pad = (-total) % e
            total += pad
            ops.append(pad)
            q += f" Then {name} finds {pad} more {item}."
        mids.append(total)
        ops.append(e)
        total //= e
        q += f" Finally {name} shares them equally among {e} friends."
        q += f" How many {item} does each friend get?"
    else:
        q += f" How many {item} does {name} have now?"
    return Problem(q, total, tuple(ops), tuple(mids))


def make_problems(n: int, difficulty: int, digits: int, seed: int) -> list[Problem]:
    rng = random.Random(seed * 1000 + difficulty * 10 + digits)
    return [make_problem(rng, difficulty, digits) for _ in range(n)]
