"""Inspect differing OCI layers without extracting files or publishing their content."""
import hashlib
import gzip
import json
from pathlib import Path
import tarfile
import tempfile
from evaluate_container_candidates import run

def require(ok,why):
    if not ok:raise ValueError(why)
def sha(data):return hashlib.sha256(data).hexdigest()
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def hash_stream(stream):
    h=hashlib.sha256()
    for block in iter(lambda:stream.read(1024*1024),b""):h.update(block)
    return h.hexdigest()
def inventory(stream):
    rows={};order=[]
    with tarfile.open(fileobj=stream,mode="r|") as layer:
        for member in layer:
            require(len(order)<200000 and len(member.name)<=4096,"layer limit")
            name=member.name
            require(name not in rows,"duplicate layer member")
            content=None
            if member.isfile():
                with layer.extractfile(member) as data:content=hash_stream(data)
            rows[name]={"content_sha256":content,"type":member.type.hex(),"size":member.size,
                        "mode":member.mode,"uid":member.uid,"gid":member.gid,"mtime":member.mtime,
                        "linkname":member.linkname,"pax_sha256":sha(canonical(member.pax_headers)),
                        "devmajor":member.devmajor,"devminor":member.devminor}
            order.append(name)
    return rows,order
def compare(a,b):
    ar,ao=a;br,bo=b
    added=sorted(set(br)-set(ar));removed=sorted(set(ar)-set(br));changes=[]
    for name in sorted(set(ar)&set(br)):
        fields=sorted(k for k in ar[name] if ar[name][k]!=br[name][k])
        if fields:changes.append({"path":name,"fields":fields})
    return {"first_entries":len(ar),"second_entries":len(br),"added_count":len(added),"removed_count":len(removed),
            "changed_count":len(changes),"content_changed_count":sum("content_sha256" in x["fields"] for x in changes),
            "metadata_only_count":sum("content_sha256" not in x["fields"] for x in changes),
            "entry_order_equal":ao==bo,"added_sample":added[:100],"removed_sample":removed[:100],"changed_sample":changes[:100],
            "first_inventory_sha256":sha(canonical(ar)),"second_inventory_sha256":sha(canonical(br))}
def inspect_archive(path,positions,expected):
    from rebuild_candidate_images import archive_config
    cfg=archive_config(path)
    require(all(cfg[k]==expected[k] for k in cfg),"saved image config drift")
    result={}
    with tarfile.open(path,"r:*") as outer:
        manifest=json.load(outer.extractfile("manifest.json"))[0]
        for pos in positions:
            if pos>len(manifest["Layers"]):continue
            with outer.extractfile(manifest["Layers"][pos-1]) as data:
                prefix=data.read(2);data.seek(0)
                if prefix==b"\x1f\x8b":
                    with gzip.GzipFile(fileobj=data) as decoded:result[pos]=inventory(decoded)
                else:result[pos]=inventory(data)
    return result
def observe(first,second,positions):
    if not positions:return {"status":"PASS_SCOPE","layers":[],"raw_content_retained":False}
    with tempfile.TemporaryDirectory(prefix="agcko-layer-") as tmp:
        results=[]
        for i,obj in enumerate((first,second)):
            path=Path(tmp)/f"{i}.tar"
            run("docker","image","save","--platform","linux/amd64","-o",str(path),obj["local_image_id"])
            results.append(inspect_archive(path,positions,obj));path.unlink()
    layers=[{"position":pos,**compare(results[0].get(pos,({},[])),results[1].get(pos,({},[])))} for pos in positions]
    return {"status":"PASS_SCOPE","layers":layers,"raw_content_retained":False}
def validate(report,positions):
    require(report["status"]=="PASS_SCOPE" and report["raw_content_retained"] is False and [x["position"] for x in report["layers"]]==positions,"layer diagnostic identity")
    for x in report["layers"]:
        for k in ("first_entries","second_entries","added_count","removed_count","changed_count","content_changed_count","metadata_only_count"):
            require(type(x[k]) is int and x[k]>=0,"layer counts")
        require(x["first_entries"]-x["removed_count"]==x["second_entries"]-x["added_count"] and x["changed_count"]==x["content_changed_count"]+x["metadata_only_count"],"layer totals")
    return report
