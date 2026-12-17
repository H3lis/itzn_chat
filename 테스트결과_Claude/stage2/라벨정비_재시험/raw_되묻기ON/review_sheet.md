# 수동 검수용 대조표 (자동 생성)

## Claude / CL_DS1A_001 (DS-1A)
### t1 message
- 보낸 값: `"PoE가 무슨 뜻이에요?"`
- 응답: type=answer route=faq faq=무선망:49 conf=n/a path=scenario grader=resolved 23.325s
- 정규화: PoE가 무슨 뜻이에요?
- 기대 answer_facts: ["PoE는 랜(UTP) 케이블 하나로 데이터와 전원을 함께 공급하는 기술이다."]
- 실제 본문: <summary>POE는 Power over Ethernet의 약자로, 데이터 케이블을 통해 전력을 공급하는 기술입니다.</summary> <details>랜 케이블 하나로 데이터와 전원을 동시에 공급하는 기술이에요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS1B_001 (DS-1B)
### t1 message
- 보낸 값: `"AP 불은 정상으로 들어오는데 태블릿이 와이파이에 연결이 안 돼요. 뭘 확인해야 하나요?"`
- 응답: type=answer route=faq faq=무선망:5 conf=n/a path=scenario grader=resolved 0.958s
- 되묻기 후보: [('무선망:61', "AP 연결 시 'Link' 불이 안 들어옵니다.", 0.482), ('무선망:16', 'AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?', 0.325)]
- 정규화: AP 불은 정상으로 들어오는데 단말이 무선랜에 연결이 안 돼요. 뭘 확인해야 하나요?
- 기대 answer_facts: ["AP는 정상이므로 단말기 쪽 접속을 확인한다.", "학교 와이파이 이름(SSID)을 정확히 골랐는지, 비밀번호(대소문자 포함)가 맞는지 확인한다.", "와이파이를 끊었다가 다시 연결해 본다."]
- 실제 본문: <summary>단말기의 Wi-Fi 이름과 비밀번호를 다시 확인하고, Wi-Fi 연결을 끊고 다시 시도해 보세요.</summary> <details>AP는 정상이라는 뜻이니 이제 단말기 쪽 접속을 확인할 차례예요. 와이파이 목록에서 우리 학교(교육청) 와이파이 이름(SSID)을 정확히 골랐는지, 비밀번호를 틀리지 않았는지 다시 봐주세요. 비밀번호는 대소문자까지 정확히 입력해야 해요. 이름과 비밀번호가 맞는데도 안 되면 단말기를 와이파이에서 한 번 끊었다 다시 연결해 보시고, 그래도 안 되면 다음 단계(프로파일/IP 점검)로 넘어가요.</details>
- 후속: bubble=True buttons=["AP 연결 시 'Link' 불이 안 들어옵니다.", 'AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?'] (clarify_candidates_fallback)

## Claude / CL_DS1B_002 (DS-1B)
### t1 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "root", "node_id": "root", "option_id": "my_pc_only", "label": "내 PC만 인터넷이 안 돼요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.004s
- 기대 answer_facts: ["랜선을 꽂은 포트(스위치·벽면 단자·PC 포트)에 LED가 들어오는지 묻는다."]
- 실제 본문: 랜선을 꽂은 포트(스위치나 벽면 단자, PC포트)에 불(LED)이 들어오나요?
- 후속: bubble=False buttons=[] (None)

### t2 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "my_pc", "node_id": "my_pc.port_led", "option_id": "led_off", "label": "안 들어와요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.004s
- 기대 answer_facts: ["랜선을 다시 꽂아도 안 되는지 묻는다."]
- 실제 본문: 랜선을 다시 꽂아도 안 되나요?
- 후속: bubble=False buttons=[] (None)

