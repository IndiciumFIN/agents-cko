import unittest
from private_revision_retention import build_plan, digest, apply_plan


def fixture():
    return [{"artifact_id":"AGCKO-FIX-"+str(i//10),"file_id":"file"+str(i//10),
             "revision_id":"rev"+str(i),"size":i+1,"md5":None,
             "screening_hold":i>=242,"prior_text_path":"history/fixture" if i<167 else None,
             "keep_forever":False} for i in range(252)]


class RetentionTests(unittest.TestCase):
    def test_scope_and_digest(self):
        plan=build_plan(fixture())
        self.assertEqual(len(plan["rows"]),242)
        self.assertEqual(plan["excluded_screening_holds"],10)
        self.assertEqual(digest(plan),digest(build_plan(list(reversed(fixture())))))
        self.assertFalse(plan["publication_authorized"])

    def test_reject_approval_or_drift_before_write(self):
        records=fixture()
        plan=build_plan(records)
        def forbidden(*args):
            self.fail("unexpected external action")
        with self.assertRaises(ValueError):
            apply_plan(plan,"0"*64,records,forbidden,forbidden,forbidden)
        records[0]["size"]+=1
        with self.assertRaises(ValueError):
            apply_plan(plan,digest(plan),records,forbidden,forbidden,forbidden)

    def test_readback_and_idempotence(self):
        records=fixture()
        plan=build_plan(records)
        live={r["revision_id"]:dict(id=r["revision_id"],size=str(r["size"]),keepForever=False) for r in records}
        live["rev0"]["keepForever"]=True
        writes=[]
        journal=[]
        def get(path,fields):
            return dict(live[path.rsplit("/",1)[1]])
        def patch(path,body,fields):
            key=path.rsplit("/",1)[1]
            self.assertEqual(body,{"keepForever":True})
            writes.append(key)
            live[key].update(body)
        self.assertEqual(apply_plan(plan,digest(plan),records,get,patch,journal.append),242)
        self.assertEqual(len(writes),241)
        self.assertEqual(len(journal),242)
        self.assertFalse(any(live["rev"+str(i)]["keepForever"] for i in range(242,252)))

    def test_readback_failure_stops(self):
        records=fixture()
        plan=build_plan(records)
        journal=[]
        writes=[]
        def get(path,fields):
            rid=path.rsplit("/",1)[1]
            return {"id":rid,"size":str(int(rid[3:])+1),"keepForever":False}
        def patch(path,body,fields):
            writes.append(path)
        with self.assertRaises(ValueError):
            apply_plan(plan,digest(plan),records,get,patch,journal.append)
        self.assertEqual(len(writes),1)
        self.assertEqual(journal[0]["status"],"STOP_AND_RECONCILE")


if __name__=="__main__":
    unittest.main()
