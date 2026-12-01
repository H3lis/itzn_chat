| 지표 | 기준선 | 신규 |
| --- | ---: | ---: |
| areas_ok | 34/34 | 34/34 |
| clarify_required_ok | 3/8 | 0/7 |
| faq_ok | 25/25 | 21/21 |
| followup_ok | 34/34 | 34/34 |
| route_ok | 54/58 | 41/55 |
| scenario_ok | 5/5 | 5/5 |
| type_ok | 60/61 | 49/58 |

변경된 턴:
- CL_DS3A_001 t1: clarify_candidates: ['유무선통합관제:11', '학내망:29'] → [], clarify_missing: ['유무선통합관제:12'] → ['유무선통합관제:11', '유무선통합관제:12'], route_ok: True → False, type_ok: True → False
- CL_DS3A_001 t2: faq_ok: True → None, route_ok: True → None, skipped: None → candidate_missing, type_ok: True → None
- CL_DS3B_001 t1: clarify_candidates: ['유무선통합관제:2'] → [], clarify_missing: ['스쿨넷:46'] → ['유무선통합관제:2', '스쿨넷:46'], route_ok: True → False, type_ok: True → False
- CL_DS3B_001 t2: clarify_candidates: ['유무선통합관제:2'] → None, type_ok: False → True
- CL_DS3C_001 t1: clarify_candidates: ['무선망:19', '학내망:10'] → [], route_ok: True → False, type_ok: True → False
- CL_DS4B_001 t3: button_source: followup_tag → clarify_candidates_fallback, buttons: ['네, 특정 교실의 AP 상태를 확인해 보시면 좋겠습니다에 대해 알려주세요'] → ['일부 교실만 느린 것 같은데 이것도 회선 문제인가요?', '특정 교실만 전체적으로 속도가 느립니다.']
- PILOT_DS3A_001 t1: clarify_candidates: ['유무선통합관제:4', '유무선통합관제:12'] → [], clarify_missing: ['스쿨넷:49'] → ['유무선통합관제:12', '유무선통합관제:4', '스쿨넷:49'], route_ok: True → False, type_ok: True → False
- PILOT_DS3A_001 t2: faq_ok: True → None, route_ok: True → None, skipped: None → candidate_missing, type_ok: True → None
- PILOT_DS3B_001 t1: clarify_candidates: ['학내망:29'] → [], route_ok: True → False, type_ok: True → False
- PILOT_DS3C_001 t1: clarify_candidates: ['학내망:8', '학내망:11'] → ['학내망:11', '무선망:17'], route_ok: True → False, type_ok: True → False
- PILOT_DS5C_001 t1: clarify_candidates: ['학내망:2'] → None
- P_DS3A_001 t1: clarify_candidates: ['유무선통합관제:4', '유무선통합관제:12'] → [], clarify_missing: [] → ['유무선통합관제:4', '유무선통합관제:12'], clarify_required_ok: True → False, route_ok: True → False, type_ok: True → False
- P_DS3A_001 t2: faq_ok: True → None, route_ok: True → None, skipped: None → candidate_missing, type_ok: True → None
- P_DS3B_001 t1: clarify_candidates: ['유무선통합관제:4', '유무선통합관제:12'] → [], clarify_missing: [] → ['유무선통합관제:4', '유무선통합관제:12'], clarify_required_ok: True → False, route_ok: True → False, type_ok: True → False
- P_DS3B_001 t2: faq_ok: True → None, route_ok: True → False
- P_DS3C_001 t1: clarify_candidates: ['스쿨넷:17', '학내망:7'] → None, clarify_required_ok: True → None, route_ok: True → False, type_ok: True → False

총 16턴 변경
