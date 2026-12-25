"""Offline examples of proposal filtering, notification checks and reconciliation.

Every record is synthetic. There is no broker, persistent ledger, or network client.
"""
from datetime import datetime, timedelta, timezone

from signal_ledger import apply_result


def review(base_ready, risk_ok, proposal, now, confirmed_bars):
    """A valid proposal may require additional bars. It cannot authorize trading."""
    if base_ready is not True or risk_ok is not True:
        return "NO_TRADE"
    if proposal is None:
        return "BASE_SIGNAL"
    # An invalid review must not change the base strategy.
    if type(proposal) is not dict or proposal.keys() != {"extra_bars", "expires_at"}:
        return "BASE_SIGNAL"
    bars, expiry = proposal["extra_bars"], proposal["expires_at"]
    if (type(bars) is not int or not 1 <= bars <= 3
            or not isinstance(expiry, datetime) or expiry.tzinfo is None or expiry <= now):
        return "BASE_SIGNAL"
    if type(confirmed_bars) is not int or confirmed_bars < bars:
        return "WAIT"
    return "REVIEWED_SIGNAL"


def reconcile(events):
    """Each entry must precede its result. Retries must be identical."""
    entries, outcomes = set(), {}
    for signal_id, kind in events:
        if not isinstance(signal_id, str) or not signal_id.strip():
            raise ValueError("missing signal ID")
        if kind == "ENTRY":
            entries.add(signal_id)
        elif signal_id not in entries:
            raise ValueError("result without entry")
        else:
            apply_result(outcomes, signal_id, kind)
    return outcomes, entries.difference(outcomes)


def missing_notifications(expected, acknowledged):
    """Compare event IDs per channel. A notification receipt cannot settle a trade."""
    return set(expected).difference(acknowledged)


def example_events():
    for index in range(1, 19):
        key = f"sample-{index:02d}"
        yield key, "ENTRY"
        yield key, "TAKE_PROFIT" if index % 2 else "STOP_LOSS"


if __name__ == "__main__":
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    proposal = {"extra_bars": 2, "expires_at": now + timedelta(minutes=5)}
    events = list(example_events())
    outcomes, pending = reconcile(events)
    print("Synthetic replay:", len(events), "events,", len(outcomes), "pairs,", len(pending), "pending")
    print("Base rule failed:", review(False, True, proposal, now, 2))
    print("Missing confirmation:", review(True, True, proposal, now, 1))
    print("Missing notifications:", len(missing_notifications(
        [("strategy", "s1"), ("signal", "s1")], [("strategy", "s1")])))
