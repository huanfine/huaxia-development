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
for e in events:
 assert e['sourceIds'] and set(e['sourceIds'])<=sources
 assert e['requiresFurtherReview'] is True
by={e['eventId']:e for e in events}
reform=by['JIANAN_18_NINE_PROVINCES_REORGANIZATION_RECORDED']
assert reform['yearCE']==213 and reform['fromSystem']=='FOURTEEN_PROVINCES_RECORDED' and reform['toSystem']=='NINE_PROVINCES_RECORDED'
assert 'ZZTJ_66_JIANAN18' in reform['sourceIds']
assert 'HHS_XIANDI_JI_PRIMARY' in by['HAN_COURT_MOVES_TO_XU_196']['sourceIds']
for key,year in [('XINGPING_1_YONGZHOU_ESTABLISHMENT_RECORDED',194),('JIANAN_8_JIAOZHOU_ESTABLISHMENT_ACCOUNT',203)]:
 e=by[key]
 assert e['yearCE']==year and e['worldMapEffect']=='NO_AUTOMATIC_MAP_MUTATION'
 assert e['evidenceStatus']=='TEXT_RECORDED_IMPLEMENTATION_UNVERIFIED'
assert 'XU_YANG_2023_JUNGUO_REFERENCE_YEAR' in sources
print("PASS: 3 research-only seat cards; chronology and source consistency; no historical geometry approval")
