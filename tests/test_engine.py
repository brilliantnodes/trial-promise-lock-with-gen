import calendar
from datetime import date, timedelta

from .common import *  # noqa

EPOCH = date(1970, 1, 1)


def dn(d):
    return (d - EPOCH).days


def test_dates_against_the_standard_library():
    d = date(1999, 12, 25)
    while d < date(2032, 3, 5):
        n = E.days_from_civil(d.year, d.month, d.day)
        assert n == dn(d) and E.iso_seconds(n * 86400 + 3661) == d.isoformat() + "T01:01:01Z"
        assert E.first_last(d.isoformat()) == (n, n)
        due = date(d.year + 1, d.month, min(d.day, calendar.monthrange(d.year + 1, d.month)[1]))
        assert E.civil(n) == (d.year, d.month, d.day) and E.twelve_months_after(n) == dn(due)
        d += timedelta(days=1)
    # a month on its own covers exactly what its days cover
    for y in range(2019, 2030):
        for m in range(1, 13):
            days = [f"{y}-{m:02d}-{x:02d}" for x in range(1, calendar.monthrange(y, m)[1] + 1)]
            assert E.first_last(f"{y}-{m:02d}") == (dn(date.fromisoformat(days[0])), dn(date.fromisoformat(days[-1])))


@pytest.mark.parametrize("s", ["", "2026", "2026-1", "2026-13", "2026-00", "2026-02-30", "2026-2-03", "2026-02-3", "2026/02/03", "20260203",
                               "2026-02-0a", "２０２６-02", "2026-02-", "-026-02-03", "2026-02-03 ", "2026-0-030", None, 2026, True, "1899-01"])
def test_not_a_register_date(s):
    assert E.date_parts(s) is None


CLOCK = [  # finish, sent, today, answer
    (("2024-03-15", "ACTUAL"), "2025-03-15", "2026-12-23", "SENT_WITHIN_12_MONTHS"),
    (("2024-03-15", "ACTUAL"), "2025-03-16", "2026-12-23", "SENT_LATER"),
    (("2024-02-29", "ACTUAL"), "2025-02-28", "2026-12-23", "SENT_WITHIN_12_MONTHS"),
    (("2024-02-29", "ACTUAL"), "2025-03-01", "2026-12-23", "SENT_LATER"),
    (("2023-02-28", "ACTUAL"), "2024-02-29", "2026-12-23", "SENT_LATER"),
    (("2023-02", "ACTUAL"), "2024-02-29", "2026-12-23", "SENT_LATER"),
    (("2023-02", "ACTUAL"), "2024-02-28", "2026-12-23", "DATE_TOO_ROUGH"),
    (("2024-03", "ACTUAL"), "2025-03-01", "2026-12-23", "SENT_WITHIN_12_MONTHS"),
    (("2024-03", "ACTUAL"), "2025-03-02", "2026-12-23", "DATE_TOO_ROUGH"),
    (("2024-03", "ACTUAL"), "2025-03-31", "2026-12-23", "DATE_TOO_ROUGH"),
    (("2024-03", "ACTUAL"), "2025-04-01", "2026-12-23", "SENT_LATER"),
    (("2024-03-15", "ACTUAL"), "2024-03-15", "2026-12-23", "SENT_WITHIN_12_MONTHS"),
    (("2024-03-15", "ACTUAL"), "2024-03-14", "2026-12-23", "DATES_DO_NOT_FIT"),
    (("2024-03", "ACTUAL"), "2024-02-29", "2026-12-23", "DATES_DO_NOT_FIT"),
    (("2024-03", "ACTUAL"), "2024-03-10", "2026-12-23", "DATE_TOO_ROUGH"),  # attack 1, F1: it may have finished on the 11th
    (("2024-03", "ACTUAL"), "2024-03-31", "2026-12-23", "SENT_WITHIN_12_MONTHS"),
    (("2026-12", "ACTUAL"), None, "2026-12-23", "DATE_TOO_ROUGH"),
    (("2026-12", "ACTUAL"), None, "2026-12-31", "12_MONTHS_NOT_OVER"),
    (("2027-01", "ACTUAL"), None, "2026-12-31", "FINISH_DATE_NOT_SETTLED"),
    (("2025-12-23", "ACTUAL"), None, "2026-12-23", "12_MONTHS_NOT_OVER"),
    (("2025-12-22", "ACTUAL"), None, "2026-12-23", "NO_RESULTS_SHOWN"),
    (("2025-12", "ACTUAL"), None, "2026-12-01", "12_MONTHS_NOT_OVER"),
    (("2025-12", "ACTUAL"), None, "2026-12-23", "DATE_TOO_ROUGH"),
    (("2025-12", "ACTUAL"), None, "2027-01-01", "NO_RESULTS_SHOWN"),
    (("2026-12-24", "ACTUAL"), None, "2026-12-23", "FINISH_DATE_NOT_SETTLED"),
    (("2020-01-01", "ESTIMATED"), None, "2026-12-23", "FINISH_DATE_NOT_SETTLED"),
    (("2020-01-01", ""), "2020-06-01", "2026-12-23", "FINISH_DATE_NOT_SETTLED"),
    (None, "2020-06-01", "2026-12-23", "FINISH_DATE_NOT_SETTLED"),
]


