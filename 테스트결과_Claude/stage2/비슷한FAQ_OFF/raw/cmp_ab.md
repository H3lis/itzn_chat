| 지표 | 기준선 | 신규 |
| --- | ---: | ---: |
| areas_ok | 34/34 | 34/34 |
| clarify_required_ok | 0/7 | 2/7 |
| faq_ok | 21/21 | 21/21 |
| followup_ok | 34/34 | 34/34 |
| route_ok | 41/55 | 41/58 |
| scenario_ok | 5/5 | 5/5 |
| type_ok | 49/58 | 52/61 |

변경된 턴:
- CL_DS3A_001 t1: clarify_candidates: [] → ['유무선통합관제:11', '학내망:29'], clarify_missing: ['유무선통합관제:11', '유무선통합관제:12'] → ['유무선통합관제:12']
- CL_DS3A_001 t2: route_ok: None → False, skipped: candidate_missing → None, type_ok: None → True
- CL_DS3B_001 t1: clarify_candidates: [] → ['유무선통합관제:2'], clarify_missing: ['유무선통합관제:2', '스쿨넷:46'] → ['스쿨넷:46']
- CL_DS3C_001 t1: clarify_candidates: [] → ['무선망:19', '학내망:10']
- CL_DS4B_001 t3: button_source: clarify_candidates_fallback → followup_tag, buttons: ['일부 교실만 느린 것 같은데 이것도 회선 문제인가요?', '특정 교실만 전체적으로 속도가 느립니다.'] → ['네, 특정 교실의 AP 상태를 확인해 보시면 좋겠습니다에 대해 알려주세요']
- PILOT_DS3A_001 t1: clarify_candidates: [] → ['유무선통합관제:4', '유무선통합관제:12'], clarify_missing: ['유무선통합관제:12', '유무선통합관제:4', '스쿨넷:49'] → ['스쿨넷:49']
- PILOT_DS3A_001 t2: route_ok: None → False, skipped: candidate_missing → None, type_ok: None → True
- PILOT_DS3B_001 t1: clarify_candidates: [] → ['학내망:29']
- PILOT_DS3C_001 t1: clarify_candidates: ['학내망:11', '무선망:17'] → ['학내망:8', '학내망:11']
- P_DS3A_001 t1: clarify_candidates: [] → ['유무선통합관제:4', '유무선통합관제:12'], clarify_missing: ['유무선통합관제:4', '유무선통합관제:12'] → [], clarify_required_ok: False → True
- P_DS3A_001 t2: route_ok: None → False, skipped: candidate_missing → None, type_ok: None → True
- P_DS3B_001 t1: clarify_candidates: [] → ['유무선통합관제:4', '유무선통합관제:12'], clarify_missing: ['유무선통합관제:4', '유무선통합관제:12'] → [], clarify_required_ok: False → True

총 12턴 변경