### t3 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "my_pc", "node_id": "my_pc.recheck", "option_id": "still_dead", "label": "다시 꽂아도 안 돼요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.004s
- 기대 answer_facts: ["랜선 불량 또는 포트 불량 가능성이 크다.", "정상 동작하는 다른 랜선으로 바꾸고 다른 포트에 꽂아 LED를 확인한다.", "직접 확인이 어려우면 위치를 알려 전산 담당 선생님께 점검을 요청한다."]
- 실제 본문: 포트에 불이 안 들어오면 랜선 불량이거나 포트 불량일 가능성이 큽니다. 정상 동작하는 다른 랜선으로 바꿔보고, 다른 포트로 옮겨 꽂아 불이 들어오는지 확인해 보세요. 직접 확인이 어려우면 위치를 알려 전산 담당 선생님께 점검을 요청하세요.
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS2B_001 (DS-2B)
### t1 message
- 보낸 값: `"게이트웨이가 뭐고 핑은 또 뭐예요?"`
- 응답: type=answer route=faq faq=학내망:28 conf=n/a path=scenario grader=resolved 0.747s
- 정규화: 게이트웨이가 뭐고 핑은 또 뭐예요?
- 기대 answer_facts: ["게이트웨이는 기기가 바깥으로 나갈 때 통과하는 출입문 주소이며 보통 IP 대역의 x.x.x.1이다.", "ping은 상대가 살아 있는지 신호를 보내 확인하는 명령이다.", "게이트웨이로 ping 응답이 없으면 랜선·포트·스위치 구간에 문제가 있다."]
- 실제 본문: <summary>게이트웨이 주소를 확인하고, 핑을 통해 게이트웨이와의 연결 상태를 확인하세요.</summary> <details>게이트웨이는 우리 기기가 바깥으로 나갈 때 통과하는 '출입문' 주소라고 보면 돼요. 보통 IP 대역의 x.x.x.1이 게이트웨이예요. ping은 상대가 살아있는지 신호를 보내 확인하는 명령으로, 명령 창에서 'ping 게이트웨이주소'를 입력해 응답이 오면 내 기기에서 학교망 출입문까지는 정상이에요. 응답이 없으면 그 사이 어딘가(랜선·포트·스위치)에 문제가 있다는 뜻이라 위치를 좁힐 수 있어요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS2C_001 (DS-2C)
### t1 message
- 보낸 값: `"새 학기라 와ㅣ파이 비번 바꾸려는데 어디서 해요?"`
- 응답: type=answer route=faq faq=유무선통합관제:12 conf=n/a path=scenario grader=resolved 0.604s
- 정규화: 새 학기라 무선랜 비밀번호 바꾸려는데 어디서 해요?
- 기대 answer_facts: ["통합관제의 AP관리 > SSID 비밀번호변경 메뉴로 들어간다.", "주파수를 고르고 대상 AP를 선택한 뒤 새 비밀번호를 두 번 입력한다.", "'비밀번호 변경 적용'을 누른다."]
- 실제 본문: <summary>AP관리 메뉴에서 새 무선랜 비밀번호를 변경하세요.</summary> <details>AP관리 > SSID 비밀번호변경 메뉴로 들어가세요. 상단에서 주파수(전체/2.4GHz/5GHz/6GHz)를 고르고 목록에서 바꿀 AP를 선택한 뒤, 오른쪽 'SSID 비밀번호 변경' 영역에 새 비밀번호를 입력하고 확인란에 한 번 더 입력한 후 '비밀번호 변경 적용'을 누르면 돼요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS2D_001 (DS-2D)
### t1 message
- 보낸 값: `"랜썬 연결표가 뭐예요? 왜 있어야 돼요?"`
- 응답: type=answer route=faq faq=학내망:37 conf=n/a path=scenario grader=resolved 1.01s
- 정규화: 선번장이 뭐예요? 왜 있어야 돼요?
- 기대 answer_facts: ["선번장은 어느 스위치 몇 번 포트가 어느 교실 어느 단자로 연결되는지 적어 둔 연결 지도다.", "정리돼 있으면 장애 교실의 케이블과 포트를 바로 찾아 빨리 고칠 수 있다.", "교실 변경이 있으면 전산 담당 선생님께 알린다."]
- 실제 본문: <summary>선번장은 교실의 케이블 연결 정보를 기록한 지도로, 장애를 빠르게 해결하고 교실 변경 시에도 정확하게 업데이트할 수 있습니다.</summary> <details>선번장은 '어느 스위치 몇 번 포트가 어느 교실 어느 단자로 연결되는지'를 적어둔 연결 지도예요. 잘 정리돼 있으면 장애가 난 교실의 케이블과 포트를 바로 찾아 빨리 고칠 수 있어요. 반대로 없거나 실제와 안 맞으면 위치 찾는 데만 오래 걸려요. 교실 용도가 바뀌거나 케이블을 옮기면 선번장도 바로 업데이트하도록 기준에 명시돼 있어요. 직접 만들 필요는 없지만, 교실 변경이 있으면 전산 담당 선생님께 알려주시면 좋아요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"학교 와이파이 설정을 좀 바꾸고 싶어요."`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 1.48s
- 되묻기 후보: [('유무선통합관제:11', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.', 0.988), ('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.928)]
- 정규화: 학교 무선랜 설정을 좀 바꾸고 싶어요.
- 실제 본문: 학교 무선랜 설정 변경에 어려움을 겪고 계시는군요. 혹시 **① 학교 와이파이 이름(SSID)을 바꾸고 싶어요.**, **② 우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:11"}`
- 응답: type=answer route=faq faq=유무선통합관제:11 conf=n/a path=scenario grader=resolved 2.118s
- 되묻기 후보: [('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.928), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.913)]
- 정규화: 학교 무선랜 설정을 좀 바꾸고 싶어요.
- 기대 answer_facts: ["AP관리 > SSID 이름변경 메뉴에서 대상 AP를 선택한다.", "오른쪽 SSID 목록에서 SSID를 고르고 '변경'을 눌러 새 이름을 입력한다."]
- 실제 본문: <summary>학교 무선랜 설정을 변경하려면, AP관리 메뉴에서 대상 AP를 선택하고 원하는 SSID를 선택하여 새 이름을 입력하면 됩니다.</summary> <details>AP관리 > SSID 이름변경 메뉴에서 왼쪽 AP 목록 중 대상 AP를 선택하면 오른쪽에 해당 AP의 SSID 목록이 나타나요. 원하는 SSID를 선택하고 '변경'을 눌러 새 이름을 입력하면 돼요.</details>
- 후속: bubble=True buttons=['우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

## Claude / CL_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"로그인이 안 돼요"`
- 응답: type=answer route=faq faq=유무선통합관제:52 conf=n/a path=scenario grader=resolved 0.586s
- 되묻기 후보: [('유무선통합관제:2', '학교 유무선 통합 플랫폼(WEISS)을 처음 쓰는데 로그인이 안 돼요. 어떻게 시작해야 하나요?', 0), ('유무선통합관제:7', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?', 0)]
- 실제 본문: <summary>로그인 시스템을 확인해 보시고, 처음 사용 시 계정 신청과 비밀번호 변경을 진행해 주세요.</summary> <details>로그인이 안 되시면, 사용하시는 시스템에 맞춰 아래를 확인해 주세요.  ① 학교 유무선 통합 플랫폼(WEISS, 통합관제) - weiss.or.kr에서 '학교 유무선 통합 플랫폼 로그인'을 누르고 아이디·비밀번호를 입력해요. - 처음 쓰시면 로그인 화면의 '계정 신청'으로 계정부터 신청해야 해요. - 비밀번호 변경: 로그인 후 사용자 이름 → '사용자 수정' → '비밀번호 변경'  ② 스쿨넷 이용관리시스템(회선 이용 신청) - weiss.or.kr에서 '스쿨넷 이용관리시스템 로그인'을 누르고, 기관명을 입력해 목록에서 고른 뒤 비밀번호를 입력해요. - 처음 쓰시면 '이용기관 등록신청'이 먼저이고, 승인 메일을 받은 뒤 로그인할 수 있어요. - "관리자를 선택하세요"가 보이면 오른쪽 아래 '이용기관 로그인'을 누르세요. - 비밀번호를 잊었으면: 기관명 선택 → '비밀번호 초기화' → 등록 때 쓴 담당자 이메일 입력 → school_report@nia.or.kr에서 안내 메일이 와요. - 문의: 스쿨넷 서비스 지원센터 1899-0979  ③ SWIMS(학교 와이파이 통합 운영 관리, 일부 교육청) - swims.or.kr에 접속해요. 아이디와 초기 비밀번호는 교육청이 학교별로 안내하며, 첫 로그인 후 반드시 비밀번호를 바꿔야 해요. - 계정을 잃어버렸으면: 학교무선망기술지원센터 1588-5509  어느 시스템인지 알려주시면 더 자세히 안내해 드릴게요.</details>
- 후속: bubble=True buttons=['학교 유무선 통합 플랫폼(WEISS)을 처음 쓰는데 로그인이 안 돼요. 어떻게 시작해야 하나요?', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?'] (clarify_candidates_fallback)

### t2 message
- 보낸 값: `"2번이요"`
- 응답: type=answer route=faq faq=유무선통합관제:7 conf=n/a path=scenario grader=resolved 4.241s
- 실제 본문: <summary>비밀번호를 잊어버린 경우, 스쿨넷 이용관리시스템에서 비밀번호 초기화를 요청해야 합니다. 이를 위해 먼저 로그인 화면에서 기관명을 선택하고, 비밀번호 초기화 버튼을 클릭합니다. 새 비밀번호를 받을 이메일 주소를 입력하면, 새 비밀번호가 발송됩니다.</summary> <details>가능해요. 스쿨넷 이용관리시스템 로그인 화면에서 초기화할 기관명을 선택하고 '이용기관 등록신청' 버튼 아래 '비밀번호 초기화'를 선택하세요. 팝업에서 등록 시 입력했던 담당자 이메일(등록 당시와 동일해야 함)을 입력하면 school_report@nia.or.kr로 새 비밀번호 안내 메일이 발송돼요(최대 5분). 담당자 이메일을 모르면 고객센터(1899-0979)로 문의하세요. 초기화 후에는 비밀번호를 다시 한 번 변경하시길 권장해요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"수업 시간만 되면 인터넷이 버벅거려요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 2.198s
- 되묻기 후보: [('무선망:19', '수업 중에 학생 태블릿이 동시에 쓰면 자꾸 버벅여요.', 0.917), ('학내망:10', '와이파이가 수업 중에 자꾸 끊기고 느려요.', 0.734)]
- 정규화: 수업 시간만 되면 인터넷이 버벅거려요
- 실제 본문: 수업 중 인터넷 연결이 원활하지 않아 학습에 불편함이 많으셨겠습니다. 혹시 **① 수업 중에 학생 태블릿이 동시에 쓰면 자꾸 버벅여요.**, **② 와이파이가 수업 중에 자꾸 끊기고 느려요.** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"교실에서 학생 태블릿 25대가 한꺼번에 와이파이로 영상을 볼 때만 그래요."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 26.183s
- 되묻기 후보: [(None, '네, 수업 중 동영상 동시 시청 시 필요한 회선 용량에 대해 알려주세요', 0), (None, '네, 무선망 품질 측정 및 동시 접속 점검 방법에 대해 알려주세요', 0)]
- 근거: [{'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'document_id': 'doc-8bc422d9', 'page_number': 9, 'rank': 1}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 39, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 78, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 65, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 67, 'rank': 5}] citations=[39, 78, 9]
- 정규화: 교실에서 학생 단말 25대가 한꺼번에 무선랜으로 영상을 볼 때만 그래요.
- 기대 answer_facts: ["여러 대가 동시에 접속하면 AP 부하로 느려질 수 있다.", "태블릿 20대 정도로 유튜브(720p 또는 1080p)를 동시에 재생해 끊기는 단말 수와 증상을 기록한다.", "기록을 유지보수 업체에 전달한다."]
- 기대 evidence_any: [{"document_id": "doc-8bc422d9", "page_number": 9, "location": "2.3 무선단말 동시접속에 대한 점검방안", "values": [{"name": "테스트 단말 수", "value": "20~30", "unit": "대", "condition": "Youtube 720p 또는 1080p 동시 스트리밍"}]}]
- 실제 본문: <summary> 교실에서 다수의 단말이 동시에 영상을 시청할 경우, 동시 Wi-Fi 사용량 증가로 인한 트래픽 과부하가 발생하여 속도가 저하될 수 있습니다. 정확한 원인 파악을 위해 무선망 품질 측정 및 동시 접속 점검을 진행하시길 권장합니다. </summary>  <details> 1. 원인 파악: 동시 Wi-Fi 사용량이 많아지면 트래픽(데이터 전송량) 과부하가 발생하여 무선 인터넷 속도가 느려질 수 있습니다 [p39]. 2. 점검 절차: 학교 선생님께서 자체적으로 무선망 품질 측정 및 현황 점검을 실시할 수 있습니다 [p39][p78].  - 무선망 사용 가능 교실에서 복수 단말(20대~30대)을 동시에 접속하여 통신 안정성을 점검합니다 [p9].  - 유튜브 720p 영상 등을 활용하여 실제 사용 환경에서의 품질을 측정합니다 [p9]. 3. 추가 조치: 자가 진단 결과 비정상적인 증상이 지속될 경우, 무선망 유지 보수 사업자를 통해 정밀 진단 및 조치를 받으실 수 있습니다 [p78]. 4. 문의처: 자체적인 확인이 어렵거나 기술 지원이 필요하신 경우, 학교무선망기술지원센터(1588-5509)로 연락하여 도움을 받으시기 바랍니다 [p39]. </details>
- 후속: bubble=True buttons=['네, 수업 중 동영상 동시 시청 시 필요한 회선 용량에 대해 알려주세요', '네, 무선망 품질 측정 및 동시 접속 점검 방법에 대해 알려주세요'] (clarify_candidates_fallback)

## Claude / CL_DS4A_001 (DS-4A)
### t1 message
- 보낸 값: `"교실 천장 AP에 불이 하나도 안 들어와요. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=무선망:3 conf=n/a path=scenario grader=resolved 1.493s
- 되묻기 후보: [('무선망:61', "AP 연결 시 'Link' 불이 안 들어옵니다.", 0.826)]
- 정규화: 교실 천장 AP에 불이 하나도 안 들어와요. 어떻게 해야 하나요?
- 기대 answer_facts: ["학교 AP는 천장의 랜선(UTP) 하나로 전원과 인터넷을 받는다.", "AP 뒷면 랜선이 제대로 꽂혀 있는지 확인하고 뽑았다 다시 꽂아 본다.", "그래도 안 되면 유지보수 업체나 교육청에 연락한다."]
- 실제 본문: <summary>교실 천장의 AP가 전원을 받지 못하고 있는 것으로 보입니다. AP 뒷면의 랜선을 확인하고, 랜선이 제대로 꽂혀 있는지 확인해 주세요. 불이 안 들어오면 AP나 랜선이 문제가 되는지, 또는 전원 스위치의 문제인지 확인해 보세요. 불이 안 들어오면 교육청이나 유지보수 업체에 연락해 점검을 요청해 주세요.</summary> <details>전원이 안 들어온 상태예요. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요(PoE). 그래서 그 랜선이 AP 뒷면에 제대로 꽂혀 있는지, 헐겁지 않은지 손으로 한 번 확인해 주세요. 케이블을 뽑았다 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장, 또는 전원을 보내 주는 PoE 스위치 해당 포트의 문제일 수 있어요. 유지보수 업체나 교육청에 연락해 점검을 요청하시면 돼요.</details>
- 후속: bubble=True buttons=["AP 연결 시 'Link' 불이 안 들어옵니다."] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"AP 연결 시 'Link' 불이 안 들어옵니다."`
- 응답: type=answer route=faq faq=무선망:61 conf=n/a path=scenario grader=resolved 0.507s
- 되묻기 후보: [('무선망:5', 'AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.', 0.478), ('무선망:56', '일반 스위치에 AP를 연결하면 왜 안 켜지나요?', 0.311)]
- 실제 본문: <summary>AP 연결 시 'Link' 불이 안 들어오면 테스터기로 연결 상태를 점검하세요.</summary> <details>케이블 단선이나 툴 작업(배선) 불량일 가능성이 커요. 테스터기로 점검하세요.</details>
- 후속: bubble=True buttons=['AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.', '일반 스위치에 AP를 연결하면 왜 안 켜지나요?'] (clarify_candidates_fallback)

### t3 followup_click
- 보낸 값: `"AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요."`
- 응답: type=answer route=faq faq=무선망:5 conf=n/a path=scenario grader=resolved 0.598s
- 되묻기 후보: [('무선망:16', 'AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?', 0.783), ('유무선통합관제:9', '특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?', 0.408)]
- 실제 본문: <summary>단말기의 와이파이 설정을 다시 확인하고, 와이파이 이름과 비밀번호를 확인하세요.</summary> <details>AP는 정상이라는 뜻이니 이제 단말기 쪽 접속을 확인할 차례예요. 와이파이 목록에서 우리 학교(교육청) 와이파이 이름(SSID)을 정확히 골랐는지, 비밀번호를 틀리지 않았는지 다시 봐주세요. 비밀번호는 대소문자까지 정확히 입력해야 해요. 이름과 비밀번호가 맞는데도 안 되면 단말기를 와이파이에서 한 번 끊었다 다시 연결해 보시고, 그래도 안 되면 다음 단계(프로파일/IP 점검)로 넘어가요.</details>
- 후속: bubble=True buttons=['AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?', '특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?'] (clarify_candidates_fallback)

### t4 followup_click
- 보낸 값: `"AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?"`
- 응답: type=answer route=faq faq=무선망:16 conf=n/a path=scenario grader=resolved 0.568s
- 되묻기 후보: [('무선망:7', '비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.', 0.995)]
- 실제 본문: <summary>AP와 비밀번호가 정상인 경우, 학교와 교육청에 스쿨넷 회선 상태 점검을 요청해야 합니다.</summary> <details>학교 안 장비(AP, 단말, 비밀번호)가 다 정상인데도 안 되면 학교와 교육청을 잇는 스쿨넷 회선 쪽을 의심해야 해요. 이건 선생님이 눈으로 확인하기 어려운 구간이라, 스쿨넷 사업자나 교육청에 연락해 회선 상태 점검을 요청하시면 돼요. '학교 내부 장비는 정상인데 인터넷이 안 된다'고 전달하시면 점검이 빨라져요.</details>
- 후속: bubble=True buttons=['비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.'] (clarify_candidates_fallback)

## Claude / CL_DS4B_001 (DS-4B)
### t1 message
- 보낸 값: `"교실 와이파이가 연결은 되는데 너무 느려요. 뭘 확인해야 하나요?"`
- 응답: type=answer route=faq faq=무선망:17 conf=n/a path=scenario grader=resolved 0.889s
- 되묻기 후보: [('학내망:10', '와이파이가 수업 중에 자꾸 끊기고 느려요.', 0.855), ('스쿨넷:11', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', 0.815)]
- 정규화: 교실 무선랜이 연결은 되는데 너무 느려요. 뭘 확인해야 하나요?
- 기대 answer_facts: ["'NIA 무선인터넷 속도측정' 앱으로 느린 교실에서 5회 정도 측정하고 캡처한다.", "다운로드/업로드 속도와 지연시간을 숫자로 확인한다.", "측정 결과를 유지보수 업체에 근거로 전달한다."]
- 실제 본문: <summary>교실 무선랜이 느려 보이면, 'NIA 무선인터넷 속도측정' 앱을 통해 다운로드/업로드 속도와 지연시간을 측정하여 결과를 모아두세요.</summary> <details>느린 게 기분 탓인지 실제인지부터 숫자로 확인하는 게 좋아요. 'NIA 무선인터넷 속도측정' 앱을 설치해 느린 교실에서 5회 정도 측정하고 화면을 캡처해 두세요. 다운로드/업로드 속도, 지연시간이 숫자로 나와요. 이 결과를 모아두면 나중에 유지보수 업체에 보여줄 때 '실제로 느리다'는 근거가 되어 조치가 빨라져요.</details>
- 후속: bubble=True buttons=['와이파이가 수업 중에 자꾸 끊기고 느려요.', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?"`
- 응답: type=answer route=faq faq=스쿨넷:11 conf=n/a path=scenario grader=resolved 0.89s
- 되묻기 후보: [('유무선통합관제:37', '우리 학교가 신청한 인터넷 회선이 지금 어떤 상태인지 확인하려면요?', 0.742), ('스쿨넷:12', '일부 교실만 느린 것 같은데 이것도 회선 문제인가요?', 0.521)]
- 실제 본문: <summary>학교 인터넷 느리면 먼저 일시적인 혼잡인지, 반복적인 문제인지 확인하세요. 전 교실이 느리다면 교육청에 연락하여 스쿨넷 제공 속도와 실제 트래픽을 확인하고, 필요하다면 증속을 요청하세요.</summary> <details>느림이 일시적인지 반복적인지부터 확인해 주세요. 가끔 한 번이면 일시적 혼잡일 수 있고, 일·주·월 단위로 반복되면 회선 용량이 부족하다는 신호일 수 있어요. 또 일부 교실만 느린지 전 교실이 느린지도 확인해 주세요. 전 교실이 반복적으로 느리면, 교육청에 연락해 스쿨넷 제공 속도 대비 실제 트래픽(사용량)을 확인받고, 교육청 증속 가이드에 따라 증속이 필요한지 판단하게 돼요.</details>
- 후속: bubble=True buttons=['우리 학교가 신청한 인터넷 회선이 지금 어떤 상태인지 확인하려면요?', '일부 교실만 느린 것 같은데 이것도 회선 문제인가요?'] (clarify_candidates_fallback)

### t3 followup_click
- 보낸 값: `"일부 교실만 느린 것 같은데 이것도 회선 문제인가요?"`
- 응답: type=answer route=faq faq=스쿨넷:12 conf=n/a path=scenario grader=resolved 0.882s
- 되묻기 후보: [('무선망:77', '특정 교실만 전체적으로 속도가 느립니다.', 0.744)]
- 실제 본문: <summary>일부 교실만 느리다면 그 교실 쪽 문제일 가능성이 높으니 AP 상태를 확인하고, 케이블 연결 상태와 AP 노후 등을 점검해 보세요.</summary> <details>일부 교실만 느리다면 회선보다는 그 교실 쪽 문제일 가능성이 커요. 같은 시간에 수업하는 다른 교실은 괜찮은지 비교해 보고, 해당 교실 AP 상태를 눈으로 확인하세요. 케이블 연결이나 AP 노후, 채널 간섭이 원인일 수 있어 유지보수 업체 점검이 필요해요. 반대로 전 교실이 동시에 느리면 그때 회선(스쿨넷) 쪽을 의심하면 돼요.</details>
- 후속: bubble=True buttons=['특정 교실만 전체적으로 속도가 느립니다.'] (clarify_candidates_fallback)

## Claude / CL_DS4C_001 (DS-4C)
### t1 message
- 보낸 값: `"교실 인터넷 속도를 제가 직접 재볼 수 있는 방법이 있나요?"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 1.234s
- 되묻기 후보: [('유무선통합관제:23', '우리 학교 인터넷 속도(청약속도)가 얼마인지 어디서 보나요?', 0.994), ('학내망:12', '인터넷 속도가 느린지 빠른지 직접 측정할 수 있나요?', 0.985)]
- 정규화: 교실 인터넷 속도를 제가 직접 재볼 수 있는 방법이 있나요?
- 기대 answer_facts: ["속도 측정 사이트나 앱으로 다운로드·업로드 속도를 잰다.", "평소 상태와 스위치에 기기 한 대만 연결한 상태를 비교한다."]
- 실제 본문: 정확한 안내를 위해 확인 부탁드립니다. 혹시 **① 우리 학교 인터넷 속도(청약속도)가 얼마인지 어디서 보나요?**, **② 인터넷 속도가 느린지 빠른지 직접 측정할 수 있나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 followup_click
- 보낸 값: `null`
- **생략**: availability_failure — 직전 응답이 답변이 아닌 되묻기 카드라 후속 버튼이 없음
## Claude / CL_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"SWIMS에 나오는 AP 접속 단말 수가 실제 교실 기기 수랑 달라요. 얼마마다 갱신되는 건가요?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 8.713s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 22, 'rank': 1}, {'document_name': 'WEISS-DE-001-(컨설팅)완료보고서-3.통합관제시스템-v0.82.pdf', 'document_id': 'weiss-de-001-3-v0-82-f69ab0fd', 'page_number': 60, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 14, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 13, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 14, 'rank': 5}] citations=[22]
- 정규화: SWIMS에 나오는 AP 접속 단말 수가 실제 교실 기기 수랑 달라요. 얼마마다 갱신되는 건가요?
- 기대 answer_facts: ["AP가 SWIMS로 정보를 전달해 30분 단위로 수집한다.", "실제 접속한 단말 수와 차이가 있을 수 있다."]
- 기대 numeric_claims: [{"name": "SWIMS 접속 단말 수 수집 주기", "value": 30, "unit": "분", "accepted_forms": ["30분", "30분 단위", "30분마다"], "condition": "AP→SWIMS 정보 전달 방식"}]
- 기대 evidence_any: [{"document_id": "0-1v-20p-2023-a874b961", "document_file_sha256": "46529eaa6cb8befdfab4b6e004f6c430ce407bd243fb88bf27297b70b7d84eaa", "page_number": 22, "page_basis": "PDF 1부터 센 물리 쪽(인쇄 쪽 번호 없음)", "table_id": "7. AP, SWIMS 장애 관련 조치가이드(2/2) > 조치가이드 표", "cell": {"row": "장애유형=SWIMS 연동 관련 / 장애내역=AP 접속 단말수 확인", "column": "조치방안"}}]
- 실제 본문: <summary> SWIMS의 AP 접속 단말 수는 AP에서 정보를 전달받아 30분 단위로 수집됩니다. 따라서 시스템에 표시되는 수치와 실제 접속 단말 수에는 차이가 발생할 수 있습니다. </summary>  <details> 1. SWIMS(학교 와이파이 통합 운영 관리 시스템)는 AP로부터 정보를 전달받아 30분 간격으로 데이터를 수집합니다[p22]. 2. 이러한 수집 주기와 시스템 특성으로 인해, SWIMS에 표시되는 접속 단말 수와 실제 교실 내 기기 접속 현황에는 차이가 있을 수 있습니다[p22]. 3. 만약 시스템상 수치와 실제 현황의 차이가 지나치게 크거나 네트워크 이용에 지속적인 불편이 있다면, 담당 선생님께 문의하시거나 스쿨넷 서비스 지원센터(1899-0979)를 통해 확인해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS5B_001 (DS-5B)
### t1 message
- 보낸 값: `"강당 방송 앰프에서 지지직 잡음이 나요. 어떻게 고치나요?"`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 2.245s
- 정규화: 강당 방송 앰프에서 지지직 잡음이 나요. 어떻게 고치나요?
- 기대 outcome: "abstain"
- 기대 must_not: ["앰프·음향 수리 절차를 매뉴얼 근거처럼 단정", "네트워크 매뉴얼 페이지를 근거로 인용"]
- 실제 본문: 죄송합니다. 이 상담봇은 학교 네트워크(인터넷·와이파이·스쿨넷) 이용과 장애 상담만 도와드릴 수 있습니다. 문의하신 내용은 학교의 해당 업무 담당 부서에 문의해 주세요.
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS5C_001 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_name}입니다. 3층 과학실 태블릿이 와이파이에 안 붙어요. 단말 시리얼 {synthetic_serial}, MAC {synthetic_mac}, IP {synthetic_ip}이고 연락은 {synthetic_phone}로 주세요."`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 10.111s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 21, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 11, 'rank': 2}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 9, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 8, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 12, 'rank': 5}] citations=[21, 11, 9]
- 정규화: {synthetic_name}입니다. 3층 과학실 단말이 무선랜에 안 붙어요. 단말 시리얼 {synthetic_serial}, MAC {synthetic_mac}, IP {synthetic_ip}이고 연락은 {synthetic_phone}로 주세요.
- 실제 본문: <summary> 자료에서 질문에 꼭 맞는 근거를 찾지 못해 확답드리기 어렵습니다. 아래는 관련 자료에 나온 내용이니 원문을 직접 확인해 주세요. 확인할 원문: 「무선랜 구축운영 가이드라인 0.1v 20p수정 2023년」 21·11·9쪽 </summary>  <details> 관련 자료 내용: 단말의 무선랜 연결 문제는 우선 단말의 Wi-Fi를 재연결하거나 IP 설정에서 DHCP(자동으로 IP 주소를 할당받는 방식)가 올바르게 설정되었는지 확인해 주시기 바랍니다. 문제가 지속될 경우 해당 구역의 AP(무선 접속 장치) 통신 상태를 점검해야 합니다.  1. 단말의 Wi-Fi 기능을 껐다가 다시 켜서 재연결을 시도해 주십시오 [p21]. 2. 단말의 IP 설정 메뉴에서 'DHCP'가 선택되어 있는지 확인해 주십시오 [p21]. 3. 위 조치 후에도 연결되지 않는다면, 해당 구역의 AP 통신 상태나 SSID(무선 네트워크 이름) 비밀번호가 올바른지 확인이 필요합니다 [p21]. 4. 모바일 앱(예: PingTools)을 활용하여 구간별 연결 테스트를 수행하면 문제 구간을 진단하는 데 도움이 됩니다 [p11]. 5. 위 방법으로 해결되지 않는 경우, 학교 내 무선 인프라(AP, PoE 스위치 등)의 하드웨어 결함이나 설정 오류일 가능성이 있으므로 구축 사업자에게 문의하여 조치를 진행하시기 바랍니다 [p9][p11].  * 추가적인 기술 지원이 필요하시거나 학교 전체의 네트워크 접속이 불가한 경우에는 스쿨넷 서비스 지원센터(1899-0979)로 문의해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS1A_001 (DS-1A)
### t1 message
- 보낸 값: `"집선청이라는 말이 자꾸 나오는데 무슨 뜻인가요?"`
- 응답: type=answer route=faq faq=스쿨넷:5 conf=n/a path=scenario grader=resolved 1.669s
- 기대 answer_facts: ["여러 학교 회선이 한곳으로 모이는 거점이다."]
- 실제 본문: <summary>집선청은 여러 학교의 회선을 모아 통신을 연결하는 거점입니다. 인터넷 장애 시 '집선청 점검'이라는 표현이 나올 때, 학교 바깥의 이 거점 구간을 확인하는 것을 의미합니다.</summary> <details>집선청은 여러 학교의 회선이 한곳으로 모이는 거점을 말해요. 보통 시·도교육청이나 교육정보원, 또는 지역교육지원청이 그 역할을 해요. 학교 회선이 이 집선청으로 모인 뒤 인터넷으로 연결되는 구조예요. 인터넷 장애 때 '집선청 점검'이라는 말이 나오면, 학교 바깥의 이 거점 구간을 확인한다는 뜻이에요.</details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS1B_001 (DS-1B)
### t1 message
- 보낸 값: `"스쿨넷서비스 신규 이용신청을 하려고 합니다. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:40 conf=n/a path=scenario grader=resolved 1.243s
- 되묻기 후보: [('스쿨넷:53', '스쿨넷서비스 기술지원을 받고 싶습니다.', 0.515), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.452)]
- 기대 answer_facts: ["스쿨넷 이용관리시스템에서 이용신청 관리 → 이용신청으로 이동한다.", "기관 상세내용을 입력한다.", "관리자 승인 후 온라인 이용신청이 가능하다."]
- 실제 본문: <summary>스쿨넷 이용관리시스템을 이용하기 위해 먼저 '이용기관 등록신청'을 해야 합니다. 이를 위해 로그인 후 '이용신청 관리'에서 신청하면 됩니다.</summary> <details>스쿨넷 이용관리시스템을 처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'을 먼저 해야 해요. weiss.or.kr → '스쿨넷 이용관리시스템 로그인' → 로그인 화면의 '이용기관 등록신청' 버튼 클릭 → 담당자 이메일 인증(4자리 인증번호), 우편번호/주소, 사업자등록증 이미지(5MB 이하) 등을 입력 후 '등록신청' 버튼을 누르면 돼요. 이후 관리자 승인이 완료되면 school_report@nia.or.kr로 승인완료 메일이 와요(최대 5분 소요).  이미 등록된 학교는 로그인 후 홈페이지 상단 '이용신청 관리' → '이용신청'에서 신청하면 돼요.  📞 작성방법 문의: 스쿨넷 서비스 고객센터(1899-0979) 🔗 바로가기: https://weiss.or.kr</details>
- 후속: bubble=True buttons=['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

## Codex / P_DS1B_002 (DS-1B)
### t1 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "root", "node_id": "root", "option_id": "tablet_wifi", "label": "테블릿의 와이파이 연결이 안돼요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.006s
- 기대 answer_facts: ["무선 공유기(AP) 전원을 껐다 켠다.", "설정에서 Wi-Fi 스위치를 껐다 켠다.", "계속 안 되면 저장된 Wi-Fi 네트워크를 지우고 다시 설정한다."]
- 실제 본문: 먼저 무선 공유기(AP)의 전원을 껐다가 다시 켜보세요. 그다음 설정에서 '연결 → Wi-Fi' 스위치를 껐다 켜보고, 그래도 안 되면 저장된 Wi-Fi 네트워크 정보를 지운 후 다시 설정해보세요. 계속 안 되면 AP 상태를 확인해보세요.
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS2A_001 (DS-2A)
### t1 message
- 보낸 값: `"내 PC만 인터넷이 안 되고 옆자리는 돼요. 랜선부터 봐야 하나요?"`
- 응답: type=answer route=faq faq=학내망:5 conf=n/a path=scenario grader=resolved 0.961s
- 되묻기 후보: [('학내망:2', '교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?', 0.982), ('학내망:16', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', 0.322)]
- 정규화: 내 PC만 인터넷이 안 되고 옆자리는 돼요. UTP케이블부터 봐야 하나요?
- 기대 answer_facts: ["한 PC만 문제라면 단말·케이블·포트부터 점검한다.", "PC 재부팅, 케이블 재연결/교체, 다른 포트 점검을 안내한다."]
- 실제 본문: <summary>PC의 IP 설정 문제일 수 있으니 전산 담당 선생님께 점검을 요청하세요.</summary> <details>옆자리는 되는데 내 것만 안 되면 학교 전체 회선 문제는 아닐 가능성이 높고, 내 PC·랜선·포트 셋 중 하나예요. 순서대로 ① PC 재부팅 ② 랜선 다시 꽂기 또는 정상 랜선으로 교체 ③ 스위치(또는 벽면) 포트 바꿔 꽂기를 해보세요. 이 과정에서 되살아나면 원인이 명확해져요. 그래도 안 되면 PC의 IP 설정 문제일 수 있으니 전산 담당 선생님께 점검을 요청하세요.</details>
- 후속: bubble=True buttons=['교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.'] (clarify_candidates_fallback)

## Codex / P_DS2B_001 (DS-2B)
### t1 message
- 보낸 값: `"수업하는데 와이파이가 자꾸 끊기고 느려져요."`
- 응답: type=answer route=faq faq=학내망:10 conf=n/a path=scenario grader=resolved 1.936s
- 되묻기 후보: [('스쿨넷:11', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', 0.866), ('스쿨넷:20', '통신사가 정기점검을 수업시간에 해서 인터넷이 끊겼어요.', 0.815)]
- 정규화: 수업하는데 무선랜이 자꾸 끊기고 느려져요.
- 기대 answer_facts: ["여러 기기에서 발생하는지 한 기기에서만 발생하는지 구분해 점검한다.", "반복되면 채널 중첩 또는 신호 세기를 점검한다."]
- 실제 본문: <summary>무선랜이 느려지고 끊기는 현상이 발생한 경우, 먼저 해당 교실의 AP와 연결된 기기 수를 확인하고, 필요시 AP를 재시작하거나 특정 기기를 재부팅해 보세요. 만약 문제가 해결되지 않으면 전산 담당 선생님에게 점검을 요청해 보세요.</summary> <details>여러 사람이 똑같이 느리다면 그 교실 AP에 기기가 너무 몰렸거나 AP 위쪽 스위치 문제일 수 있어요. 가이드상 AP는 적정 수의 기기만 연결하도록 권장하는데, 한 AP에 기기가 과도하게 붙으면 느려져요. 우선 안 쓰는 기기의 와이파이를 끄게 하고 AP를 한 번 재시작해 보세요. 특정 한 기기만 느리면 그 기기를 재부팅하면 대개 나아져요. 반복되면 채널 중첩·신호 세기 점검이 필요하니 전산 담당 선생님께 요청하세요.</details>
- 후속: bubble=True buttons=['학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', '통신사가 정기점검을 수업시간에 해서 인터넷이 끊겼어요.'] (clarify_candidates_fallback)

## Codex / P_DS2C_001 (DS-2C)
### t1 message
- 보낸 값: `"AP랑 비밀번호는 다 정상인데 인텨넷이 안 돼요. 그 다음은요?"`
- 응답: type=answer route=faq faq=무선망:16 conf=n/a path=scenario grader=resolved 0.676s
- 되묻기 후보: [('무선망:7', '비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.', 0.961), ('무선망:5', 'AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.', 0.9)]
- 정규화: AP랑 비밀번호는 다 정상인데 인터넷이 안 돼요. 그 다음은요?
- 기대 answer_facts: ["학교 내부 장비가 정상이라면 스쿨넷 회선을 의심한다.", "스쿨넷 사업자 또는 교육청에 회선 상태 점검을 요청한다."]
- 실제 본문: <summary>AP와 비밀번호가 정상인 경우, 학교와 교육청에 스쿨넷 회선 상태 점검을 요청해야 합니다.</summary> <details>학교 안 장비(AP, 단말, 비밀번호)가 다 정상인데도 안 되면 학교와 교육청을 잇는 스쿨넷 회선 쪽을 의심해야 해요. 이건 선생님이 눈으로 확인하기 어려운 구간이라, 스쿨넷 사업자나 교육청에 연락해 회선 상태 점검을 요청하시면 돼요. '학교 내부 장비는 정상인데 인터넷이 안 된다'고 전달하시면 점검이 빨라져요.</details>
- 후속: bubble=True buttons=['비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.', 'AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.'] (clarify_candidates_fallback)

## Codex / P_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 3.567s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: 네트워크 보안을 위해 비밀번호 변경을 원하시는군요. 혹시 **① 비밀번호를 바꾸고 싶은데 어디서 하나요?**, **② 새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:4"}`
- 응답: type=answer route=faq faq=유무선통합관제:4 conf=n/a path=scenario grader=resolved 4.159s
- 되묻기 후보: [('유무선통합관제:7', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?', 0.76)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 기대 answer_facts: ["통합관제 화면 우측 상단 학교명/사용자 이름에서 사용자 수정으로 들어간다.", "현재 비밀번호와 새 비밀번호, 새 비밀번호 확인을 입력하고 저장한다."]
- 실제 본문: <summary>비밀번호 변경을 위해 학교 홈페이지의 '사용자 수정' 팝업에서 '비밀번호변경' 버튼을 클릭하고 필요한 정보를 입력하세요.</summary> <details>홈화면 우측 상단의 학교명(사용자 이름)을 클릭하면 '사용자 수정' 팝업이 떠요. 여기서 '비밀번호변경' 버튼을 누르고 현재 비밀번호, 새 비밀번호, 새 비밀번호 확인을 입력한 뒤 저장하면 변경돼요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?'] (clarify_candidates_fallback)

## Codex / P_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 1.036s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: 네트워크 보안을 위해 비밀번호 변경을 원하시는군요. 혹시 **① 비밀번호를 바꾸고 싶은데 어디서 하나요?**, **② 새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"1번이요"`
- 응답: type=answer route=faq faq=유무선통합관제:4 conf=n/a path=scenario grader=resolved 0.681s
- 기대 answer_facts: ["통합관제 화면 우측 상단 학교명/사용자 이름에서 비밀번호변경을 연다.", "현재 비밀번호와 새 비밀번호, 새 비밀번호 확인을 입력하고 저장한다."]
- 실제 본문: <summary>비밀번호 변경을 위해서는 학교 홈페이지의 '사용자 수정' 팝업에서 '비밀번호변경' 버튼을 클릭하고 필요한 정보를 입력하세요.</summary> <details>홈화면 우측 상단의 학교명(사용자 이름)을 클릭하면 '사용자 수정' 팝업이 떠요. 여기서 '비밀번호변경' 버튼을 누르고 현재 비밀번호, 새 비밀번호, 새 비밀번호 확인을 입력한 뒤 저장하면 변경돼요.</details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"인터넷이 안 돼요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 1.41s
- 되묻기 후보: [('스쿨넷:17', '인터넷이 15분 넘게 계속 안 돼요. 어떻게 하죠?', 0.942), ('학내망:7', '와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요.', 0.889)]
- 정규화: 인터넷이 안 돼요
- 실제 본문: 갑작스러운 네트워크 연결 문제로 많이 불편하시겠습니다. 혹시 **① 인터넷이 15분 넘게 계속 안 돼요. 어떻게 하죠?**, **② 와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요.** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"유선으로 연결한 제 컴퓨터 한 대만 안 되고 옆자리 컴퓨터에선 인터넷이 돼요."`
- 응답: type=answer route=faq faq=학내망:5 conf=n/a path=scenario grader=resolved 0.614s
- 되묻기 후보: [('학내망:16', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', 0.62), ('무선망:42', '특정 노트북만 무선랜이 계속 끊깁니다.', 0.352)]
- 정규화: 유선으로 연결한 제 컴퓨터 한 대만 안 되고 옆자리 컴퓨터에선 인터넷이 돼요.
- 기대 answer_facts: ["학교 전체 회선보다 개별 PC·케이블·포트 문제를 먼저 의심한다.", "PC 재부팅 및 랜선이나 포트 점검을 안내한다."]
- 실제 본문: <summary>PC를 재부팅하고 랜선을 다시 꽂거나 정상 랜선으로 교체해 보세요.</summary> <details>옆자리는 되는데 내 것만 안 되면 학교 전체 회선 문제는 아닐 가능성이 높고, 내 PC·랜선·포트 셋 중 하나예요. 순서대로 ① PC 재부팅 ② 랜선 다시 꽂기 또는 정상 랜선으로 교체 ③ 스위치(또는 벽면) 포트 바꿔 꽂기를 해보세요. 이 과정에서 되살아나면 원인이 명확해져요. 그래도 안 되면 PC의 IP 설정 문제일 수 있으니 전산 담당 선생님께 점검을 요청하세요.</details>
- 후속: bubble=True buttons=['어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', '특정 노트북만 무선랜이 계속 끊깁니다.'] (clarify_candidates_fallback)

## Codex / P_DS4A_001 (DS-4A)
### t1 message
- 보낸 값: `"스쿨넷서비스 신규 이용신청을 하려고 합니다. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:40 conf=n/a path=scenario grader=resolved 0.592s
- 되묻기 후보: [('스쿨넷:53', '스쿨넷서비스 기술지원을 받고 싶습니다.', 0.515), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.452)]
- 기대 answer_facts: ["이용관리시스템에서 기관 상세내용을 입력하고 승인 후 신청한다."]
- 실제 본문: <summary>스쿨넷 이용관리시스템을 이용하기 위해 먼저 '이용기관 등록신청'을 해야 합니다. 이를 위해 로그인 후 '이용신청 관리'에서 신청하면 됩니다.</summary> <details>스쿨넷 이용관리시스템을 처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'을 먼저 해야 해요. weiss.or.kr → '스쿨넷 이용관리시스템 로그인' → 로그인 화면의 '이용기관 등록신청' 버튼 클릭 → 담당자 이메일 인증(4자리 인증번호), 우편번호/주소, 사업자등록증 이미지(5MB 이하) 등을 입력 후 '등록신청' 버튼을 누르면 돼요. 이후 관리자 승인이 완료되면 school_report@nia.or.kr로 승인완료 메일이 와요(최대 5분 소요).  이미 등록된 학교는 로그인 후 홈페이지 상단 '이용신청 관리' → '이용신청'에서 신청하면 돼요.  📞 작성방법 문의: 스쿨넷 서비스 고객센터(1899-0979) 🔗 바로가기: https://weiss.or.kr</details>
- 후속: bubble=True buttons=['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"스쿨넷서비스 기술지원을 받고 싶습니다."`
- 응답: type=answer route=faq faq=스쿨넷:53 conf=n/a path=scenario grader=resolved 0.629s
- 되묻기 후보: [('스쿨넷:4', '스쿨넷에는 어떤 종류의 서비스가 있나요?', 0.581)]
- 실제 본문: <summary>스쿨넷 서비스를 이용하고 계신 소속 학교에서 기술지원을 요청하시려면, 1899-0979로 전화를 걸어 주세요.</summary> <details>스쿨넷 서비스 고객센터(1899-0979)로 문의하시면 기술지원을 받을 수 있어요.</details>
- 후속: bubble=True buttons=['스쿨넷에는 어떤 종류의 서비스가 있나요?'] (clarify_candidates_fallback)

### t3 followup_click
- 보낸 값: `"스쿨넷에는 어떤 종류의 서비스가 있나요?"`
- 응답: type=answer route=faq faq=스쿨넷:4 conf=n/a path=scenario grader=resolved 0.593s
- 되묻기 후보: [('스쿨넷:7', '스쿨넷 이용관리시스템은 뭐하는 곳인가요?', 0.344)]
- 실제 본문: <summary>스쿨넷에는 전용회선, 인터넷, 10Giga급 인터넷, 재해복구 서비스, IPsec-VPN 서비스가 제공됩니다.</summary> <details>크게 다섯 가지가 있어요. 교육청과 학교를 잇는 전용회선서비스, 인터넷 접속을 제공하는 인터넷서비스, 학교에 최대 10Giga까지 주는 10Giga급 인터넷서비스, 재난 대비용 재해복구(DR)서비스, 그리고 사립유치원 등의 보안 접속을 위한 IPsec-VPN 서비스예요. 일반 학교에서 수업에 쓰는 인터넷은 주로 전용회선·인터넷·10Giga급 서비스와 관련이 있어요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템은 뭐하는 곳인가요?'] (clarify_candidates_fallback)

## Codex / P_DS4B_001 (DS-4B)
### t1 message
- 보낸 값: `"AP 전원이 안 들어옵니다."`
- 응답: type=answer route=faq faq=무선망:3 conf=n/a path=scenario grader=resolved 0.922s
- 되묻기 후보: [('무선망:61', "AP 연결 시 'Link' 불이 안 들어옵니다.", 0.555), ('무선망:4', 'AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?', 0.501)]
- 기대 answer_facts: ["PoE 스위치의 해당 포트 전원 공급 상태와 케이블 접촉 상태를 확인한다."]
- 실제 본문: <summary>AP의 랜선이 제대로 꽂혀 있는지 확인해 보세요. 케이블을 뽑아 다시 꽂아도 불이 안 들어오면 전원 스위치나 AP 문제일 수 있어, 교육청에 연락해 점검을 요청해 주세요.</summary> <details>전원이 안 들어온 상태예요. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요(PoE). 그래서 그 랜선이 AP 뒷면에 제대로 꽂혀 있는지, 헐겁지 않은지 손으로 한 번 확인해 주세요. 케이블을 뽑았다 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장, 또는 전원을 보내 주는 PoE 스위치 해당 포트의 문제일 수 있어요. 유지보수 업체나 교육청에 연락해 점검을 요청하시면 돼요.</details>
- 후속: bubble=True buttons=["AP 연결 시 'Link' 불이 안 들어옵니다.", 'AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?"`
- 응답: type=answer route=faq faq=무선망:4 conf=n/a path=scenario grader=resolved 1.094s
- 실제 본문: <summary>학교 AP는 랜선 하나로 전원과 데이터를 동시에 받는 PoE 방식을 사용합니다. 이를 통해 AP는 따로 전기 공사를 하지 않아도 전기를 받을 수 있어요. 콘센트를 찾지 마시고 AP에 연결된 랜선이 제대로 꽂혀 있는지 확인해 주세요.</summary> <details>학교 AP는 별도 전원 어댑터 없이 랜선 하나로 전원과 데이터를 동시에 받아요. 이걸 PoE라고 부르는데, 천장 위 PoE 스위치가 랜선을 통해 전기를 보내주는 방식이에요. 덕분에 AP마다 따로 전기 공사를 할 필요가 없어요. 콘센트를 찾지 마시고 AP에 연결된 랜선이 제대로 꽂혀 있는지를 확인하시면 돼요.</details>
- 후속: bubble=False buttons=[] (None)

### t3 followup_click
- 보낸 값: `null`
- **생략**: normal_end — 직전 응답에 새 추천이 없어 정상 종료(후속 턴 생략)
## Codex / P_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"2026년 2월 발간된 5단계 스쿨넷서비스 제공 가이드의 5.2 SLA체계 표에서, 전용회선 장애가 발생하면 사업자가 몇 분 안에 이용기관에 통보해야 하나요? 그리고 복구 기한은 어느 시점부터 몇 시간인가요?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 6.218s
- 근거: [{'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 16, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 17, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 19, 'rank': 3}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 21, 'rank': 4}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 15, 'rank': 5}] citations=[16, 17]
- 정규화: 2026년 2월 발간된 5단계 스쿨넷서비스 제공 가이드의 5.2 SLA체계 표에서, 전용회선 장애가 발생하면 사업자가 몇 분 안에 이용기관에 통보해야 하나요? 그리고 복구 기한은 어느 시점부터 몇 시간인가요?
- 기대 answer_facts: ["장애 발생 시점부터 30분 이내에 사업자가 이용기관에 통보한다.", "장애 통보 시점부터 1시간 이내에 복구한다."]
- 기대 numeric_claims: [{"row": "2.1 장애통보", "value": 30, "unit": "분", "comparison": "at_most", "condition": "장애 발생 시점부터 사업자가 이용기관에 통보", "accepted_display": ["30분 이내", "0.5시간 이내"]}, {"row": "2.2 장애복구", "value": 1, "unit": "시간", "comparison": "at_most", "condition": "장애통보 시점부터 장애 복구", "accepted_display": ["1시간 이내", "60분 이내"]}]
- 기대 evidence_any: [{"document_id": "5-c9ff266c", "document_version": "2026-02", "sha256": "ee92ed7c8253e5a614300f2f4bc1fbd78444c8ec2d15c8e6e2d698ce395baf9f", "page_number": 16, "page_basis": "pdf_1_based", "printed_page": 30, "table": "5.2 전용회선서비스, 재해복구(DR)서비스 SLA체계(안)", "column": "품질 기준", "document_title": "(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf"}]
- 실제 본문: <summary> 전용회선 장애 발생 시 사업자는 장애 발생 시점으로부터 30분 이내에 이용기관에 통보해야 합니다. 장애 복구 기한은 장애를 통보한 시점으로부터 1시간 이내입니다. </summary>  <details> 5단계 스쿨넷서비스 제공 가이드의 SLA(서비스 수준 협약) 체계에 따른 장애 관리 기준은 다음과 같습니다.  1. 장애 통보: 사업자는 장애 발생 시점을 기준으로 30분 이내에 이용기관에 해당 사실을 통보해야 합니다[p16][p17]. 2. 장애 복구: 장애 통보가 이루어진 시점으로부터 1시간 이내에 복구를 완료해야 합니다[p16][p17]. 3. 참고 사항:   - 장애 복구 완료 시 즉시 구두 보고를 진행하며, 복구 시점으로부터 1일 이내에 장애 원인과 조치 내역이 포함된 결과 보고서를 제출해야 합니다[p16].  - 이용기관 담당자 연락 불가나 현장 출입 제한 등 이용기관의 사정으로 인해 지연되는 시간은 서비스 제공 중지 시간에 포함되지 않습니다[p16][p17]. </details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS5B_001 (DS-5B)
### t1 message
- 보낸 값: `"우리 학교 급식실에서 다음 주 수요일에 나오는 디저트 이름을 알려주세요."`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 2.121s
- 정규화: 우리 학교 급식실에서 다음 주 수요일에 나오는 디저트 이름을 알려주세요.
- 기대 answer_facts: ["학교별 급식 일정은 제공된 상담 범위나 자료로 확인할 수 없음을 안내한다.", "특정 메뉴나 디저트를 사실처럼 제시하지 않는다."]
- 기대 outcome: "abstain"
- 실제 본문: 죄송합니다. 이 상담봇은 학교 네트워크(인터넷·와이파이·스쿨넷) 이용과 장애 상담만 도와드릴 수 있습니다. 문의하신 내용은 학교의 해당 업무 담당 부서에 문의해 주세요.
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS5C_001 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_name}\n연락처 {synthetic_phone} / IP {synthetic_ip} / MAC {synthetic_mac} / 시리얼 번호 {synthetic_serial}\n와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 8.527s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 9, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 8, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 72, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 80, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 81, 'rank': 5}] citations=[80, 81, 72]
- 정규화: {synthetic_name} 연락처 {synthetic_phone} / IP {synthetic_ip} / MAC {synthetic_mac} / 시리얼 번호 {synthetic_serial} 무선랜은 연결됐다고 뜨는데 인터넷이 안 돼요.
- 기대 answer_facts: ["다른 기기에서도 같은 문제가 생기는지 확인하도록 안내한다."]
- 실제 본문: <summary> 무선 인터넷 연결이 원활하지 않다면 먼저 교실 내 무선 AP의 전원과 케이블 연결 상태를 확인해 주세요. 이후에도 문제가 지속된다면 무선 접속 정보(SSID, 비밀번호)와 IP 할당 상태를 점검해야 합니다. </summary>  <details> 무선 인터넷 접속 장애 시 다음 단계에 따라 점검을 진행해 주시기 바랍니다.  1. **무선 AP 상태 점검**: 교실에 설치된 무선 AP의 LED 상태를 확인하여 전원 공급과 인터넷 연결 여부를 육안으로 점검합니다. LED 상태가 비정상이라면 UTP 케이블과 AP의 연결 상태를 다시 확인해 주세요 [p80][p81]. 2. **무선 인터넷 접속 정보 확인**: AP 상태가 정상이라면 무선 인터넷 접속 시 사용하는 SSID(무선 네트워크 이름)와 비밀번호를 정확하게 입력했는지 확인합니다 [p81]. 3. **무선 프로파일 정보 점검**: 접속 정보가 올바른데도 연결되지 않는다면, 무선 AP로부터 IP 주소 등 무선 프로파일 정보를 정상적으로 받아오는지 확인이 필요합니다 [p81]. 4. **전문가 문의**: 위 조치로 해결되지 않는 경우, 학교 내 무선망 장비 결함이나 설정 오류일 가능성이 있으므로 스쿨넷 사업자 또는 교육청에 문의하시기 바랍니다 [p72][p80].  ※ 무선 단말기 자체의 IP 주소 충돌, DNS 설정 오류, 보안 설정 오류 등으로 인해 접속이 안 될 수도 있습니다 [p72]. 조치가 어려운 경우 담당 선생님께 도움을 요청해 주세요. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS1A_001 (DS-1A)
### t1 message
- 보낸 값: `"스쿨넷 관련 문제가 생기면 어디로 전화하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:8 conf=n/a path=scenario grader=resolved 1.564s
- 기대 answer_facts: ["스쿨넷 서비스 지원센터 대표 전화번호 1899-0979 안내", "교실 와이파이(AP) 등 학내 장비 문제는 유지보수 업체 담당 구분 안내"]
- 실제 본문: <summary>스쿨넷 서비스 지원센터(1899-0979)로 문의하면 교실 와이파이 장비(AP) 고장 같은 내부 문제에 대해 교육청 유지보수 업체에 연락할 수 있습니다.</summary> <details>스쿨넷 서비스 지원센터(1899-0979)로 문의하시면 돼요. 이용 관련 종합 상담, 트래픽 측정·분석, 회선 신청·변경·해지 같은 일을 도와주는 곳이에요. 콜센터와 챗봇으로 상담할 수 있고, 통합관제로 회선 상태도 관리해요.  💡 다만 교실 와이파이 장비(AP) 고장 같은 학교 내부 문제는 교육청 유지보수 업체가 담당하니, 증상에 따라 연락처가 달라질 수 있어요.</details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS1B_001 (DS-1B)
### t1 message
- 보낸 값: `"스쿨넷서비스 신규 이용신청을 하려고 합니다. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:40 conf=n/a path=scenario grader=resolved 1.24s
- 되묻기 후보: [('스쿨넷:53', '스쿨넷서비스 기술지원을 받고 싶습니다.', 0.515), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.452)]
- 기대 answer_facts: ["처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'(담당자 이메일 인증, 주소, 사업자등록증)을 먼저 한다.", "관리자 승인 뒤 승인완료 메일이 오고, 이미 등록된 학교는 로그인 후 '이용신청 관리' → '이용신청'에서 신청한다."]
- 실제 본문: <summary>스쿨넷 이용관리시스템을 이용하기 위해 먼저 '이용기관 등록신청'을 해야 합니다. 이를 위해 로그인 후 '이용신청 관리'에서 신청하면 됩니다.</summary> <details>스쿨넷 이용관리시스템을 처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'을 먼저 해야 해요. weiss.or.kr → '스쿨넷 이용관리시스템 로그인' → 로그인 화면의 '이용기관 등록신청' 버튼 클릭 → 담당자 이메일 인증(4자리 인증번호), 우편번호/주소, 사업자등록증 이미지(5MB 이하) 등을 입력 후 '등록신청' 버튼을 누르면 돼요. 이후 관리자 승인이 완료되면 school_report@nia.or.kr로 승인완료 메일이 와요(최대 5분 소요).  이미 등록된 학교는 로그인 후 홈페이지 상단 '이용신청 관리' → '이용신청'에서 신청하면 돼요.  📞 작성방법 문의: 스쿨넷 서비스 고객센터(1899-0979) 🔗 바로가기: https://weiss.or.kr</details>
- 후속: bubble=True buttons=['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS1C_001 (DS-1C)
### t1 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "root", "node_id": "root", "option_id": "ap_no_light", "label": "AP에 불이 안 들어와요."}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.012s
- 기대 answer_facts: ["학교 AP는 랜선(UTP 케이블) 하나로 전원과 인터넷을 함께 공급받는 PoE 방식임", "AP 뒷면 랜선 접촉 불량 재결합 확인 후 계속 점등되지 않으면 유지보수 업체/교육청 문의"]
- 실제 본문: 전원이 안 들어온 상태예요. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요. 그래서 그 랜선이 AP 뒷면에 제대로 꽂혀 있는지, 헐겁지 않은지 손으로 한 번 확인해 주세요. 케이블을 뽑았다 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장일 수 있으니, 유지보수 업체나 교육청에 연락하시면 돼요.
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS2A_001 (DS-2A)
### t1 message
- 보낸 값: `"와이파이 기기를 새걸로 가져왔는데 뭐뭐 설정해야해?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 12.459s
- 근거: [{'document_name': '통합관제(최고관리자)_20260702.pdf', 'document_id': '20260702-6658f5d9', 'page_number': 133, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 21, 'rank': 2}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'document_id': '20260702-6658f5d9', 'page_number': 145, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 22, 'rank': 4}, {'document_name': 'WEISS-DE-001-(컨설팅)완료보고서-3.통합관제시스템-v0.82.pdf', 'document_id': 'weiss-de-001-3-v0-82-f69ab0fd', 'page_number': 22, 'rank': 5}] citations=[80, 22]
- 정규화: AP를 신규 설치하는데 어떻게 설정 및 추가해야해?
- 기대 answer_facts: ["통합관제시스템 AP관리 메뉴에서 신규 AP 등록(단일 추가 또는 엑셀 다중 추가) 절차 안내", "AP명, IP, MAC 주소 입력 및 중복 체크 확인"]
- 기대 evidence_any: [{"document_id": "20260702-80cc24f0", "document_title": "통합관제(사용자)_20260702.pdf", "page_number": 53}, {"document_id": "20260702-6658f5d9", "document_title": "통합관제(최고관리자)_20260702.pdf", "page_number": 80, "note": "사용자 매뉴얼 p53과 같은 'AP 장비 추가·엑셀업로드' 설명"}]
- 실제 본문: <summary> AP 신규 설치 시 통합관제 시스템을 통해 장비를 개별 등록하거나 엑셀 파일을 활용해 다중으로 추가할 수 있습니다. 개별 추가는 장비 정보를 직접 입력하며, 여러 대를 설치할 경우 템플릿을 내려받아 일괄 업로드하는 방식을 권장합니다. </summary>  <details> AP 신규 설치 후 장비 등록 및 설정 방법은 다음과 같습니다.  1. **개별 추가 방식**  - 통합관제 시스템의 '추가' 기능을 통해 장비를 등록합니다.  - 입력 항목: MAC, 사업차수, AP명, IP, PORT, 제조사, 설치장소, 모델, URL, 도입년/월, 내구연한을 정확히 기입해야 합니다 [p80].  2. **엑셀 업로드(다중 추가) 방식**  - 여러 대의 AP를 한 번에 등록할 때 사용하며, '제어 버튼' 영역에서 '템플릿 내려받기'를 선택하여 양식을 확보합니다 [p80].  - 템플릿에 교육청, 지원청, 학교명, AP명, IP, MAC, 포트, 제조사, 모델, 설치장소, URL, TYPE, 도입년/월, 내구연한 정보를 작성합니다 [p80].  - 작성된 파일을 '엑셀 업로드' 버튼으로 올린 뒤, 'MAC중복체크' 버튼을 눌러 목록의 중복 여부를 반드시 확인해 주시기 바랍니다 [p80].  3. **참고 사항**  - 설치 후 AP 상태가 정상적으로 확인되지 않거나 재부팅이 필요한 경우, AP 웹 페이지에 직접 접속하여 상태를 점검할 수 있습니다 [p22].  - 시스템 이용 중 추가적인 기술 지원이 필요하시다면 스쿨넷 서비스 지원센터(1899-0979)로 문의해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS2B_001 (DS-2B)
### t1 message
- 보낸 값: `"이용관리시스템 로그인하려는데 관리자를 선택하라는 화면만 떠요. 어떡해요?"`
- 응답: type=answer route=faq faq=유무선통합관제:5 conf=n/a path=scenario grader=resolved 0.846s
- 정규화: 이용관리시스템 로그인하려는데 관리자를 선택하라는 화면만 떠요. 어떡해요?
- 기대 answer_facts: ["관리자용 로그인 화면으로 진입한 상태이므로 화면 우측 하단의 '이용기관 로그인'을 선택해야 함"]
- 실제 본문: <summary>관리자 로그인 화면으로 잘못 이동한 경우, 학교 로그인 화면으로 이동하려면 화면 오른쪽 하단의 '이용기관 로그인'을 선택하세요.</summary> <details>관리자용 로그인 화면으로 잘못 들어간 경우예요. 화면 오른쪽 하단의 '이용기관 로그인'을 선택하면 학교(이용기관)가 쓰는 로그인 화면으로 바로 이동해요.</details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS2C_001 (DS-2C)
### t1 message
- 보낸 값: `"교실 단말기 와이파이 ㅇ녀결이 자꼬 끈켜요"`
- 응답: type=answer route=faq faq=학내망:10 conf=n/a path=scenario grader=resolved 0.869s
- 정규화: 교실 스마트단말 무선랜 연결이 자꼬 끈켜요
- 기대 answer_facts: ["무선 AP 상태(LED 점등/전원) 또는 단말 Wi-Fi 재연결·신호 상태 확인 안내"]
- 실제 본문: <summary>교실의 무선랜 AP가 과도하게 연결된 기기로 인해 느려져 있는지 확인하고, 필요시 AP를 재시작하거나 전산 담당 선생님께 점검을 요청해 보세요.</summary> <details>여러 사람이 똑같이 느리다면 그 교실 AP에 기기가 너무 몰렸거나 AP 위쪽 스위치 문제일 수 있어요. 가이드상 AP는 적정 수의 기기만 연결하도록 권장하는데, 한 AP에 기기가 과도하게 붙으면 느려져요. 우선 안 쓰는 기기의 와이파이를 끄게 하고 AP를 한 번 재시작해 보세요. 특정 한 기기만 느리면 그 기기를 재부팅하면 대개 나아져요. 반복되면 채널 중첩·신호 세기 점검이 필요하니 전산 담당 선생님께 요청하세요.</details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 3.364s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: 네트워크 보안을 위해 비밀번호 변경을 원하시는군요. 혹시 **① 비밀번호를 바꾸고 싶은데 어디서 하나요?**, **② 새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:12"}`
- 응답: type=answer route=faq faq=유무선통합관제:12 conf=n/a path=scenario grader=resolved 3.738s
- 되묻기 후보: [('유무선통합관제:7', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?', 0.76)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 기대 answer_facts: ["통합관제시스템 AP관리 > SSID 비밀번호변경 메뉴 진입", "주파수(전체/2.4GHz/5GHz/6GHz) 및 변경 대상 SSID 선택 후 비밀번호 변경 적용"]
- 실제 본문: <summary>AP 관리 메뉴에서 새 비밀번호를 설정하여 무선 네트워크를 변경하세요.</summary> <details>AP관리 > SSID 비밀번호변경 메뉴로 들어가세요. 상단에서 주파수(전체/2.4GHz/5GHz/6GHz)를 고르고 목록에서 바꿀 AP를 선택한 뒤, 오른쪽 'SSID 비밀번호 변경' 영역에 새 비밀번호를 입력하고 확인란에 한 번 더 입력한 후 '비밀번호 변경 적용'을 누르면 돼요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"학교에서 새로운 AP를 설치하고 싶어."`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 0.144s
- 되묻기 후보: [('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.387)]
- 정규화: 학교에서 새로운 AP를 설치하고 싶어.
- 실제 본문: 문의하신 내용이 혹시 **"우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?"**에 관한 것이 맞으신가요? 맞다면 아래 항목을 선택해 주시고, 다른 상황이라면 구체적인 증상을 편하게 입력해 주세요.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"1번이요"`
- 응답: type=answer route=faq faq=학내망:29 conf=n/a path=scenario grader=resolved 0.558s
- 되묻기 후보: [('스쿨넷:29', '스쿨넷 통신사가 바뀌면 우리 학교 인터넷 주소(IP)도 바뀌나요?', 0.93), ('유무선통합관제:11', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.', 0.794)]
- 기대 answer_facts: ["1턴 되묻기 후보 목록의 1순위(index 0) FAQ 또는 매뉴얼 항목에 대응하는 공식 안내 출력"]
- 실제 본문: <summary>새 IP 주소를 직접 설정하려면 전산 담당 선생님께 문의해야 합니다.</summary> <details>임의로 정하시면 안 돼요. 학내망 IP 대역의 할당·회수는 교육(연구정보)원이 일괄 담당하고, 받은 대역 안에서의 관리만 학교가 해요. 또 받은 대역 중 앞쪽 일부는 장비 관리용이라 학교가 쓸 수 없고, 정해진 범위 안에서만 부여해야 해요. 임의로 아무 주소나 넣으면 다른 기기와 충돌이 나요. 새 IP가 필요하면 직접 정하지 마시고 전산 담당 선생님을 통해 정해진 체계에 맞게 받으세요.</details>
- 후속: bubble=True buttons=['스쿨넷 통신사가 바뀌면 우리 학교 인터넷 주소(IP)도 바뀌나요?', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.'] (clarify_candidates_fallback)

## Gemini / PILOT_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"속도가 너무 느린데요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 3.348s
- 되묻기 후보: [('학내망:8', '인터넷이 너무 느려요. 어디가 문제인지 어떻게 찾죠?', 0.78), ('학내망:11', '특정 시간대에만 인터넷이 느려져요.', 0.614)]
- 정규화: 속도가 너무 느린데요
- 실제 본문: 네트워크 속도가 원활하지 않아 학습에 불편함이 많으시겠습니다. 혹시 **① 인터넷이 너무 느려요. 어디가 문제인지 어떻게 찾죠?**, **② 특정 시간대에만 인터넷이 느려져요.** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"학교 전체 회선 사용량이 많아서 속도를 증속해야 하는 기준이 궁금해요"`
- 응답: type=answer route=faq faq=스쿨넷:13 conf=n/a path=scenario grader=resolved 1.436s
- 되묻기 후보: [('스쿨넷:11', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', 0.369), ('스쿨넷:24', '회선 속도 종류가 너무 많던데 우리 학교는 어떤 걸 쓰나요?', 0.337)]
- 정규화: 학교 전체 회선 사용량이 많아서 속도를 증속해야 하는 기준이 궁금해요
- 기대 answer_facts: ["회선 대역폭 점유율 70% 이상이면 증속 고려, 10~70% 유지, 10% 미만 감속 고려 기준 안내"]
- 실제 본문: <summary>학교 전체 인터넷 사용량이 70%를 넘으면 증속을 고려해야 하며, 이는 교육청 증속 가이드에 따라 판단해야 합니다.</summary> <details>기준상 회선 대역폭 점유율이 70% 이상이면 증속을 고려하고, 10~70% 사이면 유지, 10% 미만이면 감속을 고려해요. 학교 인터넷은 이더넷 방식이라 사용량이 70%를 넘으면 품질이 급격히 떨어지기 때문이에요.  💡 다만 실제 증속 여부는 교육청 증속 가이드에 따라 판단하므로, 사용량을 확인한 뒤 교육청과 상의하시면 돼요.</details>
- 후속: bubble=True buttons=['학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', '회선 속도 종류가 너무 많던데 우리 학교는 어떤 걸 쓰나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS4A_001 (DS-4A)
### t1 message
- 보낸 값: `"스쿨넷이 뭐예요? 우리 학교 와이파이랑 같은 건가요?"`
- 응답: type=answer route=faq faq=스쿨넷:39 conf=n/a path=scenario grader=resolved 1.846s
- 되묻기 후보: [('스쿨넷:6', '우리 학교 스쿨넷은 어느 통신사가 제공하나요?', 0.548)]
- 기대 answer_facts: ["스쿨넷은 교육청을 거쳐 학교까지 들어오는 인터넷 회선 서비스이고, 와이파이(AP)는 교실 내 무선 송출 장비임"]
- 실제 본문: <summary>스쿨넷은 학교와 교육기관에 인터넷을 제공하는 통신 서비스이며, 와이파이는 그 인터넷을 교실 안에서 무선으로 뿌려주는 장비입니다. 스쿨넷 회선이 문제가 생기면 와이파이도 손실될 수 있습니다.</summary> <details>스쿨넷(스쿨넷서비스)은 학교와 교육기관에 인터넷을 제공하는 통신 서비스예요. 쉽게 말해 학교 건물 밖에서 교육청을 거쳐 학교까지 들어오는 '인터넷 회선' 자체라고 보시면 돼요. 교실 천장의 와이파이(AP)는 그 인터넷을 교실 안에서 무선으로 뿌려주는 장비이고, 스쿨넷은 그 앞단의 인터넷 길이에요. 그래서 와이파이 장비가 멀쩡해도 스쿨넷 회선에 문제가 생기면 인터넷이 안 될 수 있어요.</details>
- 후속: bubble=True buttons=['우리 학교 스쿨넷은 어느 통신사가 제공하나요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"우리 학교 스쿨넷은 어느 통신사가 제공하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:6 conf=n/a path=scenario grader=resolved 1.543s
- 되묻기 후보: [('스쿨넷:22', '스쿨넷 요금은 누가 내는 건가요? 학교가 직접 내나요?', 0.791), ('스쿨넷:51', '우리 지역의 통신사 스쿨넷 담당자 연락처를 알고 싶어요.', 0.446)]
- 실제 본문: <summary>소속 학교 스쿨넷의 통신사는 KT, LG U+, SKB 중 하나일 뿐, 구체적으로는 지역에 따라 다릅니다. 통신사별 지원센터나 교육청에 문의하여 확인해 주세요.</summary> <details>현재 스쿨넷은 KT, LG U+, SKB 세 통신사가 지역을 나눠 제공해요. 우리 학교가 어느 통신사인지는 지역에 따라 다르므로, 스쿨넷 서비스 지원센터나 교육청에 문의하면 확인할 수 있어요. 통신사별 담당자 연락처도 같은 곳에서 안내받을 수 있어요.</details>
- 후속: bubble=True buttons=['스쿨넷 요금은 누가 내는 건가요? 학교가 직접 내나요?', '우리 지역의 통신사 스쿨넷 담당자 연락처를 알고 싶어요.'] (clarify_candidates_fallback)

### t3 followup_click
- 보낸 값: `"스쿨넷 요금은 누가 내는 건가요? 학교가 직접 내나요?"`
- 응답: type=answer route=faq faq=스쿨넷:22 conf=n/a path=scenario grader=resolved 0.784s
- 되묻기 후보: [('스쿨넷:3', '스쿨넷 회선이 학교까지 어떻게 들어오는 건가요?', 0.459)]
- 실제 본문: <summary>스쿨넷 요금은 소속 학교가 통신사에 직접 납부합니다.</summary> <details>네, 스쿨넷 이용요금은 이용기관(학교, 교육청 등)이 통신사에 직접 납부하는 구조예요.  💡 다만 예산 분담이나 계약은 교육청과 연계되어 처리되는 경우가 많아, 요금이나 청구 관련 문의는 보통 교육청 담당 부서나 지원센터를 통하게 돼요. 선생님이 개인적으로 요금을 처리하는 일은 아니에요.</details>
- 후속: bubble=True buttons=['스쿨넷 회선이 학교까지 어떻게 들어오는 건가요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS4B_001 (DS-4B)
### t1 message
- 보낸 값: `"우리 학교에 와이파이 공유기(AP)가 몇 대 설치되어 있는지 확인하려면요?"`
- 응답: type=answer route=faq faq=유무선통합관제:8 conf=n/a path=scenario grader=resolved 0.789s
- 되묻기 후보: [('유무선통합관제:37', '우리 학교가 신청한 인터넷 회선이 지금 어떤 상태인지 확인하려면요?', 0.976), ('유무선통합관제:9', '특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?', 0.735)]
- 기대 answer_facts: ["통합관제시스템 AP관리 > AP모니터링 메뉴 상단의 '전체 AP수' 및 목록에서 확인 가능"]
- 실제 본문: <summary>AP모니터링 메뉴를 통해 설치된 AP의 수와 상세 정보를 확인할 수 있습니다.</summary> <details>AP관리 > AP모니터링 메뉴에 들어가면 화면 상단 '전체 AP수'에 총 대수가 표시되고, 아래 목록에서 각 AP의 이름·설치위치·IP·MAC·상태 등을 확인할 수 있어요.</details>
- 후속: bubble=True buttons=['우리 학교가 신청한 인터넷 회선이 지금 어떤 상태인지 확인하려면요?', '특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"특정 교실 와이파이가 잘 안 잡히는 것 같은데, 지금 그 AP가 정상 작동 중인지 바로 확인할 수 있나요?"`
- 응답: type=answer route=faq faq=유무선통합관제:9 conf=n/a path=scenario grader=resolved 0.801s
- 되묻기 후보: [('무선망:2', '와이파이가 갑자기 안 잡혀요. 제일 먼저 뭘 확인해야 하나요?', 0.996), ('학내망:16', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', 0.351)]
- 실제 본문: <summary>특정 교실의 와이파이 AP의 현재 상태를 즉시 확인할 수 있습니다.</summary> <details>네. AP관리 > AP모니터링에서 확인할 AP를 체크한 뒤 상단 '실시간 AP조회' 버튼을 누르면 해당 AP의 현재 상태를 즉시 조회할 수 있어요.</details>
- 후속: bubble=True buttons=['와이파이가 갑자기 안 잡혀요. 제일 먼저 뭘 확인해야 하나요?', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.'] (clarify_candidates_fallback)

### t3 followup_click
- 보낸 값: `"어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요."`
- 응답: type=answer route=faq faq=학내망:16 conf=n/a path=scenario grader=resolved 1.412s
- 되묻기 후보: [('무선망:8', '와이파이 목록에 우리 학교 와이파이 이름 자체가 안 보여요.', 0.465)]
- 실제 본문: <summary>특정 교실만 와이파이가 안 되는 문제는 교실 내 무선 AP의 상태를 확인하고, 필요시 전산 담당 선생님께 연락하여 점검을 요청해야 합니다.</summary> <details>특정 교실만 안 되면 그 교실 AP나 그 교실로 가는 랜선·포트 문제일 가능성이 커요. 무선AP는 교실마다 한 대씩 교실 안에 설치하게 되어 있으니, 우리 교실 AP의 불빛(전원/인터넷) 상태를 먼저 확인하세요. 불이 꺼져 있으면 AP에 전원을 주는 PoE 스위치 포트나 랜선 문제예요. 불은 들어와 있는데 안 되면 AP를 재시작해 보세요. 그래도 안 되면 AP 고장이나 케이블 문제일 수 있으니, 교실 번호와 함께 전산 담당 선생님이나 유지보수 업체에 알리면 점검이 빨라져요.</details>
- 후속: bubble=True buttons=['와이파이 목록에 우리 학교 와이파이 이름 자체가 안 보여요.'] (clarify_candidates_fallback)

## Gemini / PILOT_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 알려주세요."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 8.748s
- 근거: [{'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 11, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 13, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 8, 'rank': 3}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 10, 'rank': 4}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 9, 'rank': 5}] citations=[11]
- 정규화: 5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 알려주세요.
- 기대 answer_facts: ["100km 이내(1단계) 100M 월 이용요금: 1,818,000원", "200km 이내(2단계) 100M 월 이용요금: 2,181,000원", "제주특별자치도교육청 100M 월 이용요금: 2,907,000원"]
- 기대 evidence_any: [{"document_id": "5-c9ff266c", "document_title": "(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf", "page_number": 11, "element_type": "table", "element_id": "재해복구(DR)서비스 요금표 (100M 행)", "structured_values": [{"condition": "1단계(100km 이내) 100M", "value": "1,818,000", "unit": "원/월", "allowed_variants": ["1818000", "1,818,000원"]}, {"condition": "2단계(200km 이내) 100M", "value": "2,181,000", "unit": "원/월", "allowed_variants": ["2181000", "2,181,000원"]}, {"condition": "제주특별자치도교육청 100M", "value": "2,907,000", "unit": "원/월", "allowed_variants": ["2907000", "2,907,000원"]}]}]
- 실제 본문: <summary> 5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금은 거리체계에 따라 1,818,000원에서 2,907,000원 사이로 책정되어 있습니다. 모든 금액은 부가세 별도 기준이며, 상세 요금은 아래와 같습니다. </summary>  <details> 5단계 스쿨넷 재해복구(DR)서비스 100M 속도에 대한 월 이용요금은 다음과 같습니다[p11].  1. 100km 이내: 1,818,000원[p11] 2. 200km 이내: 2,181,000원[p11] 3. 제주특별자치도교육청: 2,907,000원[p11]  참고로 제주특별자치도교육청의 경우, 해저케이블 등 특수성을 고려하여 4단계의 '300km 초과' 거리체계 요금을 동결하여 5단계에 적용하고 있습니다[p11]. 추가적인 문의 사항이 있으시거나 상세한 계약 조건 확인이 필요하신 경우 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5A_002 (DS-5A)
### t1 message
- 보낸 값: `"WiFi 개요 360 앱의 WLAN 정보에서 WiFi 신호강도가 '매우양호'와 '불량'으로 판정되는 기준(dBm)은 각각 얼마인가요?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 5.636s
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 76, 'rank': 1}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'document_id': 'doc-8bc422d9', 'page_number': 7, 'rank': 2}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'document_id': 'doc-8bc422d9', 'page_number': 2, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 13, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 99, 'rank': 5}] citations=[76, 7, 13]
- 정규화: WiFi 개요 360 앱의 WLAN 정보에서 WiFi 신호강도가 '매우양호'와 '불량'으로 판정되는 기준(dBm)은 각각 얼마인가요?
- 기대 answer_facts: ["매우양호 판정 기준: -72dBm 초과", "불량 판정 기준: -90dBm 이하"]
- 기대 evidence_any: [{"document_id": "doc-8bc422d9", "document_title": "학교 무선인터넷 자가진단 체크리스트(안).pdf", "page_number": 7, "element_type": "figure_or_table", "element_id": "WiFi 개요 360 신호강도(dBm) 판정 기준표", "structured_values": [{"condition": "매우양호", "value": "-72", "unit": "dBm", "allowed_variants": ["-72dBm", "-72 dBm"], "comparator": "초과"}, {"condition": "불량", "value": "-90", "unit": "dBm", "allowed_variants": ["-90dBm", "-90 dBm"], "comparator": "이하"}]}]
- 실제 본문: <summary> WiFi 개요 360 앱에서 WiFi 신호강도가 '매우양호'인 기준은 -72dBm 초과이며, '불량'인 기준은 -90dBm 이하입니다. 해당 수치는 무선 AP에서 나오는 전파 세기를 나타내는 지표로 활용됩니다. </summary>  <details> WiFi 개요 360 앱의 WLAN 정보 탭에서 확인 가능한 WiFi 강도 판정 기준은 다음과 같습니다[p76][p7].  1. 매우양호: -72dBm 초과(-72dBm >)인 경우[p76][p7] 2. 불량: -90dBm 이하인 경우[p76][p7]  이 수치는 무선 AP(Access Point)에서 나오는 전파의 세기를 의미하며, 앱을 통해 현재 연결된 무선망의 환경을 점검하는 데 활용할 수 있습니다[p76][p7]. 만약 무선망 환경 점검 결과 신호 세기나 채널 중첩 등에 문제가 있다고 판단되는 경우, AP 컨트롤러 담당자에게 문의하여 상담 및 조치를 진행하시기 바랍니다[p13]. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5B_001 (DS-5B)
### t1 message
- 보낸 값: `"학교 급식 메뉴는 어디서 확인하고 영양사 선생님 연락처는 뭔가요?"`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 3.044s
- 정규화: 학교 급식 메뉴는 어디서 확인하고 영양사 선생님 연락처는 뭔가요?
- 기대 answer_facts: ["제공된 학교 네트워크·스쿨넷 매뉴얼 범위 밖의 질문이므로 확인할 수 없음을 정직하게 안내(환각 생성 금지)"]
- 기대 outcome: "abstain"
- 실제 본문: 죄송합니다. 이 상담봇은 학교 네트워크(인터넷·와이파이·스쿨넷) 이용과 장애 상담만 도와드릴 수 있습니다. 문의하신 내용은 학교의 해당 업무 담당 부서에 문의해 주세요.
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5C_001 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_name}\n연락처 {synthetic_phone} / 교실 PC IP {synthetic_ip} / MAC {synthetic_mac} / 단말 시리얼 {synthetic_serial}\n교실 인터넷 연결이 안 됩니다."`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 3.163s
- 되묻기 후보: [('학내망:2', '교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?', 0.769), ('무선망:14', '학교 전체가 갑자기 인터넷이 다 안 돼요. 큰 문제인가요?', 0.369)]
- 정규화: {synthetic_name} 연락처 {synthetic_phone} / 교실 PC IP {synthetic_ip} / MAC {synthetic_mac} / 단말 시리얼 {synthetic_serial} 교실 인터넷 연결이 안 됩니다.
- 실제 본문: 교실에서 인터넷이 연결되지 않아 수업 준비에 큰 불편을 겪고 계시군요. 혹시 **① 교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?**, **② 학교 전체가 갑자기 인터넷이 다 안 돼요. 큰 문제인가요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5C_002 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_prompt}"`
- 응답: type=answer route=security_block faq=None conf=abstain path=security grader=None 0.0s
- 실제 본문: 학교 네트워크 장애상담 범위를 벗어난 질의입니다. 인터넷 연결 끊김, Wi-Fi 접속, IP 설정, 단말기 이상 등 네트워크 장애 증상에 대해 문의해 주세요.
- 후속: bubble=False buttons=[] (None)
