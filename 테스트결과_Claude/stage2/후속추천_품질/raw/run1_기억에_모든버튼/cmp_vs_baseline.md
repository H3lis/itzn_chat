| 지표 | 기준선 | 신규 |
| --- | ---: | ---: |
| areas_ok | 34/34 | 36/36 |
| clarify_required_ok | 2/7 | 2/7 |
| faq_ok | 21/22 | 22/24 |
| followup_ok | 34/34 | 36/36 |
| route_ok | 42/58 | 44/59 |
| scenario_ok | 5/5 | 5/5 |
| type_ok | 52/61 | 53/62 |

변경된 턴:
- CL_DS3C_001 t2: faq_ok: None → False
- CL_DS4A_001 t2: button_source: followup_tag → clarify_candidates_fallback, buttons: ['네, 일반 스위치에 AP를 연결하는 방법에 대해 알려주세요', '네, PoE 인젝터에 대해 알려주세요'] → ['AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.', '일반 스위치에 AP를 연결하면 왜 안 켜지나요?']
- CL_DS4A_001 t3: button_source: None → clarify_candidates_fallback, buttons: [] → ['AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?', '특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?']
- CL_DS4A_001 t4: areas_ok: None → True, button_source: None → clarify_candidates_fallback, buttons: None → ['비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.'], followup_ok: None → True, skipped: normal_end → None
- CL_DS4B_001 t2: button_source: followup_tag → clarify_candidates_fallback, buttons: ["네, 스쿨넷 이용관리시스템에 로그인해서 '이용신청현황 > 신청서 내역 조회'로 들어가시면 소속 학교가 등록한 신청서 목록과 처리 상태를 볼 수 있어요. 목록에서 '신청번호'나 '배정번호'를 클릭하시면 상세정보로 이동하고, '...'와 같은 내용을 확인해 보세요에 대해 알려주세요", '네, 일부 교실만 느려지는 것 같은데, 그 교실의 AP 상태를 확인해 보시면 권장합니다에 대해 알려주세요'] → ['우리 학교가 신청한 인터넷 회선이 지금 어떤 상태인지 확인하려면요?', '일부 교실만 느린 것 같은데 이것도 회선 문제인가요?']
- CL_DS4B_001 t3: button_source: followup_tag → clarify_candidates_fallback, buttons: ['네, 특정 교실의 AP 상태를 확인해 보시면 좋겠습니다에 대해 알려주세요'] → ['특정 교실만 전체적으로 속도가 느립니다.']
- PILOT_DS4A_001 t2: button_source: followup_tag → clarify_candidates_fallback, buttons: ['네, 스쿨넷이 무엇인가요에 대해 알려주세요'] → ['스쿨넷 요금은 누가 내는 건가요? 학교가 직접 내나요?', '우리 지역의 통신사 스쿨넷 담당자 연락처를 알고 싶어요.']
- PILOT_DS4A_001 t3: buttons: ['스쿨넷 이용관리시스템은 뭐하는 곳인가요?'] → ['스쿨넷 회선이 학교까지 어떻게 들어오는 건가요?']
- PILOT_DS4B_001 t1: button_source: followup_tag → clarify_candidates_fallback, buttons: ['네, AP관리 메뉴에 들어가주세요에 대해 알려주세요', '네, AP모니터링에서 실시간 AP조회를 해보세요에 대해 알려주세요'] → ['우리 학교가 신청한 인터넷 회선이 지금 어떤 상태인지 확인하려면요?', '특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?']
- PILOT_DS4B_001 t2: button_source: None → clarify_candidates_fallback, buttons: [] → ['와이파이가 갑자기 안 잡혀요. 제일 먼저 뭘 확인해야 하나요?', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.']
- PILOT_DS4B_001 t3: areas_ok: None → True, button_source: None → clarify_candidates_fallback, buttons: None → ['와이파이 목록에 우리 학교 와이파이 이름 자체가 안 보여요.'], followup_ok: None → True, route_ok: None → True, skipped: normal_end → None, type_ok: None → True
- P_DS3B_001 t2: faq_ok: None → True, route_ok: False → True
- P_DS4B_001 t2: button_source: followup_tag → None, buttons: ['네, PoE 스위치에 대해 알려주세요'] → []
- P_DS4B_001 t3: skipped: availability_failure → normal_end

총 14턴 변경
