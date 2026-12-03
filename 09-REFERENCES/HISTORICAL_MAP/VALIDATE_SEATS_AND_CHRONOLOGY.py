#!/usr/bin/env python3
import json,pathlib
p=pathlib.Path(__file__).resolve().parent
def load(x):return json.loads((p/x).read_text())
sources={x["sourceId"] for x in load("SOURCES.json")["sources"]}
seats=load("CORE_SEATS_RESEARCH_CANDIDATES.json")
assert len(seats["records"])==3
assert seats["seasonStartYear"] is None and seats["seasonEndYear"] is None
assert seats["sharedDefaults"]["mapAdmission"]=="SOURCE_CARD_ONLY"
for row in seats["records"]:
 assert row["sourceIds"] and set(row["sourceIds"])<=sources
 assert row["modernAreaIsGeometry"] is False
 assert row["candidateId"] and row["historicalSeatName"]
events=load("NAME_EVENTS.json")["events"]
ids={e["eventId"] for e in events}
assert len(ids)==len(events)
for id,year in [("HAN_COURT_MOVES_TO_XU_196",196),("WEI_COMMANDERY_SPLIT_221",221),("FANCHANG_ESTABLISHED_220",220),("XU_RENAME_221",221)]:
 x=next(e for e in events if e["eventId"]==id)
 assert x["yearCE"]==year and x["requiresFurtherReview"] is True
 assert set(x["sourceIds"])<=sources
print("PASS: 3 research-only seat cards; 4 checked chronological events; no historical geometry approval")
