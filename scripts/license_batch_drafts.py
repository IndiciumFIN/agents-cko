"""Create unsigned HOLD drafts from an attested exact packet; never sign or commit."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from license_governance import packet_index,canonical,goodhash,read,write
from master_execution_evidence import attest,require

def generate(packet,packet_hash):
    require(goodhash(packet_hash),"packet hash")
    groups=defaultdict(list)
    for ident,row in packet_index(packet).items():
        key=canonical({k:row[k] for k in ("package","version","declared","concluded","flags","purl_sha256")})
        groups[key].append(ident)
    return {"scope":"UNSIGNED_LICENSE_BATCH_DRAFTS_NOT_DECISIONS","packet_sha256":packet_hash,"groups":[{"component_ids":sorted(ids),"decision":"HOLD","signature":None,"requires_human_review":True} for _,ids in sorted(groups.items())],"records":sum(map(len,groups.values())),"approval":False,"promotion_authorized":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--packet",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw=a.packet.read_bytes();doc=read(a.packet);attest(a.packet,tuple(doc[k] for k in ("commit","run_id","run_attempt")));require(raw==a.packet.read_bytes(),"changed packet")
    write(a.output,generate(doc,hashlib.sha256(raw).hexdigest()))
if __name__=="__main__":main()
