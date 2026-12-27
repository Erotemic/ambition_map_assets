"""Where each train of the belt is, at each second of the timetable.

There is one track, and a second one behind it at each place of `LOOPS`, where a
train goes aside while another passes. `check` refuses a timetable that puts two
trains on one piece of track. The makers of the rooms call it, so a change of a
stop, a speed or a length cannot make two trains meet.

    python3 rail_line.py    print when each train is at each stop
"""

from bisect import bisect_right
from dataclasses import dataclass

#: `STOP_ACCELERATION` in `ambition_platformer2d_core::kinematic_path`.
ACCELERATION = 160
#: The track that must be free between two trains.
CLEAR = 240
STEP = 0.25


@dataclass(frozen=True)
class Loop:
    """A second track behind the first. A switch goes from `x` to
    `x + SWITCH`: `west` is None where the track ends at a buffer stop."""

    west: float | None
    east: float


SWITCH = 480
#: Longer than a track that ends at a buffer stop.
FURTHEST = 5000


@dataclass(frozen=True)
class Run:
    """One cycle of a train: `legs` are `(x, wait)` in order, and it goes back
    to the first one after the last. `body` is what it covers, from that x.
    `aside`: it stands and passes on the second track where there is one."""

    name: str
    speed: float
    legs: tuple
    body: tuple
    aside: bool = False
    #: The second of its cycle at which the timetable begins.
    start: float = 0.0

    def times(self):
        """`(arrive, leave, x)` of each stop of the cycle, and its length."""
        now, made = 0.0, []
        for (x, wait), (to, _) in zip(self.legs, self.legs[1:] + self.legs[:1]):
            made.append((now, now + wait, x))
            now += wait + abs(to - x) / self.speed + self.speed / ACCELERATION
        return made, now

    def track(self):
        """A function of the time that gives the x of the train."""
        stops, cycle = self.times()
        arrivals = [arrive for arrive, _, _ in stops]
        ramp, reach = self.speed / ACCELERATION, self.speed ** 2 / ACCELERATION / 2

        def at(time):
            time = (time + self.start) % cycle
            nth = bisect_right(arrivals, time) - 1
            _, leave, x = stops[nth]
            to = stops[(nth + 1) % len(stops)][2]
            gone, whole = time - leave, abs(to - x)
            if gone <= 0 or not whole:
                return x
            last = whole / self.speed + ramp
            if gone < ramp:
                far = ACCELERATION * gone ** 2 / 2
            elif gone > last - ramp:
                far = whole - ACCELERATION * max(0.0, last - gone) ** 2 / 2
            else:
                far = reach + self.speed * (gone - ramp)
            return x + far * (1 if to > x else -1)

        return at, cycle


def on_the_main_track(run, x, loops):
    """The parts of the train that cover the first track, as spans."""
    spans = [(x + run.body[0], x + run.body[1])]
    if not run.aside:
        return spans
    for loop in loops:
        # A car on a switch covers both tracks.
        a = loop.west + SWITCH if loop.west is not None else loop.east - FURTHEST
        b = loop.east
        spans = [part for p, q in spans for part in ((p, min(q, a)), (max(p, b), q)) if part[1] > part[0]]
    return spans


def meets(runs, loops, cycle):
    """Each time that two trains are nearer than `CLEAR` on one track."""
    places = [(run, run.track()[0]) for run in runs]
    found, time = [], 0.0
    while time < cycle:
        here = [(run.name, on_the_main_track(run, at(time), loops)) for run, at in places]
        for i, (a, spans) in enumerate(here):
            for b, others in here[i + 1:]:
                if any(p < s + CLEAR and r < q + CLEAR for p, q in spans for r, s in others):
                    found.append((time, a, b))
        time += STEP
    return found


def check(runs, loops):
    cycle = max(run.times()[1] for run in runs)
    for run in runs:
        times = cycle / run.times()[1]
        if abs(times - round(times)) > 1e-3:
            raise SystemExit(f"{run.name}: a cycle of {run.times()[1]:.3f} s does not fit in {cycle:.3f} s")
    found = meets(runs, loops, cycle)
    if found:
        time, a, b = found[0]
        raise SystemExit(f"{a} and {b} are on one track at {time:.2f} s, and at {len(found) - 1} other times")
