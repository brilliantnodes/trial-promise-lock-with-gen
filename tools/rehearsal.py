"""Builds the rehearsal contract: exactly contracts/trial_promise_lock.py plus one method, rehearse_copy.

Real trials rarely change within a few days, so the live tests could not show a change. rehearse_copy reads the real
record, puts the caller's edits into the copy and marks it "rehearsal": true. compare, ask_model and judge are then the
same code as in the real contract, reading the real register. The real contract does not have this method."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARK = "    @gl.public.write\n    def compare(self"
METHOD = '''    @gl.public.write
    def rehearse_copy(self, trial: str, person: str, edits: str) -> dict:
        t = self._trial(trial)
        if not is_address(person) or person.lower() == self._me():
            raise gl.vm.UserError("C_PERSON: name another account")
        e = json.loads(edits)
        if type(e) is not dict or any(k not in ("measurements", "finish_date", "finish_type", "participants", "status") for k in e):
            raise gl.vm.UserError("C_EDITS: unknown edit")
        for m in e.get("measurements", []):
            m.update({k: " ".join(m[k].split()) for k in ("name", "time", "details")})
        now = self._now()
        r = agreed_reading(t, True)
        r.update(e)
        r.update({"person": person.lower(), "open_plan": open_plan(r), "rehearsal": True})
        return self._keep(self.copies, "copy", t, now, r)

'''


def source() -> str:
    s = (ROOT / "contracts" / "trial_promise_lock.py").read_text()
    assert s.count(MARK) == 1
    return s.replace(MARK, METHOD + MARK)