@pytest.mark.parametrize("finish,sent,today,want", CLOCK)
def test_clock(finish, sent, today, want):
    r = read(rec(finish=finish, sent=sent, status="COMPLETED"))
    assert r["problem"] == "" and E.clock_of(r, day(today)) == want


def test_clock_other_answers():
    old = ("2020-01-01", "ACTUAL")
    s = json.loads(json.dumps(rec(finish=old, events=[("RELEASE", "2021-01-01"), ("UNRELEASE", "2021-01-02")])))
    ev = s["annotationSection"]["annotationModule"]["unpostedAnnotation"]["unpostedEvents"][1]
    del ev["date"]
    assert read(s)["problem"] == "R_LAYOUT"
    ev["dateUnknown"] = True
    assert read(s)["sent_not_public"] == ["RELEASE 2021-01-01", "UNRELEASE date unknown"]
    for ev in ([("RELEASE", "2021-01-01")], [("RELEASE", "2021-01-01"), ("RESET", "2021-02-01")], [("RELEASE", "2021-01-01"), ("UNRELEASE", "2021-01-02")]):
        assert E.clock_of(read(rec(finish=old, events=ev)), day("2026-12-23")) == "SENT_NOT_PUBLIC"
    for sent in (None, "2020-06-01"):
        assert E.clock_of(read(rec(finish=old, status="WITHDRAWN", sent=sent)), day("2026-12-23")) == "TRIAL_WITHDRAWN"


def broken(path, value="__del__"):
    r = copy.deepcopy(rec(sent="2025-01-01", events=[("RELEASE", "2024-01-01")]))
    x = r
    for k in path[:-1]:
        x = x[k]
    if value == "__del__":
        del x[path[-1]]
    else:
        x[path[-1]] = value
    return r


