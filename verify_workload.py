"""Probe command admission on synthetic hand tracks, including tracking gaps."""
import json
import unittest

from core import filtered, pinch_ratio, score


def frame(t, gap, scale=1):
    points = [[0, 0] for _ in range(21)]
    points[9][0] = scale
    points[8][0] = gap * scale
    return {"time": t, "confidence": 1, "landmarks": points}


class TrackingTests(unittest.TestCase):
    def test_extreme_finite_coordinates_cannot_fake_a_pinch(self):
        frames = [frame(t, 1) for t in (0, .125)]
        for item in frames:
            item["landmarks"][0][0] = -1e308
            item["landmarks"][9][0] = 1e308
        with self.assertRaises(ValueError):
            filtered(frames)

    def test_unrepresentable_ratio_rejected(self):
        item = frame(0, .5, 1e-8)
        item["landmarks"][8][0] = 1e308
        with self.assertRaises(ValueError):
            pinch_ratio(item)

    def test_exact_entry_and_dwell_boundary(self):
        events = filtered([frame(t, .2) for t in (0, .12, .13)])
        self.assertEqual(events, [.12])
        self.assertEqual(score(events, [(0, .12)])["true_commands"], 1)


def simulate():
    total_frames = commands = 0
    for track in range(20_000):
        # Binary fractions eliminate timing jitter at the dwell threshold.
        mode = track % 4
        if mode == 0:
            gaps = [.12] * 10
            expected = [.125]
        elif mode == 1:
            gaps = [.08, .08, .4, .4, .08, .08, .08, .4, .4, .4]
            expected = [.125, .625]
        elif mode == 2:
            gaps = [.4, .1, .4, .4, .1, .4, .4, .4, .1, .4]
            expected = []
        else:
            gaps = [.1] * 10
            expected = [.5]
        frames = [frame(step / 8, gap, scale=1 + track / 100) for step, gap in enumerate(gaps)]
        if mode == 3:
            # First gap cancels the candidate. Second gap must not rearm it.
            for step in (1, 2, 6, 7):
                frames[step]["landmarks"] = None
        actual = filtered(frames)
        if actual != expected:
            raise AssertionError((track, actual, expected))
        commands += len(actual)
        total_frames += len(frames)
    return {"cases": total_frames, "unit": "landmark frame", "tracks": track + 1,
            "commands": commands}


if __name__ == "__main__":
    suite = unittest.main(exit=False)
    if not suite.result.wasSuccessful():
        raise SystemExit(1)
    result = simulate()
    if result["cases"] != 200_000:
        raise AssertionError(f"Expected 200,000 checks, completed {result['cases']:,}")
    print(json.dumps(result, sort_keys=True))