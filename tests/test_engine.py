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
        assert E.twelve_months_after(d.isoformat()) == (dn(due), dn(due))
        d += timedelta(days=1)
    # a month on its own covers exactly what its days cover
    for y in range(2019, 2030):
        for m in range(1, 13):
            days = [f"{y}-{m:02d}-{x:02d}" for x in range(1, calendar.monthrange(y, m)[1] + 1)]
            assert E.first_last(f"{y}-{m:02d}") == (dn(date.fromisoformat(days[0])), dn(date.fromisoformat(days[-1])))
            dues = [E.twelve_months_after(x)[0] for x in days]
            assert E.twelve_months_after(f"{y}-{m:02d}") == (min(dues), max(dues))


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
    (("2024-03", "ACTUAL"), "2024-03-10", "2026-12-23", "SENT_WITHIN_12_MONTHS"),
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
                               (200, "{}", "R_LAYOUT"), (503, json.dumps(rec()), "R_FETCH"), (0, "", "R_FETCH"), (200, " " * 1000001, "R_TOO_LONG")):
        assert E.reading_of(status, text, T) == {"problem": want}
    assert read(rec(number="NCT00585533")) == {"problem": "R_OTHER_NUMBER NCT00585533"}
    assert read(rec(kind="EXPANDED_ACCESS", status="AVAILABLE")) == {"problem": "R_NOT_A_TRIAL"}
    assert read(rec(status="WITHHELD")) == {"problem": "R_WITHHELD"}
    assert read(rec(outcomes=[("x" * 700, "", "")] * 100)) == {"problem": "R_TOO_LONG"}
    assert read(rec(outcomes=[("x", "", "")] * 101)) == {"problem": "R_TOO_LONG"}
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
    ([A, B], 0, 0), ([B, A], 0, 0), ([("  Pain ", "Week\n12", "Scale 0  to 10"), B], 0, 0),
    ([A], 1, 0), ([A, B, B], 0, 1), ([A, B, ("Weight", "", "")], 0, 1), ([], 2, 0),
    ([("Pain", "Week 4", A[2]), ("Sleep", "Week 12", B[2])], 2, 2),  # the times swapped places
    ([("pain", "Week 12", A[2]), B], 1, 1), ([("Pain", "Week 12", ""), B], 1, 1), ([("Pain", "Week 24", A[2]), B], 1, 1)])
def test_measurements(new, gone, came):
    d = E.differences(read(rec(outcomes=[A, B])), read(rec(outcomes=new)))
    assert (len(d["measurements_only_in_copy"]), len(d["measurements_only_now"])) == (gone, came)
    assert d["measurements"] == ("CHANGED" if gone or came else "SAME")


def test_answers():
    for raw, want in (({"answer": "SAME"}, "SAME"), ('```json\n{"answer": "different"}\n```', "DIFFERENT"), ("SAME", "UNCLEAR"), ({"answer": "YES"}, "UNCLEAR"),
                      ({"answer": True}, "UNCLEAR"), (None, "UNCLEAR"), ("{", "UNCLEAR"), ([], "UNCLEAR")):
        assert E.parse_answer(raw) == want


def other_clock(s, today):
    """The clock written a second way: try every day the finish date can mean, with the standard library."""
    m = s["protocolSection"]["statusModule"]
    f, sent = m.get("primaryCompletionDateStruct", {}), m.get("resultsFirstSubmitDate")
    if m["overallStatus"] == "WITHDRAWN":
        return "TRIAL_WITHDRAWN"
    if f.get("type") != "ACTUAL":
        return "FINISH_DATE_NOT_SETTLED"
    y, mo = int(f["date"][:4]), int(f["date"][5:7])
    days = [date.fromisoformat(f["date"])] if len(f["date"]) == 10 else [date(y, mo, i) for i in range(1, calendar.monthrange(y, mo)[1] + 1)]
    if days[0] > today:
        return "FINISH_DATE_NOT_SETTLED"
    end = date.fromisoformat(sent) if sent else today
    if sent and end < days[0]:
        return "DATES_DO_NOT_FIT"
    if not sent and s.get("annotationSection"):
        return "SENT_NOT_PUBLIC"
    late = {(end.year - d.year, end.month - d.month, end.day - d.day) > (1, 0, 0) and
            not (end.year == d.year + 1 and (end.month, end.day) <= (d.month, d.day)) for d in days}
    if len(late) == 2:
        return "DATE_TOO_ROUGH"
    return {(True, True): "SENT_LATER", (True, False): "SENT_WITHIN_12_MONTHS", (False, True): "NO_RESULTS_SHOWN",
            (False, False): "12_MONTHS_NOT_OVER"}[bool(sent), late.pop()]


def test_every_saved_real_record():
    """More than a thousand records exactly as the register gave them on 22 December 2026."""
    seen, problems = {}, {}
    for name in ("real-records-2026-12-22.json.gz", "real-clock-records-2026-12-22.json.gz"):
        for n, s in fixture_file(name).items():
            s["protocolSection"]["identificationModule"].setdefault("briefTitle", "(not asked for in this saved read)")
            s["protocolSection"].setdefault("designModule", {"studyType": "INTERVENTIONAL"})
            r = read(s, n)
            if r["problem"]:
                problems[n] = r["problem"].split()[0]
                continue
            got = E.clock_of(r, dn(date(2026, 12, 22)))
            assert got == other_clock(s, date(2026, 12, 22)), n
            seen[got] = seen.get(got, 0) + 1
            assert E.differences(r, r)["measurements"] == "SAME"
    print(seen, {v: list(problems.values()).count(v) for v in problems.values()})
    assert sum(seen.values()) > 1000 and set(problems.values()) <= {"R_NOT_A_TRIAL", "R_WITHHELD", "R_OTHER_NUMBER"}, {k: v for k, v in problems.items() if v == "R_LAYOUT"}
    assert set(seen) == set(E.CLOCKS)
