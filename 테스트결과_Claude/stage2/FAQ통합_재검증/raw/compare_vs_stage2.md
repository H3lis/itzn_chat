| 지표 | 기준선 | 신규 |
| --- | ---: | ---: |
| areas_ok | 35/35 | 34/34 |
| clarify_required_ok | 3/8 | 3/8 |
| faq_ok | 25/25 | 25/25 |
| followup_ok | 35/35 | 34/34 |
| route_ok | 54/58 | 54/58 |
| scenario_ok | 5/5 | 5/5 |
| type_ok | 61/61 | 61/61 |

변경된 턴:
- CL_DS4A_001 t1: buttons: ['AP 전원이 안 들어옵니다.', "AP 연결 시 'Link' 불이 안 들어옵니다."] → ["AP 연결 시 'Link' 불이 안 들어옵니다."]
- CL_DS4A_001 t2: button_source: clarify_candidates_fallback → followup_tag, buttons: ['AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?'] → ['네, 일반 스위치에 AP를 연결하는 방법에 대해 알려주세요', '네, PoE 인젝터에 대해 알려주세요']
- CL_DS4A_001 t3: button_source: followup_tag → None, buttons: ['네, PoE 스위치에 대해 알려주세요'] → []
- CL_DS4A_001 t4: areas_ok: True → None, button_source: clarify_candidates_fallback → None, buttons: ['PoE란 무엇인가요?', 'PoE가 뭐고 어디서 확인하나요?'] → None, followup_ok: True → None, skipped: None → normal_end
- PILOT_DS1B_001 t1: buttons: ["스쿨넷 서비스(인터넷 회선)를 새로 신청하려면 어디서 시작하나요? '이용기관 등록신청'이 뭔가요?", '스쿨넷서비스 기술지원을 받고 싶습니다.'] → ['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?']
- PILOT_DS4A_001 t1: buttons: ['스쿨넷서비스가 무엇인가요?', '우리 학교 스쿨넷은 어느 통신사가 제공하나요?'] → ['우리 학교 스쿨넷은 어느 통신사가 제공하나요?']
- PILOT_DS4A_001 t2: button_source: clarify_candidates_fallback → followup_tag, buttons: ['스쿨넷 이용관리시스템은 뭐하는 곳인가요?'] → ['네, 스쿨넷이 무엇인가요에 대해 알려주세요']
- PILOT_DS4A_001 t3: button_source: None → clarify_candidates_fallback, buttons: [] → ['스쿨넷 이용관리시스템은 뭐하는 곳인가요?']
- P_DS1B_001 t1: buttons: ["스쿨넷 서비스(인터넷 회선)를 새로 신청하려면 어디서 시작하나요? '이용기관 등록신청'이 뭔가요?", '스쿨넷서비스 기술지원을 받고 싶습니다.'] → ['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?']
- P_DS4A_001 t1: buttons: ["스쿨넷 서비스(인터넷 회선)를 새로 신청하려면 어디서 시작하나요? '이용기관 등록신청'이 뭔가요?", '스쿨넷서비스 기술지원을 받고 싶습니다.'] → ['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?']
- P_DS4A_001 t2: buttons: ['새 학기에 새 인터넷 회선을 추가로 신청하려면 어떻게 하나요?'] → ['스쿨넷에는 어떤 종류의 서비스가 있나요?']
- P_DS4A_001 t3: buttons: ['서비스에 회선서비스와 인터넷서비스가 있는데 어떤 걸로 신청해야 하나요?'] → ['스쿨넷 이용관리시스템은 뭐하는 곳인가요?']
- P_DS4B_001 t2: button_source: None → followup_tag, buttons: [] → ['네, PoE 스위치에 대해 알려주세요']
- P_DS4B_001 t3: skipped: normal_end → availability_failure

총 14턴 변경
