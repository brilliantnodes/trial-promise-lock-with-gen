"""Shared helpers. The register's answer and the model's answer are mocked: no network and no Studio."""
import copy
import gzip
import json
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = str(ROOT / "contracts" / "trial_promise_lock.py")
T = "NCT07762443"
NOBODY = "0x" + "77" * 20


def fixture_file(name):
    return json.loads(gzip.decompress((ROOT / "fixtures" / name).read_bytes()))


def engine():
    src = Path(CONTRACT).read_text()
    ns = {}
    exec(compile(src[src.index("# ==== engine: begin"):src.index("# ==== engine: end")], "engine", "exec"), ns)
    return types.SimpleNamespace(**ns)


E = engine()


def rec(finish=("2027-12-30", "ESTIMATED"), status="RECRUITING", outcomes=(("Pain score", "Week 12", "On a scale"),),
        count=(24, "ESTIMATED"), sent=None, public=None, events=None, delay=None, number=T, kind="INTERVENTIONAL"):
    """A record in the register's own form."""
    st = {"overallStatus": status, "lastUpdatePostDateStruct": {"date": "2026-10-20"}}
    if finish:
        st["primaryCompletionDateStruct"] = {"date": finish[0], **({"type": finish[1]} if finish[1] else {})}
    if sent:
        st["resultsFirstSubmitDate"] = sent
        st["resultsFirstPostDateStruct"] = {"date": public or sent}
    if delay:
        st["dispFirstSubmitDate"] = delay
    design = {"studyType": kind}
    if count:
        design["enrollmentInfo"] = {"count": count[0], **({"type": count[1]} if count[1] else {})}
    out = {"protocolSection": {"identificationModule": {"nctId": number, "briefTitle": "A trial"}, "statusModule": st,
                               "designModule": design}, "hasResults": bool(sent)}
    if outcomes:
        out["protocolSection"]["outcomesModule"] = {"primaryOutcomes": [
            {k: v for k, v in zip(("measure", "timeFrame", "description"), o) if v} for o in outcomes]}
    if events:
        out["annotationSection"] = {"annotationModule": {"unpostedAnnotation": {"unpostedResponsibleParty": "Someone", "unpostedEvents": [
            {"type": t, "date": d} for t, d in events]}}}
    return out


def read(r, trial=T):
    return E.reading_of(200, r if isinstance(r, str) else json.dumps(r), trial)


def day(s):
    return E.first_last(s)[0]


def addr(a):
    return a if isinstance(a, str) else "0x" + bytes(a).hex()


class Lock:
    def __init__(self, vm, c, alice, bob, eve):
        self.vm, self.c, self.alice, self.bob, self.eve = vm, c, alice, bob, eve

    def show(self, r, model='{"answer": "SAME"}', status=200):
        self.vm.clear_mocks()
        if r is not None:
            self.vm.mock_web(r"^https://clinicaltrials\.gov/api/v2/studies/NCT\d{8}\?fields=[A-Za-z,]+&markupFormat=legacy$",
                             {"status": status, "body": r if isinstance(r, str) else json.dumps(r)})
        self.vm.mock_llm(r"(?s).*", model)

    def freeze(self, r=None, person=None, who=None, trial=T):
        self.show(r or rec())
        self.vm.sender = who or self.alice
        return self.c.freeze(trial, person or addr(self.bob))

    def compare(self, r, n=1, at=None):
        if at:
            self.vm.warp(at)
        self.show(r)
        self.vm.sender = self.eve
        return self.c.compare(n)


@pytest.fixture
def lock(direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie):
    direct_vm.warp("2026-12-23T08:00:00.000000Z")
    direct_vm.sender = direct_alice
    return Lock(direct_vm, direct_deploy(CONTRACT), direct_alice, direct_bob, direct_charlie)


def refused(fn, code):
    with pytest.raises(Exception) as e:
        fn()
    assert code in str(e.value), str(e.value)


__all__ = ["CONTRACT", "E", "Lock", "NOBODY", "ROOT", "T", "addr", "copy", "day", "fixture_file", "json", "lock", "pytest", "read", "rec", "refused"]