P = "protocolSection"
BROKEN = [((P,),), ((P, "identificationModule"),), ((P, "identificationModule", "nctId"),), ((P, "identificationModule", "briefTitle"),),
          ((P, "statusModule"),), ((P, "statusModule", "overallStatus"), "FINISHED"), ((P, "statusModule", "lastUpdatePostDateStruct"),),
          ((P, "statusModule", "resultsFirstSubmitDate"),), ((P, "statusModule", "resultsFirstPostDateStruct"),),
          ((P, "statusModule", "resultsFirstSubmitDate"), "2025-01"), ((P, "statusModule", "primaryCompletionDateStruct", "date"), "soon"),
          ((P, "statusModule", "primaryCompletionDateStruct", "date"),), ((P, "statusModule", "primaryCompletionDateStruct", "type"), "PLANNED"),
          ((P, "designModule"),), ((P, "designModule", "studyType"), "OTHER"), ((P, "designModule", "enrollmentInfo", "count"), "24"),
          ((P, "designModule", "enrollmentInfo", "count"), True), ((P, "designModule", "enrollmentInfo", "count"), -1),
          ((P, "designModule", "enrollmentInfo", "count"), 24.0), ((P, "outcomesModule", "primaryOutcomes"), {}),
          ((P, "outcomesModule", "primaryOutcomes", 0), "Pain"), ((P, "outcomesModule", "primaryOutcomes", 0, "measure"),),
          ((P, "outcomesModule", "primaryOutcomes", 0, "timeFrame"), 12), (("hasResults",),), (("hasResults",), False), (("hasResults",), "true"),
          (("annotationSection", "annotationModule", "unpostedAnnotation", "unpostedEvents"), []),
          (("annotationSection", "annotationModule", "unpostedAnnotation", "unpostedEvents"), [{"type": "RESET", "date": "2024-01-01"}]),
          (("annotationSection", "annotationModule", "unpostedAnnotation", "unpostedEvents"), [{"type": "NEW", "date": "2024-01-01"}])]


@pytest.mark.parametrize("change", BROKEN)
def test_a_record_out_of_form_stores_nothing(change):
    assert read(rec(sent="2025-01-01", events=[("RELEASE", "2024-01-01")]))["problem"] == ""
    assert read(broken(*change)) == {"problem": "R_LAYOUT"}


def test_pages_that_are_not_a_record():
    for status, text, want in ((404, f"NCT number {T} not found", "R_NOT_FOUND"), (404, "Not found", "R_FETCH"), (404, "NCT number NCT00000001 not found", "R_FETCH"),
                               (200, "", "R_LAYOUT"), (200, "Checking your browser before accessing clinicaltrials.gov ...", "R_LAYOUT"), (200, "[]", "R_LAYOUT"),
                               (200, "{}", "R_LAYOUT"), (503, json.dumps(rec()), "R_FETCH"), (400, "Parameter `nctId` has incorrect format", "R_REFUSED"), (0, "", "R_FETCH"), (200, " " * 1000001, "R_TOO_LONG")):
        assert E.reading_of(status, text, T) == {"problem": want}
    assert read(rec(number="NCT00585533")) == {"problem": "R_OTHER_NUMBER NCT00585533"}
    assert read(rec(kind="EXPANDED_ACCESS", status="AVAILABLE")) == {"problem": "R_NOT_A_TRIAL"}
    assert read(rec(status="WITHHELD")) == {"problem": "R_WITHHELD"}
    assert read(rec(outcomes=[("x" * 700, "", "")] * 100)) == {"problem": "R_TOO_LONG"}
    assert read(rec(outcomes=[("x", "", "")] * 101)) == {"problem": "R_TOO_LONG"}
    assert read(rec(outcomes=[("µ" * 599, "", "")] * 100 + []))["problem"] == ""  # characters are counted, not bytes
    for p in E.READ_PROBLEMS:
        assert E.problem_words(p).startswith(p + ": ")


def test_compare_dates_and_counts():
    for a, b, want in (("2027-12-30", "2027-12-30", "SAME"), ("2027-12", "2028-01", "LATER"), ("2027-12-30", "2027-12-31", "LATER"),
                       ("2027-12-30", "2027-11", "EARLIER"), ("2027-12", "2027-12-15", "SAME_MONTH_OTHER_FORM"), ("2027-12-15", "2027-12", "SAME_MONTH_OTHER_FORM"),
                       ("2027-12-31", "2028-01", "LATER"), ("2028-01-01", "2027-12", "EARLIER"), ("", "2027-12", "ADDED"), ("2027-12", "", "REMOVED"), ("", "", "SAME")):
        assert E.compare_dates(a, b) == want, (a, b)
    for a, b, want in ((24, 24, "SAME"), (24, 25, "MORE"), (24, 0, "FEWER"), (-1, 0, "ADDED"), (0, -1, "REMOVED"), (-1, -1, "SAME")):
        assert E.compare_counts(a, b) == want


