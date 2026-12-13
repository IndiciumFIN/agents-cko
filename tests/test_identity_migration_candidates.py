import unittest
from identity_migration_candidates import CONTRACTS,derive_contracts,candidate_bridge,bind_native,observe_rows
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

    def native_fixture(self):
        review=derive()
        contracts=derive_contracts(review)
        native={}
        for c in contracts["records"]:
            fields=list(dict.fromkeys(c["target_key"]+c["discriminators"]))
            native[c["fixture"]]={"columns":[{"name":k,"type":"uuid" if k in c["target_key"] else "text",
                                               "not_null":True} for k in fields],
                                  "constraints":[{"kind":"p","validated":True,
                                      "definition":"PRIMARY KEY ("+", ".join(c["target_key"])+")"}]}
        return review,native

    def test_native_binding(self):
        r=bind_native(*self.native_fixture())
        self.assertEqual(len(r["records"]),8)
        self.assertTrue(all(c["physical_equivalence"]=="HOLD" for c in r["records"]))

    def test_native_discriminator_missing(self):
        review,native=self.native_fixture()
        native["source_candidate.evidence"]["columns"].pop()
        with self.assertRaises(ValueError):
            bind_native(review,native)

    def test_native_key_type_drift(self):
        review,native=self.native_fixture()
        native["source_candidate.evidence"]["columns"][0]["type"]="text"
        with self.assertRaises(ValueError):
            bind_native(review,native)

    def test_native_projection_order_and_tenant(self):
        c=derive_contracts(derive())["records"][0]
        fields=set(c["target_key"]+c["discriminators"])
        a={k:k+"-1" for k in fields}
        b=dict(a,tenant_id="fixture-b")
        self.assertEqual(observe_rows(c,[a,b]),observe_rows(c,[b,a]))
        self.assertNotEqual(observe_rows(c,[a]),observe_rows(c,[a,b]))
        with self.assertRaises(ValueError):
            observe_rows(c,[a,a])

    def test_native_empty_and_changed_projection(self):
        c=derive_contracts(derive())["records"][0]
        self.assertEqual(observe_rows(c,[])["observation"],"HOLD_NO_FIXTURE_ROWS")
        a={k:k+"-1" for k in set(c["target_key"]+c["discriminators"])}
        b=dict(a,**{c["discriminators"][0]:"changed"})
        self.assertNotEqual(observe_rows(c,[a])["projection_sha256"],observe_rows(c,[b])["projection_sha256"])

    def test_tenant_is_part_of_identity(self):
        for entity in CONTRACTS:
            a=self.sample(entity)
            b=dict(a,tenant_id="fixture-b")
            self.assertEqual(candidate_bridge(entity,[a,b])["rows"],2)


if __name__=="__main__":
    unittest.main()
