import unittest
from evaluate_container_candidates import candidate, candidate_ref, pinned, KEYS

class CandidateTests(unittest.TestCase):
    def test_three_candidates(self):
        self.assertEqual(len({candidate(k) for k in KEYS}),3)
    def test_docker_alias(self):
        self.assertEqual(pinned("postgres:17.12-alpine3.24",["docker.io/library/postgres@sha256:"+"a"*64]),
                         "postgres:17.12-alpine3.24@sha256:"+"a"*64)
    def test_wrong_repository(self):
        with self.assertRaises(ValueError):
            pinned("postgres:17",["other@sha256:"+"a"*64])
    def test_ambiguous_digest(self):
        with self.assertRaises(ValueError):
            pinned("postgres:17",["postgres@sha256:"+"a"*64,"postgres@sha256:"+"b"*64])
    def test_candidate_refs_locked(self):
        for key in KEYS:
            self.assertRegex(candidate_ref(key), r"@sha256:[a-f0-9]{64}$")
if __name__=="__main__":
    unittest.main()
