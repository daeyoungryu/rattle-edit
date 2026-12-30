import struct
from itertools import product

import pytest
import rattle_edit as api
from nltk.metrics.distance import edit_distance
from rattle_edit import InvalidInput, _send, edit_distance_batch


def test_edits():
    words = ["".join(bits) for n in range(5) for bits in product("ab", repeat=n)]
    words += ["서울", "🚄", "\ud800", "\x00", "é", "é", "a🚄한"]
    pairs = list(product(words, repeat=2))
    assert edit_distance_batch(iter(pairs)) == [edit_distance(*p) for p in pairs]
    assert edit_distance_batch([("ba", "ab"), ("kitten", "sitting")]) == [2, 3]


def test_edit_limits():
    long = "x" * 4096
    assert edit_distance_batch([("", long), (long, "")]) == [4096, 4096]
    with pytest.raises(TypeError):
        edit_distance_batch([("OK", b"x")])
    with pytest.raises(ValueError):
        edit_distance_batch([(long + "x", "")])
    with pytest.raises(ValueError, match="work"):
        edit_distance_batch([(long, long)] * 9)


@pytest.mark.parametrize(
    "words",
    [(11, 1, 0, 1114112), (12, 1, 0, 3), (12, 1, 1, 1, 257), (12, 1, 1, 2, 33620224)],
)
def test_invalid_records(words):
    with pytest.raises(InvalidInput):
        _send(bytearray(struct.pack(f"<{len(words)}I", *words)))


def test_batch_limits(monkeypatch):
    assert edit_distance_batch([]) == []
    monkeypatch.setattr(api, "_MAX_BYTES", 15)
    with pytest.raises(ValueError):
        edit_distance_batch([("a", "b")])


def test_reject_foreign_operation():
    import struct

    import pytest
    import rattle_edit as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
