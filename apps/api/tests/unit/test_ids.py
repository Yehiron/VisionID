from sara.shared.ids import uuid7


def test_uuid7_version_y_variante() -> None:
    value = uuid7()
    assert value.version == 7
    assert value.variant == "specified in RFC 4122"


def test_uuid7_ordenable_por_tiempo() -> None:
    first, second = uuid7(1_700_000_000_000), uuid7(1_700_000_000_001)
    assert first < second


def test_uuid7_unicos() -> None:
    assert len({uuid7(1) for _ in range(1000)}) == 1000
