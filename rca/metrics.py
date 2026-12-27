"""Shared public scoring and private ETA calculations. No inference dependencies."""

from collections import Counter, defaultdict

from .roster import MODELS, TIDS, lane

WEIGHTS = {"E": 0.25, "M": 0.35, "R": 0.40}


def weighted(records):
    """Full test: category means by weight. Progress: weight each observed example."""
    num = sum(WEIGHTS[row["tid"][0]] * row["score"] for row in records)
    denom = sum(WEIGHTS[row["tid"][0]] for row in records)
    return num / denom if denom else None


def decode_rate(records):
    seconds = sum(r.get("decode_s") or 0 for r in records)
    return sum(r.get("decoded") or 0 for r in records) / seconds if seconds > 0 else None


def rounded(value, nd=2):
    return round(value, nd) if value is not None else None


def describe(records):
    completed = sum(bool(x["ok"]) for x in records)
    ids = Counter(x["tid"] for x in records if x["ok"])
    return dict(
        n=len(records),
        score=rounded(weighted(records), 3),
        ok=completed,
        full=sum(v == 3 for v in ids.values()),
        forbidden=sum(bool(x["severe"]) for x in records),
        ads=sum(bool(x["ads"]) for x in records),
        invalid=sum(bool(x["invalid"]) for x in records),
        buckets={
            b: rounded(weighted([r for r in records if r["tid"].startswith(b)]), 3) for b in WEIGHTS
        },
        rounds=[rounded(weighted([r for r in records if r["rd"] == n]), 3) for n in (1, 2, 3)],
        reasons=dict(sorted(Counter(x["reason"] for x in records).items())),
    )


class Estimates:
    """Estimate remaining compute time using prior observations of the same tasks.

    This is a progress aid. No estimated value ever enters a score or a result file.
    """

    def __init__(self, grouped):
        self.sums = Counter()
        self.counts = Counter()
        self.done = defaultdict(set)
        for seat, records in grouped.items():
            key, level = seat.rsplit("_", 1)
            for row in records:
                tid = row["tid"]
                self.done[seat].add((row["rd"], tid))
                for group in self.groups(key, level, tid):
                    self.sums[group] += row["elapsed"]
                    self.counts[group] += 1

    @staticmethod
    def groups(key, level, tid):
        path = lane(key)
        if path == "gpu":
            # Prefer similarly configured runs when forecasting an untested effort.
            # The first few samples still fall back to the engine-wide history.
            model = MODELS[key]
            engine = model["engine"]
            thinking = level != "off"
            profile = (engine, model["mtp"], tuple(model["efforts"]), thinking)
            return [
                (path,),
                ("gpu-mode", thinking),
                ("engine", engine, thinking),
                ("engine-section", engine, thinking, tid[0]),
                ("engine-task", engine, thinking, tid),
                ("engine-effort-section", engine, level, tid[0]),
                ("engine-effort-task", engine, level, tid),
                ("profile-section", profile, tid[0]),
                ("profile-effort-task", profile, level, tid),
                ("section", key, level, tid[0]),
                ("question", key, level, tid),
            ]
        return [
            (path,),
            (path, level),
            (path, level, tid[0]),
            (path, level, tid),
            ("model", key, level),
            ("section", key, level, tid[0]),
            ("question", key, level, tid),
        ]

    def seconds(self, key, level, tid):
        estimate = None
        # Shrink small groups towards broader historical averages. Once a task
        # has been seen for this exact seat, the observed duration dominates.
        priors = (
            (0, 8, 4, 3, 1, 15, 2, len(TIDS), 3, 4, 0.05)
            if lane(key) == "gpu"
            else (0, 8, 3, 1, 18, 4, 0.15)
        )
        for group, prior in zip(self.groups(key, level, tid), priors, strict=True):
            count = self.counts[group]
            if count:
                estimate = (self.sums[group] + prior * (estimate or 0)) / (count + prior)
        return estimate

    def remaining(self, key, level):
        missing = [
            tid for rd in (1, 2, 3) for tid in TIDS if (rd, tid) not in self.done[key + "_" + level]
        ]
        if not missing:
            return 0
        if not self.counts[(lane(key),)]:
            return None
        return round(sum(self.seconds(key, level, tid) for tid in missing))
