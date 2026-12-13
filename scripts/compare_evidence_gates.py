"""No text-based waivers. Both verifier processes must pass."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

def compare(codes):
    names=("master","secondary")
    if set(codes)!=set(names): raise ValueError("gate population")
    findings=[{"gate":n,"code":codes[n],"classification":"GATE_NOT_PASS"} for n in names
              if type(codes[n]) is not int or codes[n]!=0]
    return {"status":"FAIL" if findings else "PASS_SCOPE","gate_exit_codes":codes,
            "findings":findings,"program_status":"HOLD","promotion_authorized":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("sources","verify","output"): p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--f02-output",type=Path)
    a=p.parse_args()
    codes={}
    for gate,script in (("master","master_execution_evidence.py"),("secondary","verify_secondary_evidence.py")):
        try:
            codes[gate]=subprocess.run([sys.executable,str(Path(__file__).with_name(script)),
                "--sources",str(a.sources),"--verify",str(a.verify)],timeout=360,check=False).returncode
        except (OSError,subprocess.SubprocessError): codes[gate]=None
    result=compare(codes)
    with a.output.open("x") as out: json.dump(result,out,indent=2);out.write("\n")
    if a.f02_output:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
        from check_container_acceptance_projection import assess
        master=json.loads(a.verify.read_bytes()) if result["status"]=="PASS_SCOPE" else None
        f02=assess(master,result)
        with a.f02_output.open("x") as out:json.dump(f02,out,indent=2);out.write("\n")
    print(json.dumps(result,sort_keys=True))
    if result["status"]!="PASS_SCOPE": raise SystemExit(1)
if __name__=="__main__": main()