A, B = ("Pain", "Week 12", "Scale 0 to 10"), ("Sleep", "Week 4", "Hours")


@pytest.mark.parametrize("new,gone,came", [
    ([A, B], 0, 0), ([B, A], 0, 0), ([("  Pain ", "Week\n12", "Scale 0  to 10"), B], -1, -1), ([B, ("Pain", "Week 12", "Scale 0 to\u00a010")], -1, -1),  # spaces only
    ([("Pain", "Week1 2", A[2]), B], 1, 1), ([("Pain", "Week 12", "Scale 0 to \\10"), B], 1, 1), ([("  Pain", "Week 12", A[2])], 2, 1),
    ([A], 1, 0), ([A, B, B], 0, 1), ([A, B, ("Weight", "", "")], 0, 1), ([], 2, 0),
    ([("Pain", "Week 4", A[2]), ("Sleep", "Week 12", B[2])], 2, 2),  # the times swapped places
    ([("pain", "Week 12", A[2]), B], 1, 1), ([("Pain", "Week 12", ""), B], 1, 1), ([("Pain", "Week 24", A[2]), B], 1, 1)])
def test_measurements(new, gone, came):
    d = E.differences(read(rec(outcomes=[A, B])), read(rec(outcomes=new)))
    assert (len(d["measurements_only_in_copy"]), len(d["measurements_only_now"])) == (abs(gone), abs(came))
    assert d["measurements"] == ("CHANGED" if gone > 0 or came > 0 else "SPACES_ONLY" if gone else "SAME")


def test_answers():
    for raw, want in (({"answer": "SAME"}, "SAME"), ('```json\n{"answer": "different"}\n```', "DIFFERENT"), ({"answer": "UNCLEAR"}, "UNCLEAR"), ("SAME", ""), ({"answer": "YES"}, ""),
                      ({"answer": True}, ""), (None, ""), ("{", ""), ([], "")):
        assert E.parse_answer(raw) == want


def other_clock(s, today):
    """The clock written a second way, from the README's words: the standard library, one day at a time."""
    m = s["protocolSection"]["statusModule"]
    f, sent = m.get("primaryCompletionDateStruct", {}), m.get("resultsFirstSubmitDate")
    if m["overallStatus"] == "WITHDRAWN":
        return "TRIAL_WITHDRAWN"
    if f.get("type") != "ACTUAL":
        return "FINISH_DATE_NOT_SETTLED"
    y, mo = int(f["date"][:4]), int(f["date"][5:7])
    days = [date.fromisoformat(f["date"])] if len(f["date"]) == 10 else [date(y, mo, i) for i in range(1, calendar.monthrange(y, mo)[1] + 1)]

    def one(d):
        if d > today:
            return "FINISH_DATE_NOT_SETTLED"
        end = date.fromisoformat(sent) if sent else today
        if sent and end < d:
            return "DATES_DO_NOT_FIT"
        if not sent and s.get("annotationSection"):
            return "SENT_NOT_PUBLIC"
        late = end.year > d.year + 1 or (end.year == d.year + 1 and (end.month, end.day) > ((2, 28) if (d.month, d.day) == (2, 29) and not calendar.isleap(end.year) else (d.month, d.day)))
        return ("SENT_LATER" if late else "SENT_WITHIN_12_MONTHS") if sent else ("NO_RESULTS_SHOWN" if late else "12_MONTHS_NOT_OVER")

    got = {one(d) for d in days}
    return got.pop() if len(got) == 1 else "DATE_TOO_ROUGH"


