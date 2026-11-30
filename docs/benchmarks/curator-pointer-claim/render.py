"""Cloth renderer."""

from dataclasses import dataclass

CANVAS = (240, 236, 228)
BLEND = 0.3


@dataclass
class Stats:
    draws: int = 0
    checks: int = 0


@dataclass
class Plan:
    cloth: tuple
    size: tuple = (64, 64)
    frame: object = None
    frame_size: tuple = None


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def clamp(color):
    return tuple(max(0, min(255, c)) for c in color)


def tint(color):
    return clamp(mix(color, CANVAS, BLEND))


def draw(plan, stats):
    stats.draws += 1
    return [tint(plan.cloth)] * (plan.size[0] * plan.size[1])


def check(frame, stats):
    stats.checks += 1


def rebuild(plan, stats):
    if plan.frame is not None and plan.frame_size == plan.size:
        frame = plan.frame
    else:
        frame = draw(plan, stats)
        plan.frame, plan.frame_size = frame, plan.size
    check(frame, stats)
    return frame
