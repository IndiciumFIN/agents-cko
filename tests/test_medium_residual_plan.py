import unittest
from medium_residual_plan import graph, vendor_population, population
class MediumPlanTests(unittest.TestCase):
    def test_graph_direction_and_cycle(self):
        sbom={"packages":[{"SPDXID":"a","name":"git"},{"SPDXID":"b","name":"lib-a"},{"SPDXID":"c","name":"lib-b"}],
              "relationships":[{"spdxElementId":"b","relatedSpdxElement":"a","relationshipType":"DEPENDENCY_OF"},
                               {"spdxElementId":"b","relatedSpdxElement":"c","relationshipType":"DEPENDS_ON"},
                               {"spdxElementId":"c","relatedSpdxElement":"a","relationshipType":"DEPENDS_ON"},
                               {"spdxElementId":"c","relatedSpdxElement":"missing","relationshipType":"DEPENDS_ON"}]}
        g,_,paths=graph(sbom,"development")
        self.assertEqual(paths["c"],[["a","b","c"]])
        self.assertEqual(g["unresolved_dependency_relationships"],1)
        self.assertFalse(g["install_provenance_verified"])
        sbom["packages"].append(sbom["packages"][0])
        with self.assertRaises(ValueError): graph(sbom,"development")
    def test_vendor_counts(self):
        row={"vulnerability_id":"CVE-2026-1234","package":"x","installed_version":"1","severity":"Medium","fix_state":"not-fixed","match_count":2}
        self.assertEqual(sum(vendor_population([row,row]).values()),4)
        for count in (0,-1,True,"1"):
            with self.assertRaises(ValueError): vendor_population([dict(row,match_count=count)])
    def test_policy_population_is_not_merely_total(self):
        a={"package":"x","severity":"Medium","match_count":1}
        b=dict(a,package="y")
        self.assertNotEqual(population([a]),population([b]))
if __name__=="__main__": unittest.main()