def test_every_saved_real_record():
    """More than a thousand records as the register gave them on 22 December 2026."""
    seen, problems, trials = {}, {}, set()
    for name in ("real-records", "real-clock-records", "real-plain-records"):
        for n, s in fixture_file(name + "-2026-12-22.json.gz").items():
            s["protocolSection"]["identificationModule"].setdefault("briefTitle", "(not asked for in this saved read)")
            s["protocolSection"].setdefault("designModule", {"studyType": "INTERVENTIONAL"})
            r = read(s, n)
            trials.add(n)
            if r["problem"]:
                problems[n] = r["problem"].split()[0]
                continue
            st, own = s["protocolSection"], s["protocolSection"].get("outcomesModule", {}).get("primaryOutcomes", [])
            assert r["title"] == st["identificationModule"]["briefTitle"]
            assert r["measurements"] == [{"name": o["measure"], "time": o.get("timeFrame", ""), "details": o.get("description", "")} for o in own], n
            got = E.clock_of(r, dn(date(2026, 12, 22)))
            assert got == other_clock(s, date(2026, 12, 22)), n
            short = {k: v for k, v in r.items() if k not in ("participants", "participants_type", "measurements")}
            assert E.reading_of(200, json.dumps(s), n, False) == short  # the clock reads the same facts without the plan
            seen[got] = seen.get(got, 0) + 1
            assert E.differences(r, r)["measurements"] == "SAME"
    print(len(trials), seen, {v: list(problems.values()).count(v) for v in problems.values()})
    assert set(problems.values()) <= {"R_NOT_A_TRIAL", "R_WITHHELD", "R_OTHER_NUMBER"}, {k: v for k, v in problems.items() if v == "R_LAYOUT"}
    assert set(seen) == set(E.CLOCKS)


def test_the_readme_claim_about_250_trials():
    d = fixture_file("plan-and-posted-results-2026-12-22.json.gz")
    tidy = lambda rows: sorted(json.dumps([" ".join((x or "").split()) for x in r]) for r in rows)  # noqa: E731
    assert len(d) == 250 and all(tidy(x["registered"]) == tidy(x["posted"]) for x in d.values())


def test_open_plan():
    for finish, status, want in ((("2027-01", "ESTIMATED"), "RECRUITING", True), (None, "RECRUITING", True), (("2011-05", ""), "SUSPENDED", False),
                                 (("2026-01", "ACTUAL"), "RECRUITING", False), (("2027-01", "ESTIMATED"), "TERMINATED", False), (("2027-01", "ESTIMATED"), "UNKNOWN", True)):
        assert E.open_plan(read(rec(finish=finish, status=status))) is want


def test_texts_are_stored_untouched():
    """All three attacks found a fault in tidying the register's text. Nothing is tidied any more."""
    odd = ("  Balance \\[ABBS] Score) ", "Week\r\n12  ", "* \\< 25mm\n* a\\\\b &gt; \u00a0c https://x.org/" + "a" * 200)
    m = read(rec(outcomes=[odd]))["measurements"][0]
    assert (m["name"], m["time"], m["details"]) == odd
    assert read(rec(outcomes=[(" \n ", "", "")])) == {"problem": "R_LAYOUT"}
    for n, d in fixture_file("same-texts-in-both-forms-2026-12-22.json.gz").items():
        for i, (plain, markdown) in enumerate(zip(d["plain"], d["markdown"], strict=True)):
            assert E._text({"x": markdown}, "x") == markdown
            if i % 3 or i == 0:  # title, name and time are the same in both of the service's forms; only details are Markdown
                assert plain.split() == markdown.split(), n


def test_title():
    a, b = read(rec()), read(rec())
    for title, want in (("A trial", "SAME"), ("A  trial\n", "SPACES_ONLY"), ("Atrial", "CHANGED"), ("a trial", "CHANGED")):
        assert E.differences(a, {**b, "title": title})["title"] == want


def test_one_suggestion_whatever_the_order():
    a, b, c = ({"name": x, "time": "", "details": ""} for x in "abc")
    assert E.pair_key([a, b], [c]) == E.pair_key([b, a], [c]) != E.pair_key([c], [a, b])
    assert E.pair_key([a, a], [c]) != E.pair_key([a], [c])
    assert E.pair_key([{**a, "name": " a\n"}], [c]) == E.pair_key([a], [c])
