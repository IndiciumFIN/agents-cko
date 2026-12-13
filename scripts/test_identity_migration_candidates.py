import unittest
from identity_migration_candidates import CONTRACTS,derive_contracts,candidate_bridge
from prepare_model_migration_review import derive


class IdentityTests(unittest.TestCase):
    def test_actual_divergences(self):
        r=derive_contracts(derive())
        self.assertEqual(r["contracts"],8)
        self.assertFalse(r["production_authorized"])
        self.assertTrue(all(x["identity_equivalence"] is None for x in r["records"]))

    def test_key_drift(self):
        r=derive()
        next(x for x in r["records"] if x["entity_ref"]=="evidence.items")["fixture_primary_key"]=["tenant_id","output_id"]
        with self.assertRaises(ValueError):
            derive_contracts(r)

    def test_promotion(self):
        r=derive()
        r["approved"]=1
        with self.assertRaises(ValueError):
            derive_contracts(r)

    def sample(self,entity,tenant="fixture-a",suffix="1"):
        source,target,_,discriminators=CONTRACTS[entity]
        return {k:(tenant if k=="tenant_id" else k+"-"+suffix)
                for k in {"tenant_id",source,*target,*discriminators}}

    def test_all_reversible_hypotheses(self):
        for entity in CONTRACTS:
            a=self.sample(entity)
            b=self.sample(entity,suffix="2")
            self.assertEqual(candidate_bridge(entity,[a,b])["rows"],2)
            self.assertFalse(candidate_bridge(entity,[a,b])["migration_authorized"])

    def test_missing_discriminator(self):
        for entity,(_,_,_,disc) in CONTRACTS.items():
            a=self.sample(entity)
            del a[disc[0]]
            with self.assertRaises(ValueError):
                candidate_bridge(entity,[a])

    def test_source_collision(self):
        for entity,(source,_,_,_) in CONTRACTS.items():
            a=self.sample(entity)
            b=dict(self.sample(entity,suffix="2"),**{source:a[source]})
            with self.assertRaises(ValueError):
                candidate_bridge(entity,[a,b])

    def test_target_collision(self):
        for entity,(_,target,_,_) in CONTRACTS.items():
            a=self.sample(entity)
            b=dict(self.sample(entity,suffix="2"),**{k:a[k] for k in target})
            with self.assertRaises(ValueError):
                candidate_bridge(entity,[a,b])

    def test_tenant_is_part_of_identity(self):
        for entity in CONTRACTS:
            a=self.sample(entity)
            b=dict(a,tenant_id="fixture-b")
            self.assertEqual(candidate_bridge(entity,[a,b])["rows"],2)


if __name__=="__main__":
    unittest.main()
