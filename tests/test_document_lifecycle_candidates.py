"""Actual representation review and synthetic distribution lifecycle tests."""
import unittest
from document_representation_review import inspect,derive
from document_distribution_candidate import reconcile


class RepresentationTests(unittest.TestCase):
    def test_actual_markdown_population(self):
        result=derive()
        self.assertEqual(result["documents"],35)
        self.assertEqual(result["utf8_readable"],35)
        self.assertFalse(result["formal_approval"])
        self.assertTrue(all(r["accessibility_conformance"]=="NOT_ASSESSED" for r in result["records"]))

    def test_heading_observations(self):
        r=inspect(b"# Title\n### Jump\n```\n# not a title\n```\n")
        self.assertEqual((r["heading_count"],r["heading_level_jumps"]),(2,1))

    def test_missing_metadata_and_fence(self):
        r=inspect(b"# Title\n~~~\n")
        self.assertIsNone(r["language_declared"])
        self.assertTrue(r["unclosed_fence"])

    def test_invalid_utf8(self):
        with self.assertRaises(UnicodeDecodeError):
            inspect(bytes([255]))


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.binding={"tenant":"fixture-a","distribution_id":"d1","version":"1",
                      "sha256":"a"*64,"recipient":"fixture-r","channel":"fixture"}
        self.events=[dict(self.binding,event_id=str(i),kind=kind,
                          observed_at=f"2026-01-01T00:0{i}:00+00:00",evidence_sha256="b"*64)
                     for i,kind in enumerate(("DELIVERY_OBSERVED","ACKNOWLEDGEMENT_OBSERVED","REVOCATION_OBSERVED"))]

    def test_lifecycle(self):
        r=reconcile(self.binding,self.events)
        self.assertTrue(r["acknowledgement_observed"])
        self.assertTrue(r["revocation_observed"])
        self.assertFalse(r["actual_delivery"])
        self.assertFalse(r["actual_revocation"])
        self.assertFalse(r["authorization"])

    def test_empty(self):
        self.assertFalse(reconcile(self.binding,[])["delivery_observed"])

    def test_scope_and_version(self):
        for field in self.binding:
            events=[dict(self.events[0]),dict(self.events[1],**{field:"wrong"})]
            with self.subTest(field=field),self.assertRaises(ValueError):
                reconcile(self.binding,events)

    def test_acknowledgement_before_delivery(self):
        with self.assertRaises(ValueError):
            reconcile(self.binding,self.events[1:])

    def test_revocation_before_delivery(self):
        with self.assertRaises(ValueError):
            reconcile(self.binding,self.events[2:])

    def test_after_revocation(self):
        with self.assertRaises(ValueError):
            reconcile(self.binding,[*self.events,dict(self.events[1],event_id="new")])

    def test_duplicate_event(self):
        with self.assertRaises(ValueError):
            reconcile(self.binding,[self.events[0],dict(self.events[1],event_id="0")])

    def test_chronology_and_timezone(self):
        for t in ("2025-01-01T00:00:00+00:00","2026-01-01T00:02:00"):
            with self.subTest(t=t),self.assertRaises(ValueError):
                reconcile(self.binding,[self.events[0],dict(self.events[1],observed_at=t)])

    def test_invalid_evidence(self):
        with self.assertRaises(ValueError):
            reconcile(self.binding,[dict(self.events[0],evidence_sha256="wrong")])


if __name__=="__main__":
    unittest.main()
