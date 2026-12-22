"""Deploys the real and the rehearsal contract to Studio with fresh throwaway accounts and runs the easy cases once.
Each transaction is sent once (rate-limit refusals excepted), with no leader rotation. Keys stay outside this folder.
usage: LIVE_KEY_DIR=... python tools/smoke.py <tag>"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import rehearsal  # noqa: E402
import studio  # noqa: E402
from studio import ACCTS, _backoff, _fees, log, result, wait  # noqa: E402


def send(role, addr, fn, args):
    c, a = ACCTS[role]
    fees = _backoff(lambda: _fees(c, a, addr, fn, args, 0), "fee estimate")
    tx = _backoff(lambda: c.write_contract(address=addr, function_name=fn, args=args, fees=fees, consensus_max_rotations=0), fn)
    return tx, result(wait(c, tx))


def deploy(role, code):
    c, a = ACCTS[role]
    tx = _backoff(lambda: c.deploy_contract(code=code, args=[], fees=_fees(c, a), consensus_max_rotations=0), "deploy")
    r = wait(c, tx)
    addr = (r.get("data") or {}).get("contract_address") or r.get("to_address") or r.get("recipient")
    res = result(r)
    log(f"deployed {addr} {res['status']} {res['execution']} {str(res['result'])[:300]}")
    assert res["execution"] == "SUCCESS"
    return tx, addr


def main():
    tag = sys.argv[1]
    acc = studio.make_accounts(f"tpl-{tag}", ["owner", "person"], fund=100)
    P = acc["person"]
    out = {"tag": tag, "accounts": acc, "started": studio.utc(), "cases": []}
    out["deploy_tx"], real = deploy("owner", (ROOT / "contracts" / "trial_promise_lock.py").read_text())
    out["rehearsal_deploy_tx"], reh = deploy("owner", rehearsal.source())
    out.update(contract=real, rehearsal_contract=reh)
    plan = [
        (real, "owner", "freeze", ["NCT07762443", P], {"open_plan": True, "participants": 24}),
        (real, "owner", "compare", [1], {"measurements": "SAME", "finish_date": "SAME", "participants": "SAME", "status": "SAME"}),
        (real, "owner", "freeze", ["NCT04280705", P], "C_RESULTS_PUBLIC"),
        (real, "owner", "freeze", ["NCT07146477", P], {"open_plan": True}),  # a long web address that must stay whole
        (real, "owner", "freeze", ["NCT07230015", P], {}),  # names with a backslash of the register's own
        (real, "owner", "results_clock", ["NCT04280705"], {"clock_answer": "SENT_WITHIN_12_MONTHS"}),
        (real, "owner", "results_clock", ["NCT02879578"], {"clock_answer": "SENT_LATER"}),
        (real, "owner", "results_clock", ["NCT06282614"], {"clock_answer": "SENT_NOT_PUBLIC"}),
        (real, "owner", "results_clock", ["NCT03028714"], {"clock_answer": "NO_RESULTS_SHOWN"}),
        (real, "owner", "results_clock", ["NCT05045404"], {"clock_answer": "TRIAL_WITHDRAWN"}),
        (real, "owner", "results_clock", ["NCT00204724"], "R_OTHER_NUMBER"),
        (real, "owner", "results_clock", ["NCT09999999"], "R_NOT_FOUND"),
        (reh, "owner", "rehearse_copy", ["NCT07246421", P, json.dumps({"finish_date": "2026-07-31", "participants": 60, "measurements": [
            {"name": "Change in liver fat", "time": "24 weeks", "details": "Measured by MRI"}]})], {"rehearsal": True}),
        (reh, "owner", "compare", [1], {"measurements": "CHANGED", "finish_date": "LATER", "participants": "FEWER", "suggestion": "NOT_ASKED"}),
        (reh, "owner", "ask_model", [1], {"suggestion": "DIFFERENT"}),
        (reh, "owner", "judge", [1, "REAL_CHANGE", "not the named person"], "C_NOT_THE_PERSON"),
        (reh, "person", "judge", [1, "REAL_CHANGE", "another measurement"], {"judgement": "REAL_CHANGE"}),
    ]
    for addr, role, fn, args, want in plan:
        try:
            tx, r = send(role, addr, fn, args)
        except Exception as e:
            tx, r = None, {"status": "SEND_ERROR", "result": str(e)[:300], "votes": {}}
        got = r["result"]
        ok = want in str(got) if isinstance(want, str) else isinstance(got, dict) and all(got.get(k) == v for k, v in want.items())
        ok = ok and r["status"] == "ACCEPTED"
        out["cases"].append({"contract": "real" if addr == real else "rehearsal", "fn": fn, "args": args, "want": want, "ok": ok, "tx": tx, "at": studio.utc(), **r})
        (ROOT / "runs" / f"smoke-{tag}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        log(f"{'ok ' if ok else 'BAD'} {fn} {str(args)[:40]} {r['status']} {sorted(r['votes'].values())} {'' if ok else str(got)[:400]}")
    log(f"{sum(c['ok'] for c in out['cases'])} of {len(out['cases'])} as expected")


if __name__ == "__main__":
    main()
