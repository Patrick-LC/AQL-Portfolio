"""Synthetic illustration; no production code, network calls or orders."""

def select(regime, confirmed):
    return "SHORT_SIGNAL" if regime == "BEAR_TREND" and confirmed else "NO_TRADE"


def apply_result(ledger, signal_id, result):
    if result not in {"TAKE_PROFIT", "STOP_LOSS"}:
        raise ValueError("unsupported result")
    if signal_id in ledger:
        if ledger[signal_id] != result:
            raise ValueError("conflicting result")
        return False
    ledger[signal_id] = result
    return True


if __name__ == "__main__":
    assert select("RANGE", True) == "NO_TRADE"
    assert select("BEAR_TREND", False) == "NO_TRADE"
    assert select("BEAR_TREND", True) == "SHORT_SIGNAL"
    records = {}
    assert apply_result(records, "demo-01", "STOP_LOSS")
    assert not apply_result(records, "demo-01", "STOP_LOSS")
    try:
        apply_result(records, "demo-01", "TAKE_PROFIT")
    except ValueError:
        pass
    else:
        raise AssertionError("conflicting outcome was accepted")
    assert records == {"demo-01": "STOP_LOSS"}
    print("AQL synthetic checks passed")
