"""Public contract examples, independent of the historical acceptance suite."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code-examples"))
from replay import example_events, missing_notifications, reconcile, review
from signal_ledger import select

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)
PROPOSAL = {"extra_bars": 2, "expires_at": NOW + timedelta(minutes=10)}


class SignalTests(unittest.TestCase):
    def test_regime_and_confirmation(self):
        self.assertEqual(select("RANGE", True), "NO_TRADE")
        self.assertEqual(select("BEAR_TREND", False), "NO_TRADE")
        self.assertEqual(select("BEAR_TREND", True), "SHORT_SIGNAL")

    def test_base_and_risk_have_priority(self):
        for ready, risk in [(True, False), (False, True), (False, False), ("yes", True)]:
            self.assertEqual(review(ready, risk, PROPOSAL, NOW, 3), "NO_TRADE")

    def test_confirmation_can_only_add_a_requirement(self):
        self.assertEqual(review(True, True, None, NOW, 0), "BASE_SIGNAL")
        self.assertEqual(review(True, True, PROPOSAL, NOW, 1), "WAIT")
        self.assertEqual(review(True, True, PROPOSAL, NOW, 2), "REVIEWED_SIGNAL")

    def test_expired_or_malformed_proposal_ignored(self):
        for bad in (None, {}, {**PROPOSAL, "expires_at": NOW}, {**PROPOSAL, "expires_at": "later"},
                    {**PROPOSAL, "extra_bars": 0}, {**PROPOSAL, "extra_bars": 4},
                    {**PROPOSAL, "extra_bars": True}):
            self.assertEqual(review(True, True, bad, NOW, 0), "BASE_SIGNAL")

    def test_prohibited_fields_cannot_change_strategy(self):
        for name in ("open", "size", "exit", "leverage", "risk_limit", "submit"):
            self.assertEqual(review(True, True, {**PROPOSAL, name: 1}, NOW, 0), "BASE_SIGNAL")


class LedgerTests(unittest.TestCase):
    def test_synthetic_pairs(self):
        events = list(example_events())
        results, pending = reconcile(events)
        self.assertEqual((len(events), len(results), pending), (36, 18, set()))

    def test_retry(self):
        events = list(example_events())
        self.assertEqual(reconcile(events + events), reconcile(events))

    def test_conflicting_outcomes_rejected(self):
        with self.assertRaisesRegex(ValueError, "conflicting"):
            reconcile([("a", "ENTRY"), ("a", "STOP_LOSS"), ("a", "TAKE_PROFIT")])

    def test_orphan_rejected(self):
        with self.assertRaisesRegex(ValueError, "without entry"):
            reconcile([("a", "ENTRY"), ("b", "STOP_LOSS")])

    def test_missing_id_or_unknown_event_rejected(self):
        for rows in [[("", "ENTRY")], [("a", "ENTRY"), ("a", "ACK")]]:
            with self.assertRaises(ValueError):
                reconcile(rows)

    def test_open_events_remain_pending(self):
        self.assertEqual(reconcile([("b", "ENTRY")]), ({}, {"b"}))

    def test_notification_receipts_are_channel_specific(self):
        expected = [("strategy", "a"), ("signal", "a")]
        self.assertEqual(missing_notifications(expected, [("strategy", "a")] * 2), {("signal", "a")})
        self.assertEqual(missing_notifications(expected, expected), set())
