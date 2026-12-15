import datetime
import operator
import random
import zoneinfo
from decimal import Decimal as D

from xocto import ranges


def _shuffled(ranges_, *, seed=42):
    ranges_ = ranges_.copy()
    random.seed(seed)
    random.shuffle(ranges_)
    return ranges_


def benchmark_any_overlapping(benchmark):
    ranges_ = _shuffled([ranges.Range(D(i), D(i + 1)) for i in range(1000)])
    any_overlapping = benchmark(ranges.any_overlapping, ranges_)
    assert any_overlapping is False


def benchmark_any_gaps(benchmark):
    ranges_ = _shuffled([ranges.Range(D(i), D(i + 1)) for i in range(1000)])
    any_gaps = benchmark(ranges.any_gaps, ranges_)
    assert any_gaps is False


class BenchmarkFiniteDatetimeRange:
    def benchmark_intersection_is_none(self, benchmark):
        r1 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1),
            datetime.datetime(2020, 1, 2),
        )
        r2 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 3),
            datetime.datetime(2020, 1, 4),
        )

        result = benchmark(lambda: r2 & r1)

        assert result is None

    def benchmark_intersection_is_not_none(self, benchmark):
        r1 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1),
            datetime.datetime(2020, 1, 3),
        )
        r2 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 2),
            datetime.datetime(2020, 1, 4),
        )

        result = benchmark(lambda: r2 & r1)

        assert result == ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 2),
            datetime.datetime(2020, 1, 3),
        )

    def benchmark_union_is_none(self, benchmark):
        r1 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1),
            datetime.datetime(2020, 1, 2),
        )
        r2 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 3),
            datetime.datetime(2020, 1, 4),
        )

        result = benchmark(lambda: r2 | r1)

        assert result is None

    def benchmark_union_is_not_none(self, benchmark):
        r1 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1),
            datetime.datetime(2020, 1, 3),
        )
        r2 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 2),
            datetime.datetime(2020, 1, 4),
        )

        result = benchmark(lambda: r2 | r1)

        assert result == ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1),
            datetime.datetime(2020, 1, 4),
        )

    def benchmark_sorting(self, benchmark):
        sorted_ranges_ = []
        dt = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        for _ in range(100_000):
            sorted_ranges_.append(
                ranges.FiniteDatetimeRange(dt, dt + datetime.timedelta(hours=1))
            )
            dt += datetime.timedelta(hours=1)

        ranges_ = _shuffled(sorted_ranges_)

        result = benchmark(lambda: sorted(ranges_))
        assert result == sorted_ranges_

    # Most callers pass aware datetimes, which convert to UTC much faster than naive ones.

    def benchmark_init_utc(self, benchmark):
        start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        end = datetime.datetime(2020, 1, 2, tzinfo=datetime.timezone.utc)

        result = benchmark(ranges.FiniteDatetimeRange, start, end)

        assert result.start == start

    def benchmark_init_local(self, benchmark):
        tz = zoneinfo.ZoneInfo("Australia/Adelaide")
        start = datetime.datetime(2020, 1, 1, tzinfo=tz)
        end = datetime.datetime(2020, 1, 2, tzinfo=tz)

        result = benchmark(ranges.FiniteDatetimeRange, start, end)

        assert result.start == start

    def benchmark_init_fixed_offset(self, benchmark):
        tz = zoneinfo.ZoneInfo("Etc/GMT-10")
        start = datetime.datetime(2020, 1, 1, tzinfo=tz)
        end = datetime.datetime(2020, 1, 2, tzinfo=tz)

        result = benchmark(ranges.FiniteDatetimeRange, start, end)

        assert result.start == start

    def benchmark_intersection_is_none_utc(self, benchmark):
        r1 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc),
            datetime.datetime(2020, 1, 2, tzinfo=datetime.timezone.utc),
        )
        r2 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 3, tzinfo=datetime.timezone.utc),
            datetime.datetime(2020, 1, 4, tzinfo=datetime.timezone.utc),
        )

        result = benchmark(lambda: r2 & r1)

        assert result is None

    def benchmark_intersection_is_not_none_utc(self, benchmark):
        r1 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc),
            datetime.datetime(2020, 1, 3, tzinfo=datetime.timezone.utc),
        )
        r2 = ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 2, tzinfo=datetime.timezone.utc),
            datetime.datetime(2020, 1, 4, tzinfo=datetime.timezone.utc),
        )

        result = benchmark(lambda: r2 & r1)

        assert result == ranges.FiniteDatetimeRange(
            datetime.datetime(2020, 1, 2, tzinfo=datetime.timezone.utc),
            datetime.datetime(2020, 1, 3, tzinfo=datetime.timezone.utc),
        )

    def benchmark_start(self, benchmark):
        start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        r = ranges.FiniteDatetimeRange(start, start + datetime.timedelta(days=1))

        result = benchmark(operator.attrgetter("start"), r)

        assert result == start

    def benchmark_end(self, benchmark):
        start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        end = start + datetime.timedelta(days=1)
        r = ranges.FiniteDatetimeRange(start, end)

        result = benchmark(operator.attrgetter("end"), r)

        assert result == end

    def benchmark_hash(self, benchmark):
        start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        r = ranges.FiniteDatetimeRange(start, start + datetime.timedelta(days=1))

        benchmark(hash, r)

    def benchmark_eq(self, benchmark):
        start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        end = start + datetime.timedelta(days=1)
        r1 = ranges.FiniteDatetimeRange(start, end)
        r2 = ranges.FiniteDatetimeRange(start, end)

        result = benchmark(operator.eq, r1, r2)

        assert result is True

    def benchmark_contains(self, benchmark):
        start = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
        r = ranges.FiniteDatetimeRange(start, start + datetime.timedelta(days=1))

        result = benchmark(operator.contains, r, start + datetime.timedelta(hours=12))

        assert result is True
