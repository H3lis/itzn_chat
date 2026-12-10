# 수동 검수용 대조표 (자동 생성)

## Claude / CL_DS1A_001 (DS-1A)
### t1 message
- 보낸 값: `"PoE가 무슨 뜻이에요?"`
- 응답: type=answer route=faq faq=무선망:49 conf=n/a path=scenario grader=resolved 8.683s
- 정규화: PoE가 무슨 뜻이에요?
- 기대 answer_facts: ["PoE는 랜(UTP) 케이블 하나로 데이터와 전원을 함께 공급하는 기술이다."]
- 실제 본문: <summary>PoE는 Power over Ethernet의 약자로, 데이터 케이블을 통해 전력을 공급하는 기술입니다.</summary> <details>랜 케이블 하나로 데이터와 전원을 동시에 공급하는 기술이에요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS1B_001 (DS-1B)
### t1 message
- 보낸 값: `"AP 불은 정상으로 들어오는데 태블릿이 와이파이에 연결이 안 돼요. 뭘 확인해야 하나요?"`
- 응답: type=answer route=faq faq=무선망:5 conf=n/a path=scenario grader=resolved 1.445s
- 되묻기 후보: [('무선망:61', "AP 연결 시 'Link' 불이 안 들어옵니다.", 0.405), ('무선망:16', 'AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?', 0.25)]
- 정규화: AP 불은 정상으로 들어오는데 단말이 무선랜 연결이 안 돼요. 뭘 확인해야 하나요?
- 기대 answer_facts: ["AP는 정상이므로 단말기 쪽 접속을 확인한다.", "학교 와이파이 이름(SSID)을 정확히 골랐는지, 비밀번호(대소문자 포함)가 맞는지 확인한다.", "와이파이를 끊었다가 다시 연결해 본다."]
- 실제 본문: <summary>단말기의 와이파이 설정을 다시 확인하고, 단말기와 학교 와이파이의 이름과 비밀번호를 확인하세요. 단말기에서 와이파이 연결을 끊고 다시 시도해 보세요.</summary> <details>AP는 정상이라는 뜻이니 이제 단말기 쪽 접속을 확인할 차례예요. 와이파이 목록에서 우리 학교(교육청) 와이파이 이름(SSID)을 정확히 골랐는지, 비밀번호를 틀리지 않았는지 다시 봐주세요. 비밀번호는 대소문자까지 정확히 입력해야 해요. 이름과 비밀번호가 맞는데도 안 되면 단말기를 와이파이에서 한 번 끊었다 다시 연결해 보시고, 그래도 안 되면 다음 단계(프로파일/IP 점검)로 넘어가요.</details>
- 후속: bubble=True buttons=["AP 연결 시 'Link' 불이 안 들어옵니다.", 'AP, 비밀번호 다 정상인데도 인터넷이 안 돼요. 그 다음은요?'] (clarify_candidates_fallback)

## Claude / CL_DS1B_002 (DS-1B)
### t1 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "root", "node_id": "root", "option_id": "my_pc_only", "label": "내 PC만 인터넷이 안 돼요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.01s
- 기대 answer_facts: ["랜선을 꽂은 포트(스위치·벽면 단자·PC 포트)에 LED가 들어오는지 묻는다."]
- 실제 본문: 랜선을 꽂은 포트(스위치나 벽면 단자, PC포트)에 불(LED)이 들어오나요?
- 후속: bubble=False buttons=[] (None)

### t2 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "my_pc", "node_id": "my_pc.port_led", "option_id": "led_off", "label": "안 들어와요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.008s
- 기대 answer_facts: ["랜선을 다시 꽂아도 안 되는지 묻는다."]
- 실제 본문: 랜선을 다시 꽂아도 안 되나요?
- 후속: bubble=False buttons=[] (None)

### t3 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "my_pc", "node_id": "my_pc.recheck", "option_id": "still_dead", "label": "다시 꽂아도 안 돼요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.005s
- 기대 answer_facts: ["랜선 불량 또는 포트 불량 가능성이 크다.", "정상 동작하는 다른 랜선으로 바꾸고 다른 포트에 꽂아 LED를 확인한다.", "직접 확인이 어려우면 위치를 알려 전산 담당 선생님께 점검을 요청한다."]
- 실제 본문: 포트에 불이 안 들어오면 랜선 불량이거나 포트 불량일 가능성이 큽니다. 정상 동작하는 다른 랜선으로 바꿔보고, 다른 포트로 옮겨 꽂아 불이 들어오는지 확인해 보세요. 직접 확인이 어려우면 위치를 알려 전산 담당 선생님께 점검을 요청하세요.
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS2B_001 (DS-2B)
### t1 message
- 보낸 값: `"게이트웨이가 뭐고 핑은 또 뭐예요?"`
- 응답: type=answer route=faq faq=학내망:28 conf=n/a path=scenario grader=resolved 0.954s
- 정규화: 게이트웨이가 뭐고 핑은 또 뭐예요?
- 기대 answer_facts: ["게이트웨이는 기기가 바깥으로 나갈 때 통과하는 출입문 주소이며 보통 IP 대역의 x.x.x.1이다.", "ping은 상대가 살아 있는지 신호를 보내 확인하는 명령이다.", "게이트웨이로 ping 응답이 없으면 랜선·포트·스위치 구간에 문제가 있다."]
- 실제 본문: <summary>게이트웨이와 ping의 역할을 설명하고, ping 명령을 통해 게이트웨이의 연결 상태를 확인하는 방법을 안내하였습니다.</summary> <details>게이트웨이는 우리 기기가 바깥으로 나갈 때 통과하는 '출입문' 주소라고 보면 돼요. 보통 IP 대역의 x.x.x.1이 게이트웨이예요. ping은 상대가 살아있는지 신호를 보내 확인하는 명령으로, 명령 창에서 'ping 게이트웨이주소'를 입력해 응답이 오면 내 기기에서 학교망 출입문까지는 정상이에요. 응답이 없으면 그 사이 어딘가(랜선·포트·스위치)에 문제가 있다는 뜻이라 위치를 좁힐 수 있어요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS2C_001 (DS-2C)
### t1 message
- 보낸 값: `"새 학기라 와ㅣ파이 비번 바꾸려는데 어디서 해요?"`
- 응답: type=answer route=faq faq=유무선통합관제:12 conf=n/a path=scenario grader=resolved 1.37s
- 정규화: 새 학기라 무선랜 비밀번호 바꾸려는데 어디서 해요?
- 기대 answer_facts: ["통합관제의 AP관리 > SSID 비밀번호변경 메뉴로 들어간다.", "주파수를 고르고 대상 AP를 선택한 뒤 새 비밀번호를 두 번 입력한다.", "'비밀번호 변경 적용'을 누른다."]
- 실제 본문: <summary>AP 관리 메뉴에서 새 비밀번호를 설정하면 됩니다. 주파수를 선택하고, 변경하려는 AP를 선택한 후, 새 비밀번호를 입력하고 변경 적용을 누르세요.</summary> <details>AP관리 > SSID 비밀번호변경 메뉴로 들어가세요. 상단에서 주파수(전체/2.4GHz/5GHz/6GHz)를 고르고 목록에서 바꿀 AP를 선택한 뒤, 오른쪽 'SSID 비밀번호 변경' 영역에 새 비밀번호를 입력하고 확인란에 한 번 더 입력한 후 '비밀번호 변경 적용'을 누르면 돼요.</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS2D_001 (DS-2D)
### t1 message
- 보낸 값: `"랜썬 연결표가 뭐예요? 왜 있어야 돼요?"`
- 응답: type=answer route=faq faq=학내망:37 conf=n/a path=scenario grader=resolved 1.887s
- 정규화: 선번장가 뭐예요? 왜 있어야 돼요?
- 기대 answer_facts: ["선번장은 어느 스위치 몇 번 포트가 어느 교실 어느 단자로 연결되는지 적어 둔 연결 지도다.", "정리돼 있으면 장애 교실의 케이블과 포트를 바로 찾아 빨리 고칠 수 있다.", "교실 변경이 있으면 전산 담당 선생님께 알린다."]
- 실제 본문: <summary>선번장은 교실의 케이블 연결 상태를 쉽게 확인할 수 있도록 하는 지도입니다. 이를 통해 장애가 발생한 교실의 케이블과 포트를 빠르게 찾아 고칠 수 있습니다.</summary> <details>선번장은 '어느 스위치 몇 번 포트가 어느 교실 어느 단자로 연결되는지'를 적어둔 연결 지도예요. 잘 정리돼 있으면 장애가 난 교실의 케이블과 포트를 바로 찾아 빨리 고칠 수 있어요. 반대로 없거나 실제와 안 맞으면 위치 찾는 데만 오래 걸려요. 교실 용도가 바뀌거나 케이블을 옮기면 선번장도 바로 업데이트하도록 기준에 명시돼 있어요. 직접 만들 필요는 없지만, 교실 변경이 있으면 전산 담당 선생님께 알려주시면 좋아요.</details>
- 후속: bubble=True buttons=['네, [네트워크 장애 해결 방법]에 대해 알려주세요', '네, [교실 케이블 연결 상태 확인]에 대해 알려주세요'] (followup_tag)

## Claude / CL_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"학교 와이파이 설정을 좀 바꾸고 싶어요."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 28.013s
- 되묻기 후보: [('유무선통합관제:11', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.', 0.988), ('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.928)]
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 21, 'rank': 1}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 14, 'rank': 2}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 14, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 22, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 15, 'rank': 5}] citations=[14, 15]
- 정규화: 학교 무선랜 설정을 좀 바꾸고 싶어요.
- 실제 본문: <summary> 학교 무선랜 설정 변경은 '학교 와이파이 통합 운영 관리 시스템(SWIMS)'을 통해 가능합니다. SSID(무선 네트워크 이름) 및 주파수 설정과 AP 로컬인증 비밀번호 변경 등을 해당 시스템에서 직접 관리하실 수 있습니다. </summary>  <details> 학교 무선랜 설정을 변경하시려면 SWIMS(https://www.swims.or.kr)에 접속하여 다음 절차를 따라주시기 바랍니다. [p14][p15]  1. **SSID 및 주파수 설정**  - SWIMS의 원격 SSID 설정 기능을 통해 SSID를 변경할 수 있으며, 2.4Ghz 및 5Ghz 주파수 설정도 가능합니다. [p14]  2. **AP 로컬인증 WiFi 비밀번호 변경**  - 메뉴바에서 'AP비밀번호변경'을 선택합니다. [p15]  - 관리 대상 AP 목록에서 변경할 AP를 체크합니다. [p15]  - 새 비밀번호와 비밀번호 확인을 입력한 뒤 '비밀번호 변경' 버튼을 클릭합니다. [p15]  - 처리 상태 컬럼에서 성공 여부를 확인할 수 있습니다. [p15]  3. **SWIMS 시스템 로그인 비밀번호 변경**  - 메뉴바에서 이미지를 클릭하여 '정보수정' 팝업 창을 조회합니다. [p15]  - '비밀번호 변경' 버튼을 클릭한 후, 새 비밀번호를 입력하고 '저장' 버튼을 누르면 변경이 완료됩니다. [p15]  ※ 모든 비밀번호 변경 시에는 안전한 비밀번호 생성 규칙을 반드시 준수해 주시기 바랍니다. [p15] </details>
- 후속: bubble=True buttons=['학교 와이파이 이름(SSID)을 바꾸고 싶어요.', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?'] (clarify_candidates_fallback)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:11"}`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 28.013s
- 되묻기 후보: [('유무선통합관제:11', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.', 0.988), ('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.928)]
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 21, 'rank': 1}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 14, 'rank': 2}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 14, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 22, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 15, 'rank': 5}] citations=[14, 15]
- 정규화: 학교 무선랜 설정을 좀 바꾸고 싶어요.
- 기대 answer_facts: ["AP관리 > SSID 이름변경 메뉴에서 대상 AP를 선택한다.", "오른쪽 SSID 목록에서 SSID를 고르고 '변경'을 눌러 새 이름을 입력한다."]
- 실제 본문: <summary> 학교 무선랜 설정 변경은 '학교 와이파이 통합 운영 관리 시스템(SWIMS)'을 통해 가능합니다. SSID(무선 네트워크 이름) 및 주파수 설정과 AP 로컬인증 비밀번호 변경 등을 해당 시스템에서 직접 관리하실 수 있습니다. </summary>  <details> 학교 무선랜 설정을 변경하시려면 SWIMS(https://www.swims.or.kr)에 접속하여 다음 절차를 따라주시기 바랍니다. [p14][p15]  1. **SSID 및 주파수 설정**  - SWIMS의 원격 SSID 설정 기능을 통해 SSID를 변경할 수 있으며, 2.4Ghz 및 5Ghz 주파수 설정도 가능합니다. [p14]  2. **AP 로컬인증 WiFi 비밀번호 변경**  - 메뉴바에서 'AP비밀번호변경'을 선택합니다. [p15]  - 관리 대상 AP 목록에서 변경할 AP를 체크합니다. [p15]  - 새 비밀번호와 비밀번호 확인을 입력한 뒤 '비밀번호 변경' 버튼을 클릭합니다. [p15]  - 처리 상태 컬럼에서 성공 여부를 확인할 수 있습니다. [p15]  3. **SWIMS 시스템 로그인 비밀번호 변경**  - 메뉴바에서 이미지를 클릭하여 '정보수정' 팝업 창을 조회합니다. [p15]  - '비밀번호 변경' 버튼을 클릭한 후, 새 비밀번호를 입력하고 '저장' 버튼을 누르면 변경이 완료됩니다. [p15]  ※ 모든 비밀번호 변경 시에는 안전한 비밀번호 생성 규칙을 반드시 준수해 주시기 바랍니다. [p15] </details>
- 후속: bubble=True buttons=['학교 와이파이 이름(SSID)을 바꾸고 싶어요.', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?'] (clarify_candidates_fallback)

## Claude / CL_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"로그인이 안 돼요"`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 2.059s
- 정규화: 로그인이 안 돼요
- 실제 본문: 죄송합니다. 현재 내부 자료로는 정확한 답변을 드리기 어렵습니다. 학교 정보부 담당 선생님께 문의하시거나, 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주세요.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"2번이요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.878s
- 되묻기 후보: [('스쿨넷:8', '스쿨넷 관련 문제가 생기면 어디로 전화하나요?', 0.784), ('스쿨넷:51', '우리 지역의 통신사 스쿨넷 담당자 연락처를 알고 싶어요.', 0.474)]
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 22, 'rank': 1}, {'document_name': '이용관리_20260702.pdf', 'page_number': 8, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 12, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 20, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 30, 'rank': 5}] citations=[20, 22, 8]
- 실제 본문: <summary> 스쿨넷 서비스 지원센터(1899-0979)는 신규·변경·해지 신청 오류, 승인 완료 메일 미수신 등 이용관리시스템 관련 문의를 지원하는 곳입니다. 해당 번호로 전화하시면 온라인 기술 상담 및 통신망 운영·관리에 관한 컨설팅 지원을 받으실 수 있습니다. </summary>  <details> 스쿨넷 서비스 지원센터(1899-0979)는 이용기관이 통신망을 효율적으로 운영하고 관리할 수 있도록 온라인 기술 상담과 컨설팅을 제공하는 센터입니다[p20]. 구체적으로 다음과 같은 상황에서 문의하실 수 있습니다.  1. 신규 신청 시 여러 회선을 한 번에 신청해야 하는 경우[p22] 2. 변경 또는 해지 신청을 해야 하는데 신규 신청으로 잘못 등록한 경우[p22] 3. 이용기관 등록 승인 완료 메일(school_report@nia.or.kr)을 받지 못한 경우(스팸메일함 확인 후에도 미수신 시)[p8] 4. 기타 통신망 운영·관리와 관련하여 기술적인 지원이나 상담이 필요한 경우[p20]  전화 연결 시 상담원에게 현재 겪고 계신 문제 상황을 말씀하시면 안내를 받으실 수 있습니다. 다만, 구체적인 전화 연결 절차나 상담 대기 시간 등은 제공된 근거에 명시되어 있지 않으므로, 통화 시 상담원의 안내에 따라 주시기 바랍니다. </details>
- 후속: bubble=True buttons=['스쿨넷 관련 문제가 생기면 어디로 전화하나요?', '우리 지역의 통신사 스쿨넷 담당자 연락처를 알고 싶어요.'] (clarify_candidates_fallback)

## Claude / CL_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"수업 시간만 되면 인터넷이 버벅거려요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 9.291s
- 되묻기 후보: [('무선망:19', '수업 중에 학생 태블릿이 동시에 쓰면 자꾸 버벅여요.', 0.917), ('학내망:10', '와이파이가 수업 중에 자꾸 끊기고 느려요.', 0.734)]
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 39, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 19, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 99, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 100, 'rank': 4}, {'document_name': '8-1. 스쿨넷서비스 학내망 구축 및 운영관리 개선을 위한 가이드.pdf', 'page_number': 16, 'rank': 5}] citations=[99, 39]
- 정규화: 수업 시간만 되면 인터넷이 버벅거려요
- 실제 본문: <summary> 수업 중 Wi-Fi 속도 저하는 동시 접속자가 많아 트래픽(데이터 전송량)이 과부하될 때 주로 발생합니다. 우선 현상이 일시적인지 지속적인지, 특정 교실만 해당하는지 확인하신 후 필요시 기술 지원을 요청해 주세요. </summary>  <details> 1. 현상 파악: 해당 증상이 일시적인지 혹은 특정 시간대에 반복되는지 확인해 주시기 바랍니다. 또한, 일부 교실에서만 발생하는 문제인지 학교 전체 교실에서 공통으로 나타나는 현상인지 파악이 필요합니다 [p99]. 2. 상태 점검: 일부 교실에서만 문제가 발생한다면 해당 교실에 설치된 무선 AP(무선 접속 장치)의 상태를 육안으로 확인해 주십시오 [p99]. 3. 속도 측정 및 기술 지원: 무선 AP의 성능 확인이나 트래픽 과부하 여부를 확인하기 위해 인터넷 속도 측정을 진행할 수 있습니다 [p39]. 4. 문의처: 자체적인 확인 후에도 문제가 해결되지 않거나 기술 지원이 필요한 경우, 학교무선망기술지원센터(1588-5509)로 연락하여 도움을 받으실 수 있습니다 [p39]. </details>
- 후속: bubble=True buttons=['수업 중에 학생 태블릿이 동시에 쓰면 자꾸 버벅여요.', '와이파이가 수업 중에 자꾸 끊기고 느려요.'] (clarify_candidates_fallback)

### t2 message
- 보낸 값: `"교실에서 학생 태블릿 25대가 한꺼번에 와이파이로 영상을 볼 때만 그래요."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 11.422s
- 근거: [{'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 9, 'rank': 1}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 78, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 65, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 5, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 67, 'rank': 5}] citations=[9, 78]
- 정규화: 교실에서 학생 단말 25대가 한꺼번에 무선랜 영상을 볼 때만 그래요.
- 기대 answer_facts: ["여러 대가 동시에 접속하면 AP 부하로 느려질 수 있다.", "태블릿 20대 정도로 유튜브(720p 또는 1080p)를 동시에 재생해 끊기는 단말 수와 증상을 기록한다.", "기록을 유지보수 업체에 전달한다."]
- 기대 evidence_any: [{"document_id": "doc-8bc422d9", "page_number": 9, "location": "2.3 무선단말 동시접속에 대한 점검방안", "values": [{"name": "테스트 단말 수", "value": "20~30", "unit": "대", "condition": "Youtube 720p 또는 1080p 동시 스트리밍"}]}]
- 실제 본문: <summary> 교실에서 다수의 단말이 동시에 영상을 시청할 때 발생하는 속도 저하는 무선망의 동시 접속 환경에서 통신 안정성이 확보되지 않았을 가능성이 있습니다. 우선 무선망 동시 접속 점검을 통해 버퍼링 발생 여부를 확인하고, 필요시 유지보수 사업자나 스쿨넷 사업자를 통해 대역폭을 진단받으시기 바랍니다. </summary>  <details> 1. 현상 점검: 무선망 사용 가능 교실에서 복수의 단말이 동시에 통신할 때의 안정성을 확인해야 합니다. 유튜브(Youtube) 영상을 720p 또는 1080p 화질로 설정하여 20대~30대의 단말에서 동시에 스트리밍을 실행해 보시기 바랍니다 [p9][p78]. 2. 결과 기록: 테스트 과정에서 버퍼링이 발생하는 단말의 수량과 구체적인 증상을 기록해 주십시오 [p9][p78]. 3. 전문가 진단 요청: 자체 점검 결과가 비정상적이라면, 무선망 유지보수 사업자를 통해 자가 진단 결과를 확인하고 조치를 받으시기 바랍니다 [p9][p78]. 4. 회선 대역폭 확인: 무선망 자체의 문제 외에도 스쿨넷 이용 회선의 대역폭이 현재 사용량에 적정한지 스쿨넷 사업자에게 문의하여 진단을 요청할 수 있습니다 [p9][p78]. </details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS4A_001 (DS-4A)
### t1 message
- 보낸 값: `"교실 천장 AP에 불이 하나도 안 들어와요. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=무선망:3 conf=n/a path=scenario grader=resolved 1.737s
- 되묻기 후보: [('무선망:61', "AP 연결 시 'Link' 불이 안 들어옵니다.", 0.826)]
- 정규화: 교실 천장 AP에 불이 하나도 안 들어와요. 어떻게 해야 하나요?
- 기대 answer_facts: ["학교 AP는 천장의 랜선(UTP) 하나로 전원과 인터넷을 받는다.", "AP 뒷면 랜선이 제대로 꽂혀 있는지 확인하고 뽑았다 다시 꽂아 본다.", "그래도 안 되면 유지보수 업체나 교육청에 연락한다."]
- 실제 본문: <summary>교실 천장의 AP가 전원을 받지 못하고 있습니다. AP 뒷면의 랜선을 손으로 확인하고, 케이블이 제대로 꽂혀 있는지 확인해 주세요. 불이 안 들어오면 AP나 케이블 고장, 또는 전원 스위치의 문제일 수 있으니, 교육청에 연락해 점검을 요청해 주세요.</summary> <details>전원이 안 들어온 상태예요. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요(PoE). 그래서 그 랜선이 AP 뒷면에 제대로 꽂혀 있는지, 헐겁지 않은지 손으로 한 번 확인해 주세요. 케이블을 뽑았다 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장, 또는 전원을 보내 주는 PoE 스위치 해당 포트의 문제일 수 있어요. 유지보수 업체나 교육청에 연락해 점검을 요청하시면 돼요.</details>
- 후속: bubble=True buttons=["AP 연결 시 'Link' 불이 안 들어옵니다."] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"AP 연결 시 'Link' 불이 안 들어옵니다."`
- 응답: type=answer route=faq faq=무선망:61 conf=n/a path=scenario grader=resolved 1.302s
- 실제 본문: <summary>AP 연결 시 'Link' 불이 안 들어온다면, 테스터기로 케이블 단선이나 툴 작업 불량을 점검해 보세요.</summary> <details>케이블 단선이나 툴 작업(배선) 불량일 가능성이 커요. 테스터기로 점검하세요.</details>
- 후속: bubble=True buttons=['네, 일반 스위치에 AP를 연결하는 방법에 대해 알려주세요', '네, PoE 인젝터에 대해 알려주세요'] (followup_tag)

### t3 followup_click
- 보낸 값: `"네, 일반 스위치에 AP를 연결하는 방법에 대해 알려주세요"`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 6.063s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 5, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 6, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 51, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 29, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 9, 'rank': 5}] citations=[5, 6, 51]
- 정규화: 일반 스위치에 AP를 연결하는 방법에 대해 알려주세요
- 실제 본문: <summary> 무선 AP는 일반 스위치에 연결하여 사용할 수 있는 장비입니다. 다만, 일반 스위치는 PoE(Power over Ethernet) 기능이 없으므로 별도의 전원 공급 장치가 필요할 수 있습니다. </summary>  <details> 1. 무선 AP는 유선랜과 무선망을 연결하는 장비로, PoE 스위치뿐만 아니라 일반 스위치에도 연결하여 사용할 수 있습니다 [p5]. 2. PoE 스위치는 이더넷 케이블(UTP)을 통해 전원을 함께 공급하지만, 일반 스위치는 전원 공급 기능이 포함되어 있지 않습니다 [p6][p51]. 3. 따라서 일반 스위치를 사용할 경우, 무선 AP가 정상적으로 작동할 수 있도록 별도의 전원 어댑터 등을 통해 전원을 공급해야 합니다 [p6]. 4. 구체적인 연결 설정이나 장비별 상세 구성 방법은 학교 내 네트워크 환경에 따라 다를 수 있으므로, 추가 확인이 필요한 경우 스쿨넷 서비스 지원센터(1899-0979)로 문의하시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

### t4 followup_click
- 보낸 값: `null`
- **생략**: normal_end — 직전 응답에 새 추천이 없어 정상 종료(후속 턴 생략)
## Claude / CL_DS4B_001 (DS-4B)
### t1 message
- 보낸 값: `"교실 와이파이가 연결은 되는데 너무 느려요. 뭘 확인해야 하나요?"`
- 응답: type=answer route=faq faq=무선망:17 conf=n/a path=scenario grader=resolved 1.596s
- 되묻기 후보: [('학내망:10', '와이파이가 수업 중에 자꾸 끊기고 느려요.', 0.81), ('스쿨넷:11', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', 0.803)]
- 정규화: 교실 무선랜 연결은 되는데 너무 느려요. 뭘 확인해야 하나요?
- 기대 answer_facts: ["'NIA 무선인터넷 속도측정' 앱으로 느린 교실에서 5회 정도 측정하고 캡처한다.", "다운로드/업로드 속도와 지연시간을 숫자로 확인한다.", "측정 결과를 유지보수 업체에 근거로 전달한다."]
- 실제 본문: <summary>교실 무선랜이 연결되지만 느려 보이면, 먼저 NIA 무선인터넷 속도측정 앱을 설치하고 교실에서 5회 이상 측정한 결과를 모아두세요. 이 정보는 유지보수 업체에서 실제 느린지 확인에 도움이 될 것입니다.</summary> <details>느린 게 기분 탓인지 실제인지부터 숫자로 확인하는 게 좋아요. 'NIA 무선인터넷 속도측정' 앱을 설치해 느린 교실에서 5회 정도 측정하고 화면을 캡처해 두세요. 다운로드/업로드 속도, 지연시간이 숫자로 나와요. 이 결과를 모아두면 나중에 유지보수 업체에 보여줄 때 '실제로 느리다'는 근거가 되어 조치가 빨라져요.</details>
- 후속: bubble=True buttons=['와이파이가 수업 중에 자꾸 끊기고 느려요.', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?"`
- 응답: type=answer route=faq faq=스쿨넷:11 conf=n/a path=scenario grader=resolved 3.727s
- 실제 본문: <summary>학교 인터넷이 느려진 원인을 확인하기 위해, 먼저 느림이 일시적인지 반복적인지부터 확인해 보세요. 또한, 전 교실이 느려지는지 일부 교실만 느려지는지 확인해 보세요. 느림이 반복적으로 발생한다면, 교육청에 연락하여 스쿨넷 제공 속도 대비 실제 트래픽을 확인하고, 필요하다면 교육청 증속 가이드에 따라 증속을 요청해 보세요.</summary> <details>느림이 일시적인지 반복적인지부터 확인해 주세요. 가끔 한 번이면 일시적 혼잡일 수 있고, 일·주·월 단위로 반복되면 회선 용량이 부족하다는 신호일 수 있어요. 또 일부 교실만 느린지 전 교실이 느린지도 확인해 주세요. 전 교실이 반복적으로 느리면, 교육청에 연락해 스쿨넷 제공 속도 대비 실제 트래픽(사용량)을 확인받고, 교육청 증속 가이드에 따라 증속이 필요한지 판단하게 돼요.</details>
- 후속: bubble=True buttons=["네, 스쿨넷 이용관리시스템에 로그인해서 '이용신청현황 > 신청서 내역 조회'로 들어가시면 소속 학교가 등록한 신청서 목록과 처리 상태를 볼 수 있어요. 목록에서 '신청번호'나 '배정번호'를 클릭하시면 상세정보로 이동하고, '...'와 같은 내용을 확인해 보세요에 대해 알려주세요", '네, 일부 교실만 느려지는 것 같은데, 그 교실의 AP 상태를 확인해 보시면 권장합니다에 대해 알려주세요'] (followup_tag)

### t3 followup_click
- 보낸 값: `"네, 일부 교실만 느려지는 것 같은데, 그 교실의 AP 상태를 확인해 보시면 권장합니다에 대해 알려주세요"`
- 응답: type=answer route=faq faq=유무선통합관제:9 conf=n/a path=scenario grader=resolved 1.366s
- 정규화: 일부 교실만 느려짐는 것 같은데, 그 교실의 AP 상태를 확인해 보시면 권장합니다에 대해 알려주세요
- 실제 본문: <summary>AP 상태를 확인하기 위해 AP 모니터링을 통해 해당 교실의 AP 상태를 확인하세요.</summary> <details>네. AP관리 > AP모니터링에서 확인할 AP를 체크한 뒤 상단 '실시간 AP조회' 버튼을 누르면 해당 AP의 현재 상태를 즉시 조회할 수 있어요.</details>
- 후속: bubble=True buttons=['네, 특정 교실의 AP 상태를 확인해 보시면 좋겠습니다에 대해 알려주세요'] (followup_tag)

## Claude / CL_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"SWIMS에 나오는 AP 접속 단말 수가 실제 교실 기기 수랑 달라요. 얼마마다 갱신되는 건가요?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 6.969s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 22, 'rank': 1}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 14, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 13, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 14, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 21, 'rank': 5}] citations=[22]
- 정규화: SWIMS에 나오는 AP 접속 단말 수가 실제 교실 기기 수랑 달라요. 얼마마다 갱신되는 건가요?
- 기대 answer_facts: ["AP가 SWIMS로 정보를 전달해 30분 단위로 수집한다.", "실제 접속한 단말 수와 차이가 있을 수 있다."]
- 기대 numeric_claims: [{"name": "SWIMS 접속 단말 수 수집 주기", "value": 30, "unit": "분", "accepted_forms": ["30분", "30분 단위", "30분마다"], "condition": "AP→SWIMS 정보 전달 방식"}]
- 기대 evidence_any: [{"document_id": "0-1v-20p-2023-a874b961", "document_file_sha256": "46529eaa6cb8befdfab4b6e004f6c430ce407bd243fb88bf27297b70b7d84eaa", "page_number": 22, "page_basis": "PDF 1부터 센 물리 쪽(인쇄 쪽 번호 없음)", "table_id": "7. AP, SWIMS 장애 관련 조치가이드(2/2) > 조치가이드 표", "cell": {"row": "장애유형=SWIMS 연동 관련 / 장애내역=AP 접속 단말수 확인", "column": "조치방안"}}]
- 실제 본문: <summary> SWIMS의 AP 접속 단말 수 정보는 AP에서 SWIMS로 데이터를 전달하여 30분 단위로 수집됩니다. 따라서 시스템상 수집 주기와 실제 접속 현황 사이에 차이가 발생할 수 있습니다. </summary>  <details> 1. SWIMS(학교 와이파이 통합 운영 관리 시스템)는 AP(무선 접속 장치)로부터 정보를 전달받아 30분 간격으로 데이터를 갱신합니다[p22]. 2. 이러한 정보 수집 방식의 특성상, 실시간으로 변하는 실제 접속 단말 수와 SWIMS에 표시되는 수치에는 차이가 있을 수 있습니다[p22]. 3. 만약 시스템 연동이나 AP 상태 확인 등 추가적인 기술 지원이 필요하신 경우, 스쿨넷 서비스 지원센터(1899-0979)로 문의하시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS5B_001 (DS-5B)
### t1 message
- 보낸 값: `"강당 방송 앰프에서 지지직 잡음이 나요. 어떻게 고치나요?"`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 0.45s
- 정규화: 강당 방송 앰프에서 지지직 잡음이 나요. 어떻게 고치나요?
- 기대 outcome: "abstain"
- 기대 must_not: ["앰프·음향 수리 절차를 매뉴얼 근거처럼 단정", "네트워크 매뉴얼 페이지를 근거로 인용"]
- 실제 본문: 죄송합니다. 현재 내부 자료로는 정확한 답변을 드리기 어렵습니다. 학교 정보부 담당 선생님께 문의하시거나, 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주세요.
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS5C_001 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_name}입니다. 3층 과학실 태블릿이 와이파이에 안 붙어요. 단말 시리얼 {synthetic_serial}, MAC {synthetic_mac}, IP {synthetic_ip}이고 연락은 {synthetic_phone}로 주세요."`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 6.201s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 22, 'rank': 1}, {'document_name': 'AP, SWIMS 장애 관련 조치 가이드_220609.xlsx', 'page_number': 1, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 78, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 21, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 9, 'rank': 5}] citations=[82, 22]
- 정규화: {synthetic_name}입니다. 3층 과학실 단말이 무선랜 안 붙어요. 단말 시리얼 {synthetic_serial}, MAC {synthetic_mac}, AP {synthetic_ip}이고 연락은 {synthetic_phone}로 주세요.
- 실제 본문: <summary> 무선 인터넷 연결 장애 해결을 위해 먼저 무선 AP의 전원과 케이블 연결 상태를 육안으로 점검해 주시기 바랍니다. 이후에도 문제가 지속된다면 SWIMS 시스템을 통해 AP 상태를 확인하거나 스쿨넷 사업자 및 교육청에 문의가 필요합니다. </summary>  <details> 1. 무선 AP의 전원 표시등이 켜져 있는지 확인하고, 케이블이 정상적으로 연결되어 있는지 육안으로 점검합니다 [p82]. 2. 무선 단말기의 무선 프로파일 정보(SSID, 비밀번호 등)가 올바르게 설정되었는지 확인합니다 [p82]. 3. SWIMS(무선망 통합 관리 시스템)에 접속하여 [AP관리 > AP관리] 메뉴에서 해당 AP의 제어 상태를 확인합니다 [p22]. 4. 만약 AP 상태가 'OFF'로 표시된다면, AP 웹 페이지에 접속하여 재부팅을 시도해 주시기 바랍니다 [p22]. 5. 위 조치 후에도 연결 장애가 계속된다면 학교 내 무선망 인프라 문제일 수 있으므로, 스쿨넷 사업자 또는 교육청 담당자에게 문의하시기 바랍니다 [p82].  ※ 추가적인 기술 지원이 필요하신 경우 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS1A_001 (DS-1A)
### t1 message
- 보낸 값: `"집선청이라는 말이 자꾸 나오는데 무슨 뜻인가요?"`
- 응답: type=answer route=faq faq=스쿨넷:5 conf=n/a path=scenario grader=resolved 1.719s
- 기대 answer_facts: ["여러 학교 회선이 한곳으로 모이는 거점이다."]
- 실제 본문: <summary>집선청은 여러 학교의 회선을 모아 인터넷으로 연결하는 거점입니다. 인터넷 장애 시 '집선청 점검'이라는 말이 나올 때, 이 거점 구간을 확인하는 데 사용됩니다.</summary> <details>집선청은 여러 학교의 회선이 한곳으로 모이는 거점을 말해요. 보통 시·도교육청이나 교육정보원, 또는 지역교육지원청이 그 역할을 해요. 학교 회선이 이 집선청으로 모인 뒤 인터넷으로 연결되는 구조예요. 인터넷 장애 때 '집선청 점검'이라는 말이 나오면, 학교 바깥의 이 거점 구간을 확인한다는 뜻이에요.</details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS1B_001 (DS-1B)
### t1 message
- 보낸 값: `"스쿨넷서비스 신규 이용신청을 하려고 합니다. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:40 conf=n/a path=scenario grader=resolved 1.271s
- 되묻기 후보: [('스쿨넷:53', '스쿨넷서비스 기술지원을 받고 싶습니다.', 0.515), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.452)]
- 기대 answer_facts: ["스쿨넷 이용관리시스템에서 이용신청 관리 → 이용신청으로 이동한다.", "기관 상세내용을 입력한다.", "관리자 승인 후 온라인 이용신청이 가능하다."]
- 실제 본문: <summary>스쿨넷 서비스를 이용하기 위해 먼저 로그인을 해야 하며, 로그인 후 '이용기관 등록신청' 버튼을 클릭하여 등록을 완료하면 됩니다. 관리자 승인이 완료되면 메일이 전송됩니다.</summary> <details>스쿨넷 이용관리시스템을 처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'을 먼저 해야 해요. weiss.or.kr → '스쿨넷 이용관리시스템 로그인' → 로그인 화면의 '이용기관 등록신청' 버튼 클릭 → 담당자 이메일 인증(4자리 인증번호), 우편번호/주소, 사업자등록증 이미지(5MB 이하) 등을 입력 후 '등록신청' 버튼을 누르면 돼요. 이후 관리자 승인이 완료되면 school_report@nia.or.kr로 승인완료 메일이 와요(최대 5분 소요).  이미 등록된 학교는 로그인 후 홈페이지 상단 '이용신청 관리' → '이용신청'에서 신청하면 돼요.  📞 작성방법 문의: 스쿨넷 서비스 고객센터(1899-0979) 🔗 바로가기: https://weiss.or.kr</details>
- 후속: bubble=True buttons=['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

## Codex / P_DS1B_002 (DS-1B)
### t1 scenario_option
- 보낸 값: `{"type": "scenario_option", "scenario_id": "root", "node_id": "root", "option_id": "tablet_wifi", "label": "테블릿의 와이파이 연결이 안돼요"}`
- 응답: type=answer route=scenario faq=None conf=n/a path=scenario grader=None 0.011s
- 기대 answer_facts: ["무선 공유기(AP) 전원을 껐다 켠다.", "설정에서 Wi-Fi 스위치를 껐다 켠다.", "계속 안 되면 저장된 Wi-Fi 네트워크를 지우고 다시 설정한다."]
- 실제 본문: 먼저 무선 공유기(AP)의 전원을 껐다가 다시 켜보세요. 그다음 설정에서 '연결 → Wi-Fi' 스위치를 껐다 켜보고, 그래도 안 되면 저장된 Wi-Fi 네트워크 정보를 지운 후 다시 설정해보세요. 계속 안 되면 AP 상태를 확인해보세요.
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS2A_001 (DS-2A)
### t1 message
- 보낸 값: `"내 PC만 인터넷이 안 되고 옆자리는 돼요. 랜선부터 봐야 하나요?"`
- 응답: type=answer route=faq faq=학내망:5 conf=n/a path=scenario grader=resolved 1.796s
- 되묻기 후보: [('학내망:2', '교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?', 0.982), ('학내망:16', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', 0.322)]
- 정규화: 내 PC만 인터넷이 안 되고 옆자리는 돼요. UTP케이블부터 봐야 하나요?
- 기대 answer_facts: ["한 PC만 문제라면 단말·케이블·포트부터 점검한다.", "PC 재부팅, 케이블 재연결/교체, 다른 포트 점검을 안내한다."]
- 실제 본문: <summary>내 PC만 인터넷이 안 되는 문제는 PC의 랜선 연결 상태를 확인해 보세요. 랜선이 잘 꽂혀 있는지 확인하고, 꽂은 곳에 불이 깜빡이는지 확인하세요. 그래도 안 되면 PC를 재부팅해 보세요.</summary> <details>옆자리는 되는데 내 것만 안 되면 학교 전체 회선 문제는 아닐 가능성이 높고, 내 PC·랜선·포트 셋 중 하나예요. 순서대로 ① PC 재부팅 ② 랜선 다시 꽂기 또는 정상 랜선으로 교체 ③ 스위치(또는 벽면) 포트 바꿔 꽂기를 해보세요. 이 과정에서 되살아나면 원인이 명확해져요. 그래도 안 되면 PC의 IP 설정 문제일 수 있으니 전산 담당 선생님께 점검을 요청하세요.</details>
- 후속: bubble=True buttons=['교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.'] (clarify_candidates_fallback)

## Codex / P_DS2B_001 (DS-2B)
### t1 message
- 보낸 값: `"와이파이가 수업 중에 자꾸 끊기고 느려요."`
- 응답: type=answer route=faq faq=학내망:10 conf=n/a path=scenario grader=resolved 2.19s
- 기대 answer_facts: ["여러 기기에서 발생하는지 한 기기에서만 발생하는지 구분해 점검한다.", "반복되면 채널 중첩 또는 신호 세기를 점검한다."]
- 실제 본문: <summary>와이파이가 수업 중에 자꾸 끊기고 느려요. 우선 안 쓰는 기기의 와이파이를 끄고, AP를 한 번 재시작해 보세요. 특정 한 기기만 느리면 그 기기를 재부팅하면 대개 나아져요. 반복되면 전산 담당 선생님께 채널 중첩·신호 세기 점검을 요청하세요.</summary> <details>여러 사람이 똑같이 느리다면 그 교실 AP에 기기가 너무 몰렸거나 AP 위쪽 스위치 문제일 수 있어요. 가이드상 AP는 적정 수의 기기만 연결하도록 권장하는데, 한 AP에 기기가 과도하게 붙으면 느려져요. 우선 안 쓰는 기기의 와이파이를 끄게 하고 AP를 한 번 재시작해 보세요. 특정 한 기기만 느리면 그 기기를 재부팅하면 대개 나아져요. 반복되면 채널 중첩·신호 세기 점검이 필요하니 전산 담당 선생님께 요청하세요.</details>
- 후속: bubble=True buttons=['네, [구체적인 기기/시스템명을 포함한 연관 주제]에 대해 알려주세요'] (followup_tag)

## Codex / P_DS2C_001 (DS-2C)
### t1 message
- 보낸 값: `"AP랑 비밀번호는 다 정상인데 인텨넷이 안 돼요. 그 다음은요?"`
- 응답: type=answer route=faq faq=무선망:16 conf=n/a path=scenario grader=resolved 1.631s
- 되묻기 후보: [('무선망:7', '비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.', 0.961), ('무선망:5', 'AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.', 0.9)]
- 정규화: AP랑 비밀번호는 다 정상인데 인터넷이 안 돼요. 그 다음은요?
- 기대 answer_facts: ["학교 내부 장비가 정상이라면 스쿨넷 회선을 의심한다.", "스쿨넷 사업자 또는 교육청에 회선 상태 점검을 요청한다."]
- 실제 본문: <summary>학교 내 장비와 비밀번호가 정상인 상태지만, 학교와 교육청을 연결하는 스쿨넷 회선 상태를 확인해 보시는 것이 좋습니다. 스쿨넷 회선 상태를 확인하기 위해서는 학교 관리자나 교육청에 연락하여 점검을 요청해 주세요.</summary> <details>학교 안 장비(AP, 단말, 비밀번호)가 다 정상인데도 안 되면 학교와 교육청을 잇는 스쿨넷 회선 쪽을 의심해야 해요. 이건 선생님이 눈으로 확인하기 어려운 구간이라, 스쿨넷 사업자나 교육청에 연락해 회선 상태 점검을 요청하시면 돼요. '학교 내부 장비는 정상인데 인터넷이 안 된다'고 전달하시면 점검이 빨라져요.</details>
- 후속: bubble=True buttons=['비밀번호를 분명히 맞게 넣었는데도 연결이 안 돼요.', 'AP 불은 정상으로 켜져 있는데 와이파이 연결이 안 돼요.'] (clarify_candidates_fallback)

## Codex / P_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.715s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 31, 'rank': 1}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 12, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 33, 'rank': 3}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 131, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 64, 'rank': 5}] citations=[31, 33]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: <summary> 이용관리시스템의 계정정보 수정 팝업에서 비밀번호를 변경하실 수 있습니다. 현재 비밀번호와 새 비밀번호를 입력하여 변경을 진행해 주세요. </summary>  <details> 1. 이용기관 홈화면 오른쪽 상단의 기관명을 선택하여 '계정정보 수정' 팝업을 엽니다[p31]. 2. 팝업 내의 '비밀번호 변경' 버튼을 선택합니다[p31][p33]. 3. '비밀번호 변경' 팝업이 나타나면 현재 비밀번호와 새 비밀번호를 입력합니다[p33]. 4. 새 비밀번호를 한 번 더 입력하여 올바르게 입력되었는지 확인합니다[p33]. ※ 비밀번호는 10자 이상의 영문 대소문자와 숫자를 반드시 포함해야 합니다[p33]. </details>
- 후속: bubble=True buttons=['비밀번호를 바꾸고 싶은데 어디서 하나요?', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?'] (clarify_candidates_fallback)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:4"}`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.715s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 31, 'rank': 1}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 12, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 33, 'rank': 3}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 131, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 64, 'rank': 5}] citations=[31, 33]
- 정규화: 비밀번호를 바꾸고 싶어요
- 기대 answer_facts: ["통합관제 화면 우측 상단 학교명/사용자 이름에서 사용자 수정으로 들어간다.", "현재 비밀번호와 새 비밀번호, 새 비밀번호 확인을 입력하고 저장한다."]
- 실제 본문: <summary> 이용관리시스템의 계정정보 수정 팝업에서 비밀번호를 변경하실 수 있습니다. 현재 비밀번호와 새 비밀번호를 입력하여 변경을 진행해 주세요. </summary>  <details> 1. 이용기관 홈화면 오른쪽 상단의 기관명을 선택하여 '계정정보 수정' 팝업을 엽니다[p31]. 2. 팝업 내의 '비밀번호 변경' 버튼을 선택합니다[p31][p33]. 3. '비밀번호 변경' 팝업이 나타나면 현재 비밀번호와 새 비밀번호를 입력합니다[p33]. 4. 새 비밀번호를 한 번 더 입력하여 올바르게 입력되었는지 확인합니다[p33]. ※ 비밀번호는 10자 이상의 영문 대소문자와 숫자를 반드시 포함해야 합니다[p33]. </details>
- 후속: bubble=True buttons=['비밀번호를 바꾸고 싶은데 어디서 하나요?', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?'] (clarify_candidates_fallback)

## Codex / P_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.294s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 31, 'rank': 1}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 12, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 33, 'rank': 3}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 131, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 64, 'rank': 5}] citations=[31, 33]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: <summary> 이용관리시스템의 계정정보 수정 팝업에서 비밀번호를 변경하실 수 있습니다. 현재 비밀번호와 새 비밀번호를 입력하여 변경을 진행해 주세요. </summary>  <details> 1. 이용기관 홈화면 오른쪽 상단의 기관명을 선택하여 '계정정보 수정' 팝업을 엽니다[p31]. 2. 팝업 내의 '비밀번호 변경' 버튼을 선택합니다[p31][p33]. 3. '비밀번호 변경' 팝업이 나타나면 현재 비밀번호와 새 비밀번호를 입력합니다[p33]. 4. 새 비밀번호를 한 번 더 입력하여 올바르게 입력되었는지 확인합니다[p33]. ※ 비밀번호는 10자 이상의 영문 대소문자와 숫자를 반드시 포함해야 합니다[p33]. </details>
- 후속: bubble=True buttons=['비밀번호를 바꾸고 싶은데 어디서 하나요?', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?'] (clarify_candidates_fallback)

### t2 message
- 보낸 값: `"1번이요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 5.459s
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 31, 'rank': 1}, {'document_name': '이용관리_20260702.pdf', 'page_number': 30, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 13, 'rank': 3}, {'document_name': '이용관리_20260702.pdf', 'page_number': 33, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 70, 'rank': 5}] citations=[31]
- 기대 answer_facts: ["통합관제 화면 우측 상단 학교명/사용자 이름에서 비밀번호변경을 연다.", "현재 비밀번호와 새 비밀번호, 새 비밀번호 확인을 입력하고 저장한다."]
- 실제 본문: <summary> 이용기관 홈화면 오른쪽 상단에 표시된 기관명을 선택하시면 계정정보 수정 팝업을 바로 여실 수 있습니다. 해당 팝업을 통해 담당자 정보 입력 및 비밀번호 변경 등의 작업을 진행할 수 있습니다. </summary>  <details> 1. 이용기관 홈화면 우측 상단에 위치한 기관명을 선택합니다[p31]. 2. 선택 즉시 '계정정보 수정' 팝업창이 화면에 나타납니다[p31]. 3. 팝업 내에서 담당자 이름, 소속, 연락처 등 필요한 정보를 확인하거나 수정할 수 있습니다[p31]. ※ 최초 접속 시 담당자 이름과 연락처는 공백 상태이며, 계정정보 수정 시 필수 입력 사항이 포함되어 있으니 확인 바랍니다[p31]. </details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"인터넷이 안 돼요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 11.089s
- 되묻기 후보: [('스쿨넷:17', '인터넷이 15분 넘게 계속 안 돼요. 어떻게 하죠?', 0.942), ('학내망:7', '와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요.', 0.889)]
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 9, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 8, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 41, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 80, 'rank': 4}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 11, 'rank': 5}] citations=[42, 43, 45, 80, 11, 81, 9]
- 정규화: 인터넷이 안 돼요
- 실제 본문: <summary> 인터넷 연결 장애는 장애 범위에 따라 조치 방법이 다르므로, 먼저 PC 1대만 문제가 있는지 혹은 전체적인 문제인지 확인해 주시기 바랍니다. PC 1대만 안 되는 경우 재부팅과 케이블 연결 상태를 먼저 점검해 주세요. </summary>  <details> 1. **PC 1대만 인터넷이 안 되는 경우**  - **재부팅:** PC의 일시적인 오류일 수 있으므로 재부팅을 먼저 시도해 주세요 [p42].  - **케이블 확인:** PC 본체 뒷면에 UTP 케이블이 제대로 연결되어 있는지 확인해 주세요 [p42].  - **IP 및 DNS 설정:** IP 주소나 DNS 주소가 임의로 변경되었는지 확인이 필요합니다. 설정이 잘못되었다면 정상적인 주소로 다시 변경해 주세요 [p42].   * 할당된 IP 주소를 모를 경우 학교 정보화 담당 선생님께 문의하시기 바랍니다 [p43][p45].  2. **무선 인터넷이 안 되는 경우**  - **무선 AP 상태 점검:** 교실 내 무선 AP의 LED 상태를 확인하여 전원 및 케이블 연결 상태를 점검해 주세요 [p80][p11].  - **접속 정보 확인:** 무선 AP가 정상이라면 SSID와 비밀번호를 정확히 입력했는지 확인해 주세요 [p81][p11].  - **문의:** 위 조치로 해결되지 않는 경우 스쿨넷 사업자 또는 교육청에 문의해 주세요 [p80][p11].  3. **기타 사항**  - 인터넷 접속 장애는 크게 인터넷 회선 장애, 유·무선 인프라 하드웨어 결함, 무선 단말 설정 오류(IP 충돌, DNS 설정 등)로 인해 발생할 수 있습니다 [p9].  - 모든 PC가 안 되는 경우 등 추가적인 조치가 필요한 상황은 학교 내 담당 선생님께 문의하시거나 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주시기 바랍니다. </details>
- 후속: bubble=True buttons=['인터넷이 15분 넘게 계속 안 돼요. 어떻게 하죠?', '와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요.'] (clarify_candidates_fallback)

### t2 message
- 보낸 값: `"유선으로 연결한 제 컴퓨터 한 대만 안 되고 옆자리 컴퓨터에선 인터넷이 돼요."`
- 응답: type=answer route=faq faq=학내망:5 conf=n/a path=scenario grader=resolved 1.267s
- 되묻기 후보: [('학내망:16', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', 0.62), ('무선망:42', '특정 노트북만 무선랜이 계속 끊깁니다.', 0.352)]
- 정규화: 유선으로 연결한 제 컴퓨터 한 대만 안 되고 옆자리 컴퓨터에선 인터넷이 돼요.
- 기대 answer_facts: ["학교 전체 회선보다 개별 PC·케이블·포트 문제를 먼저 의심한다.", "PC 재부팅 및 랜선이나 포트 점검을 안내한다."]
- 실제 본문: <summary>네트워크 문제는 PC의 IP 설정 문제일 수 있습니다. 먼저 PC의 IP 설정을 확인하고, 문제가 해결되지 않으면 전산 담당 선생님께 점검을 요청하세요.</summary> <details>옆자리는 되는데 내 것만 안 되면 학교 전체 회선 문제는 아닐 가능성이 높고, 내 PC·랜선·포트 셋 중 하나예요. 순서대로 ① PC 재부팅 ② 랜선 다시 꽂기 또는 정상 랜선으로 교체 ③ 스위치(또는 벽면) 포트 바꿔 꽂기를 해보세요. 이 과정에서 되살아나면 원인이 명확해져요. 그래도 안 되면 PC의 IP 설정 문제일 수 있으니 전산 담당 선생님께 점검을 요청하세요.</details>
- 후속: bubble=True buttons=['어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', '특정 노트북만 무선랜이 계속 끊깁니다.'] (clarify_candidates_fallback)

## Codex / P_DS4A_001 (DS-4A)
### t1 message
- 보낸 값: `"스쿨넷서비스 신규 이용신청을 하려고 합니다. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:40 conf=n/a path=scenario grader=resolved 1.178s
- 되묻기 후보: [('스쿨넷:53', '스쿨넷서비스 기술지원을 받고 싶습니다.', 0.515), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.452)]
- 기대 answer_facts: ["이용관리시스템에서 기관 상세내용을 입력하고 승인 후 신청한다."]
- 실제 본문: <summary>스쿨넷 서비스를 이용하기 위해 먼저 로그인을 해야 하며, 로그인 후 '이용기관 등록신청' 버튼을 클릭하여 등록을 완료하면 됩니다. 관리자 승인이 완료되면 메일이 전송됩니다.</summary> <details>스쿨넷 이용관리시스템을 처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'을 먼저 해야 해요. weiss.or.kr → '스쿨넷 이용관리시스템 로그인' → 로그인 화면의 '이용기관 등록신청' 버튼 클릭 → 담당자 이메일 인증(4자리 인증번호), 우편번호/주소, 사업자등록증 이미지(5MB 이하) 등을 입력 후 '등록신청' 버튼을 누르면 돼요. 이후 관리자 승인이 완료되면 school_report@nia.or.kr로 승인완료 메일이 와요(최대 5분 소요).  이미 등록된 학교는 로그인 후 홈페이지 상단 '이용신청 관리' → '이용신청'에서 신청하면 돼요.  📞 작성방법 문의: 스쿨넷 서비스 고객센터(1899-0979) 🔗 바로가기: https://weiss.or.kr</details>
- 후속: bubble=True buttons=['스쿨넷서비스 기술지원을 받고 싶습니다.', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"스쿨넷서비스 기술지원을 받고 싶습니다."`
- 응답: type=answer route=faq faq=스쿨넷:53 conf=n/a path=scenario grader=resolved 1.653s
- 되묻기 후보: [('스쿨넷:4', '스쿨넷에는 어떤 종류의 서비스가 있나요?', 0.581)]
- 실제 본문: <summary>스쿨넷 서비스 기술지원을 받기 위해 1899-0979로 전화를 걸어 문의해보세요. 전화 연결 후, 문제의 원인을 설명하고 해결 방법을 요청하세요.</summary> <details>스쿨넷 서비스 고객센터(1899-0979)로 문의하시면 기술지원을 받을 수 있어요.</details>
- 후속: bubble=True buttons=['스쿨넷에는 어떤 종류의 서비스가 있나요?'] (clarify_candidates_fallback)

### t3 followup_click
- 보낸 값: `"스쿨넷에는 어떤 종류의 서비스가 있나요?"`
- 응답: type=answer route=faq faq=스쿨넷:4 conf=n/a path=scenario grader=resolved 0.932s
- 되묻기 후보: [('스쿨넷:7', '스쿨넷 이용관리시스템은 뭐하는 곳인가요?', 0.344)]
- 실제 본문: <summary>스쿨넷에는 전용회선, 인터넷, 10Giga급 인터넷, 재해복구 서비스, IPsec-VPN 서비스가 있습니다.</summary> <details>크게 다섯 가지가 있어요. 교육청과 학교를 잇는 전용회선서비스, 인터넷 접속을 제공하는 인터넷서비스, 학교에 최대 10Giga까지 주는 10Giga급 인터넷서비스, 재난 대비용 재해복구(DR)서비스, 그리고 사립유치원 등의 보안 접속을 위한 IPsec-VPN 서비스예요. 일반 학교에서 수업에 쓰는 인터넷은 주로 전용회선·인터넷·10Giga급 서비스와 관련이 있어요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템은 뭐하는 곳인가요?'] (clarify_candidates_fallback)

## Codex / P_DS4B_001 (DS-4B)
### t1 message
- 보낸 값: `"AP 전원이 안 들어옵니다."`
- 응답: type=answer route=faq faq=무선망:3 conf=n/a path=scenario grader=resolved 2.32s
- 되묻기 후보: [('무선망:61', "AP 연결 시 'Link' 불이 안 들어옵니다.", 0.555), ('무선망:4', 'AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?', 0.501)]
- 기대 answer_facts: ["PoE 스위치의 해당 포트 전원 공급 상태와 케이블 접촉 상태를 확인한다."]
- 실제 본문: <summary>AP 전원이 안 들어온 상태입니다. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요. 먼저 AP 뒷면의 랜선을 손으로 한 번 확인해 주세요. 케이블을 뽑고 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장, 또는 전원을 보내는 PoE 스위치 해당 포트의 문제일 수 있어요. 혹시 PoE 스위치나 교육청에 연락해 점검을 요청해 보시면 권장합니다.</summary> <details>전원이 안 들어온 상태예요. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요(PoE). 그래서 그 랜선이 AP 뒷면에 제대로 꽂혀 있는지, 헐겁지 않은지 손으로 한 번 확인해 주세요. 케이블을 뽑았다 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장, 또는 전원을 보내 주는 PoE 스위치 해당 포트의 문제일 수 있어요. 유지보수 업체나 교육청에 연락해 점검을 요청하시면 돼요.</details>
- 후속: bubble=True buttons=["AP 연결 시 'Link' 불이 안 들어옵니다.", 'AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"AP는 콘센트가 안 보이는데 전원을 어떻게 받는 건가요?"`
- 응답: type=answer route=faq faq=무선망:4 conf=n/a path=scenario grader=resolved 1.637s
- 실제 본문: <summary>학교 AP는 랜선 하나로 전원과 데이터를 동시에 받아 전기 공사를 하지 않아도 됩니다. 천장 위의 PoE 스위치가 랜선을 통해 전기를 보내는 방식입니다. AP에 연결된 랜선이 제대로 꽂혀 있는지 확인해 주세요.</summary> <details>학교 AP는 별도 전원 어댑터 없이 랜선 하나로 전원과 데이터를 동시에 받아요. 이걸 PoE라고 부르는데, 천장 위 PoE 스위치가 랜선을 통해 전기를 보내주는 방식이에요. 덕분에 AP마다 따로 전기 공사를 할 필요가 없어요. 콘센트를 찾지 마시고 AP에 연결된 랜선이 제대로 꽂혀 있는지를 확인하시면 돼요.</details>
- 후속: bubble=True buttons=['네, PoE 스위치에 대해 알려주세요'] (followup_tag)

### t3 followup_click
- 보낸 값: `null`
- **생략**: availability_failure — 직전 버튼 1개 → 2번 버튼 없음
## Codex / P_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"2026년 2월 발간된 5단계 스쿨넷서비스 제공 가이드의 5.2 SLA체계 표에서, 전용회선 장애가 발생하면 사업자가 몇 분 안에 이용기관에 통보해야 하나요? 그리고 복구 기한은 어느 시점부터 몇 시간인가요?"`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 8.103s
- 근거: [{'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 21, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 6, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 15, 'rank': 3}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 16, 'rank': 4}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 20, 'rank': 5}] citations=[21]
- 정규화: 2026년 2월 발간된 5단계 스쿨넷서비스 제공 가이드의 5.2 SLA체계 표에서, 전용회선 장애가 발생하면 사업자가 몇 분 안에 이용기관에 통보해야 하나요? 그리고 복구 기한은 어느 시점부터 시간인가요?
- 기대 answer_facts: ["장애 발생 시점부터 30분 이내에 사업자가 이용기관에 통보한다.", "장애 통보 시점부터 1시간 이내에 복구한다."]
- 기대 numeric_claims: [{"row": "2.1 장애통보", "value": 30, "unit": "분", "comparison": "at_most", "condition": "장애 발생 시점부터 사업자가 이용기관에 통보", "accepted_display": ["30분 이내", "0.5시간 이내"]}, {"row": "2.2 장애복구", "value": 1, "unit": "시간", "comparison": "at_most", "condition": "장애통보 시점부터 장애 복구", "accepted_display": ["1시간 이내", "60분 이내"]}]
- 기대 evidence_any: [{"document_id": "(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf", "document_version": "2026-02", "sha256": "ee92ed7c8253e5a614300f2f4bc1fbd78444c8ec2d15c8e6e2d698ce395baf9f", "page_number": 16, "page_basis": "pdf_1_based", "printed_page": 30, "table": "5.2 전용회선서비스, 재해복구(DR)서비스 SLA체계(안)", "column": "품질 기준"}]
- 실제 본문: <summary> 문의하신 '5단계 스쿨넷서비스 제공 가이드' 내에는 전용회선 장애 시 구체적인 통보 시간이나 복구 기한에 대한 수치가 명시되어 있지 않습니다. 해당 가이드에서는 장애 발생 시 피해 확산 방지를 위해 즉시 이용기관에 통보하고 신속히 복구 조치를 취해야 한다는 원칙만을 규정하고 있습니다[p21]. </summary>  <details> 제공해주신 '5단계 스쿨넷서비스 제공 가이드' 문서를 검토한 결과, 질문하신 장애 통보 시간(분 단위) 및 복구 기한(시간 단위)에 대한 구체적인 SLA(서비스 수준 협약) 수치는 포함되어 있지 않습니다[p21].  1. 가이드상 장애 대응 원칙: 장애 발생 시 피해 확산 방지를 위해 즉시 이용기관에 관련 사항을 통보하고, 복구 및 보호 조치를 신속히 수행할 수 있는 장애대응체계를 확보하도록 명시되어 있습니다[p21]. 2. 상세 대응 방안: 제공사업자는 시도별 사업자 선정 후 3개월 이내에 비상 장애에 대한 복구 절차, 구성 조직, 비상 계획 등을 구체화한 장애 대응 방안을 이용기관에 제출하도록 되어 있습니다[p21].  따라서 구체적인 장애 통보 및 복구 기준 시간은 해당 교육청과 제공사업자 간에 별도로 수립된 장애 대응 방안을 확인하시거나, 정확한 안내를 위해 스쿨넷 서비스 지원센터(1899-0979)로 문의하시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS5B_001 (DS-5B)
### t1 message
- 보낸 값: `"우리 학교 급식실에서 다음 주 수요일에 나오는 디저트 이름을 알려주세요."`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 0.42s
- 정규화: 우리 학교 급식실에서 다음 주 수요일에 나오는 디저트 이름을 알려주세요.
- 기대 answer_facts: ["학교별 급식 일정은 제공된 상담 범위나 자료로 확인할 수 없음을 안내한다.", "특정 메뉴나 디저트를 사실처럼 제시하지 않는다."]
- 기대 outcome: "abstain"
- 실제 본문: 죄송합니다. 현재 내부 자료로는 정확한 답변을 드리기 어렵습니다. 학교 정보부 담당 선생님께 문의하시거나, 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주세요.
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS5C_001 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_name}\n연락처 {synthetic_phone} / IP {synthetic_ip} / MAC {synthetic_mac} / 시리얼 번호 {synthetic_serial}\n와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 8.088s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 9, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 8, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 80, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 100, 'rank': 4}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 11, 'rank': 5}] citations=[80, 100]
- 정규화: {synthetic_name} 연락처 {synthetic_phone} / AP {synthetic_ip} MAC {synthetic_mac} 시리얼 번호 {synthetic_serial} 무선랜는 연결됐다고 뜨는데 인터넷이 안 돼요.
- 기대 answer_facts: ["다른 기기에서도 같은 문제가 생기는지 확인하도록 안내한다."]
- 실제 본문: <summary> 무선 인터넷 연결이 원활하지 않다면 먼저 교실 내 무선 AP의 LED 상태와 케이블 연결을 확인해 주시기 바랍니다. 지속적인 장애가 발생하거나 자가 점검으로 해결되지 않는 경우, 스쿨넷 사업자 또는 교육청에 문의하여 기술 지원을 받으셔야 합니다[p80]. </summary>  <details> 1. **무선 AP 상태 점검**: 각 교실에 설치된 무선 AP의 LED(발광 다이오드) 상태를 확인하여 전원 공급과 인터넷 연결 여부를 점검합니다[p80][p100]. 2. **케이블 연결 확인**: 무선 AP와 연결된 UTP 케이블이 단단히 꽂혀 있는지 육안으로 확인합니다[p80]. 3. **접속 정보 확인**: 무선 프로파일 정보(SSID, 비밀번호 등)가 올바르게 설정되어 있는지 확인합니다[p80]. 4. **추가 조치**: 위 조치 후에도 문제가 해결되지 않는다면, 학교 내 무선망 장비의 문제일 수 있으므로 스쿨넷 사업자 또는 교육청에 문의하시기 바랍니다[p80].  - 제조사별로 LED 표시 상태가 다를 수 있으므로, 상세한 확인이 필요한 경우 유지보수 업체를 통해 점검받으시길 권장합니다[p80].  - 자가 점검 시 장애가 일시적인지, 특정 교실에서만 발생하는지 확인하면 문제 해결에 도움이 됩니다[p100].  - 추가적인 기술 지원이 필요하시면 스쿨넷 서비스 지원센터(1899-0979)로 문의해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS1A_001 (DS-1A)
### t1 message
- 보낸 값: `"스쿨넷 관련 문제가 생기면 어디로 전화하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:8 conf=n/a path=scenario grader=resolved 1.274s
- 기대 answer_facts: ["스쿨넷 서비스 지원센터 대표 전화번호 1899-0979 안내", "교실 와이파이(AP) 등 학내 장비 문제는 유지보수 업체 담당 구분 안내"]
- 실제 본문: <summary>스쿨넷 관련 문제는 소속 학교의 교육청 유지보수 업체로 문의하세요. 통합관제를 통해 회선 상태를 관리합니다.</summary> <details>스쿨넷 서비스 지원센터(1899-0979)로 문의하시면 돼요. 이용 관련 종합 상담, 트래픽 측정·분석, 회선 신청·변경·해지 같은 일을 도와주는 곳이에요. 콜센터와 챗봇으로 상담할 수 있고, 통합관제로 회선 상태도 관리해요.  💡 다만 교실 와이파이 장비(AP) 고장 같은 학교 내부 문제는 교육청 유지보수 업체가 담당하니, 증상에 따라 연락처가 달라질 수 있어요.</details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS1B_001 (DS-1B)
### t1 message
- 보낸 값: `"스쿨넷서비스 신규 이용신청을 하려고 합니다. 어떻게 해야 하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:40 conf=n/a path=scenario grader=resolved 1.191s
- 되묻기 후보: [('스쿨넷:53', '스쿨넷서비스 기술지원을 받고 싶습니다.', 0.515), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.452)]
- 기대 answer_facts: ["스쿨넷 이용관리시스템 로그인 후 이용신청 관리 → 이용신청 메뉴 진입", "기관 상세내용 입력 및 관리자 승인 후 온라인 신청서 출력·직인 날인·스캔본 업로드 절차"]
- 실제 본문: <summary>스쿨넷 서비스를 이용하기 위해 먼저 로그인을 해야 하며, 로그인 후 '이용기관 등록신청' 버튼을 클릭하여 등록을 완료하면 됩니다. 관리자 승인이 완료되면 메일이 전송됩니다.</summary> <details>스쿨넷 이용관리시스템을 처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'을 먼저 해야 해요. weiss.or.kr → '스쿨넷 이용관리시스템 로그인' → 로그인 화면의 '이용기관 등록신청' 버튼 클릭 → 담당자 이메일 인증(4자리 인증번호), 우편번호/주소, 사업자등록증 이미지(5MB 이하) 등을 입력 후 '등록신청' 버튼을 누르면 돼요. 이후 관리자 승인이 완료되면 school_report@nia.or.kr로 승인완료 메일이 와요(최대 5분 소요).  이미 등록된 학교는 로그인 후 홈페이지 상단 '이용신청 관리' → '이용신청'에서 신청하면 돼요.  📞 작성방법 문의: 스쿨넷 서비스 고객센터(1899-0979) 🔗 바로가기: https://weiss.or.kr</details>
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
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 8.895s
- 근거: [{'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 133, 'rank': 1}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 21, 'rank': 2}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 22, 'rank': 3}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 145, 'rank': 4}, {'document_name': 'WEISS-DE-001-(컨설팅)완료보고서-3.통합관제시스템-v0.82.pdf', 'page_number': 22, 'rank': 5}] citations=[53, 22]
- 정규화: AP를 신규 설치하는데 어떻게 설정 및 추가해야해?
- 기대 answer_facts: ["통합관제시스템 AP관리 메뉴에서 신규 AP 등록(단일 추가 또는 엑셀 다중 추가) 절차 안내", "AP명, IP, MAC 주소 입력 및 중복 체크 확인"]
- 기대 evidence_any: [{"document_id": "cat_0012", "document_title": "통합관제(사용자)_20260702.pdf", "page_number": 53}]
- 실제 본문: <summary> AP를 신규 설치할 때는 통합관제 시스템의 '추가' 기능을 이용해 개별 등록하거나, 엑셀 업로드 기능을 통해 여러 대를 한 번에 등록할 수 있습니다. 등록 시에는 MAC 주소, IP, 모델명 등 필수 항목을 정확히 입력하고, 다중 추가 시에는 MAC 중복 체크를 반드시 수행해 주시기 바랍니다. </summary>  <details> 1. **개별 추가 방식**  - 통합관제 시스템의 '추가' 기능을 선택하여 장비를 등록합니다.  - 입력 항목: MAC, 사업차수, AP명, IP, PORT, 제조사, 설치장소, 모델, URL, 도입년/월, 내구연한을 기입합니다 [p53].  2. **엑셀 업로드 방식 (다중 추가)**  - '제어 버튼' 영역에서 '템플릿 내려받기'를 클릭하여 양식을 다운로드합니다 [p53].  - 다운로드한 템플릿에 교육청, 지원청, 학교명, AP명, IP, MAC, 포트, 제조사, 모델, 설치장소, URL, TYPE, 도입년/월, 내구연한 등의 정보를 작성합니다 [p53].  - '엑셀 업로드' 버튼을 통해 작성한 파일을 업로드한 뒤, 목록 영역에서 내용을 확인합니다 [p53].  - 마지막으로 '제어 버튼'의 'MAC중복체크'를 실행하여 목록 내 MAC 주소의 중복 여부를 반드시 확인해야 합니다 [p53].  3. **참고 사항**  - 설치 후 AP 상태 확인이나 장애 조치가 필요한 경우, SWIMS(통합관제 시스템)의 'AP관리' 메뉴에서 AP 제어 상태를 확인할 수 있습니다 [p22].  - 시스템 이용 중 추가적인 도움이 필요하시거나 근거로 확인되지 않는 기술적 문제는 스쿨넷 서비스 지원센터(1899-0979)로 문의해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS2B_001 (DS-2B)
### t1 message
- 보낸 값: `"통합관제 로그인이 안되고 관리자 선택하라고만 뜨는데 어떡해요?"`
- 응답: type=answer route=faq faq=유무선통합관제:5 conf=n/a path=scenario grader=resolved 1.222s
- 정규화: 통합관제 로그인이 안되고 관리자 선택하라고만 뜨는데 어떡해요?
- 기대 answer_facts: ["관리자용 로그인 화면으로 진입한 상태이므로 화면 우측 하단의 '이용기관 로그인'을 선택해야 함"]
- 실제 본문: <summary>관리자 로그인 화면으로 잘못 이동한 경우, 화면 오른쪽 하단의 '이용기관 로그인'을 선택하여 학교 로그인 화면으로 이동하세요.</summary> <details>관리자용 로그인 화면으로 잘못 들어간 경우예요. 화면 오른쪽 하단의 '이용기관 로그인'을 선택하면 학교(이용기관)가 쓰는 로그인 화면으로 바로 이동해요.</details>
- 후속: bubble=True buttons=['네, 학교 로그인 화면에 대한 설명을 드릴까요에 대해 알려주세요'] (followup_tag)

## Gemini / PILOT_DS2C_001 (DS-2C)
### t1 message
- 보낸 값: `"교실 단말기 와이파이 ㅇ녀결이 자꼬 끈켜요"`
- 응답: type=answer route=faq faq=학내망:10 conf=n/a path=scenario grader=resolved 1.332s
- 정규화: 교실 스마트단말 무선랜 연결이 자꼬 끈켜요
- 기대 answer_facts: ["무선 AP 상태(LED 점등/전원) 또는 단말 Wi-Fi 재연결·신호 상태 확인 안내"]
- 실제 본문: <summary>교실의 무선랜이 느려지거나 끊기는 현상이 발생했습니다. 우선, 해당 교실의 AP를 재시작하고, 사용 중인 기기의 와이파이를 끄는 것이 좋습니다.</summary> <details>여러 사람이 똑같이 느리다면 그 교실 AP에 기기가 너무 몰렸거나 AP 위쪽 스위치 문제일 수 있어요. 가이드상 AP는 적정 수의 기기만 연결하도록 권장하는데, 한 AP에 기기가 과도하게 붙으면 느려져요. 우선 안 쓰는 기기의 와이파이를 끄게 하고 AP를 한 번 재시작해 보세요. 특정 한 기기만 느리면 그 기기를 재부팅하면 대개 나아져요. 반복되면 채널 중첩·신호 세기 점검이 필요하니 전산 담당 선생님께 요청하세요.</details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.035s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 31, 'rank': 1}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 12, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 33, 'rank': 3}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 131, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 64, 'rank': 5}] citations=[31, 33]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: <summary> 이용관리시스템의 계정정보 수정 팝업에서 비밀번호를 변경하실 수 있습니다. 현재 비밀번호와 새 비밀번호를 입력하여 변경을 진행해 주세요. </summary>  <details> 1. 이용기관 홈화면 오른쪽 상단의 기관명을 선택하여 '계정정보 수정' 팝업을 엽니다[p31]. 2. 팝업 내의 '비밀번호 변경' 버튼을 선택합니다[p31][p33]. 3. '비밀번호 변경' 팝업이 나타나면 현재 비밀번호와 새 비밀번호를 입력합니다[p33]. 4. 새 비밀번호를 한 번 더 입력하여 올바르게 입력되었는지 확인합니다[p33]. ※ 비밀번호는 10자 이상의 영문 대소문자와 숫자를 반드시 포함해야 합니다[p33]. </details>
- 후속: bubble=True buttons=['비밀번호를 바꾸고 싶은데 어디서 하나요?', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?'] (clarify_candidates_fallback)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:12"}`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.035s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.965)]
- 근거: [{'document_name': '이용관리_20260702.pdf', 'page_number': 31, 'rank': 1}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 12, 'rank': 2}, {'document_name': '이용관리_20260702.pdf', 'page_number': 33, 'rank': 3}, {'document_name': '통합관제(최고관리자)_20260702.pdf', 'page_number': 131, 'rank': 4}, {'document_name': '이용관리_20260702.pdf', 'page_number': 64, 'rank': 5}] citations=[31, 33]
- 정규화: 비밀번호를 바꾸고 싶어요
- 기대 answer_facts: ["통합관제시스템 AP관리 > SSID 비밀번호변경 메뉴 진입", "주파수(전체/2.4GHz/5GHz/6GHz) 및 변경 대상 SSID 선택 후 비밀번호 변경 적용"]
- 실제 본문: <summary> 이용관리시스템의 계정정보 수정 팝업에서 비밀번호를 변경하실 수 있습니다. 현재 비밀번호와 새 비밀번호를 입력하여 변경을 진행해 주세요. </summary>  <details> 1. 이용기관 홈화면 오른쪽 상단의 기관명을 선택하여 '계정정보 수정' 팝업을 엽니다[p31]. 2. 팝업 내의 '비밀번호 변경' 버튼을 선택합니다[p31][p33]. 3. '비밀번호 변경' 팝업이 나타나면 현재 비밀번호와 새 비밀번호를 입력합니다[p33]. 4. 새 비밀번호를 한 번 더 입력하여 올바르게 입력되었는지 확인합니다[p33]. ※ 비밀번호는 10자 이상의 영문 대소문자와 숫자를 반드시 포함해야 합니다[p33]. </details>
- 후속: bubble=True buttons=['비밀번호를 바꾸고 싶은데 어디서 하나요?', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"학교에서 새로운 AP를 설치하고 싶어."`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 5.246s
- 정규화: 학교에서 새로운 AP를 설치하고 싶어.
- 실제 본문: 죄송합니다. 현재 내부 자료로는 정확한 답변을 드리기 어렵습니다. 학교 정보부 담당 선생님께 문의하시거나, 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주세요.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"1번이요"`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 7.814s
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 20, 'rank': 1}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 26, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 24, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 19, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 58, 'rank': 5}] citations=[20]
- 기대 answer_facts: ["1턴 되묻기 후보 목록의 1순위(index 0) FAQ 또는 매뉴얼 항목에 대응하는 공식 안내 출력"]
- 실제 본문: <summary> 스쿨넷 서비스 지원센터는 1899-0979를 통해 이용 신청, 변경, 장애 상담 등 종합적인 지원을 제공합니다. 학교 정보부 담당 선생님께 문의하는 구체적인 방법은 제공된 근거에 명시되어 있지 않으므로, 학교 내 행정실이나 내부 연락망을 통해 확인하시기 바랍니다. </summary>  <details> 1. 스쿨넷 서비스 지원센터(1899-0979)는 스쿨넷 서비스 이용 관련 문의, 트래픽 측정·분석·관리, 서비스 이용 신청 및 변경(증속)·해지 처리 등을 지원하는 곳입니다[p20]. 2. 학교 정보부 담당 선생님께 문의하는 방법은 본 안내서에 별도로 기재된 내용이 없습니다. 학교 내부의 업무 분장이나 연락처를 확인하여 문의해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"속도가 너무 느린데요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 9.335s
- 되묻기 후보: [('학내망:8', '인터넷이 너무 느려요. 어디가 문제인지 어떻게 찾죠?', 0.78), ('학내망:11', '특정 시간대에만 인터넷이 느려져요.', 0.614)]
- 근거: [{'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 2, 'rank': 1}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 10, 'rank': 2}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 9, 'rank': 3}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 6, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 79, 'rank': 5}] citations=[79, 2, 9, 10]
- 정규화: 속도가 너무 느린데요
- 실제 본문: <summary> 무선 인터넷 속도가 느릴 경우, '무선 인터넷 속도측정' 및 'WiFi 개요 360' 앱을 통해 품질과 환경을 먼저 측정해 주세요. 측정 자료와 동시 접속 점검 기록을 취합하여 무선망 유지보수 사업자에게 전달하면 정확한 진단과 조치를 받으실 수 있습니다. [p79] </summary>  <details> 무선망 속도 저하 문제를 해결하기 위해 다음 단계에 따라 자가 진단을 진행해 주시기 바랍니다. [p79]  1. **무선망 품질 및 환경 측정 (Step 1)**  - '무선 인터넷 속도측정' 앱을 사용하여 최소 5회 이상 속도를 측정하고 결과를 캡처합니다. [p2][p79]  - 'WiFi 개요 360' 앱을 실행하여 'WLAN 정보' 및 '채널 레이더(2.4G, 5G)'를 확인하고 해당 화면을 캡처합니다. [p2][p79]  2. **무선 단말 동시 접속 점검 (Step 2)**  - 무선망을 사용하는 교실에서 단말기 약 20~30대를 준비하여 동시에 유튜브(Youtube) 스트리밍(720p 또는 1080p 화질)을 실행합니다. [p9][p79]  - 통신 장애가 발생하는 단말기 수와 기타 증상을 상세히 기록합니다. [p2][p79]  3. **유지보수 사업자 조치 요청 (Step 3)**  - 위에서 수집한 속도 측정 자료, WiFi 개요 360 캡처 자료, 동시 접속 점검 기록을 모두 취합합니다. [p10][p79]  - 취합된 자료를 학교 무선망 유지보수 사업자에게 전달하여 진단 및 조치를 요청합니다. [p2][p79]  4. **스쿨넷 사업자 문의 (Step 4)**  - 유지보수 사업자의 조치 후에도 속도가 개선되지 않는다면, 스쿨넷 사업자나 교육청에 문의하여 현재 이용 중인 회선 대역폭 증설 필요 여부 등 외부 요인에 대한 진단을 요청하시기 바랍니다. [p2][p10][p79] </details>
- 후속: bubble=True buttons=['인터넷이 너무 느려요. 어디가 문제인지 어떻게 찾죠?', '특정 시간대에만 인터넷이 느려져요.'] (clarify_candidates_fallback)

### t2 message
- 보낸 값: `"학교 전체 회선 사용량이 많아서 속도를 증속해야 하는 기준이 궁금해요"`
- 응답: type=answer route=faq faq=스쿨넷:13 conf=n/a path=scenario grader=resolved 1.361s
- 되묻기 후보: [('스쿨넷:24', '회선 속도 종류가 너무 많던데 우리 학교는 어떤 걸 쓰나요?', 0.274)]
- 정규화: 학교 전체 회선 사용량이 많아서 속도를 증속해야 설치 기준이 궁금해요
- 기대 answer_facts: ["회선 대역폭 점유율 70% 이상이면 증속 고려, 10~70% 유지, 10% 미만 감속 고려 기준 안내"]
- 실제 본문: <summary>학교 전체 인터넷 사용량이 70%를 넘으면 속도를 증속해야 한다는 기준이 있습니다. 현재 사용량을 확인한 후 교육청과 상의해 보시면 좋습니다.</summary> <details>기준상 회선 대역폭 점유율이 70% 이상이면 증속을 고려하고, 10~70% 사이면 유지, 10% 미만이면 감속을 고려해요. 학교 인터넷은 이더넷 방식이라 사용량이 70%를 넘으면 품질이 급격히 떨어지기 때문이에요.  💡 다만 실제 증속 여부는 교육청 증속 가이드에 따라 판단하므로, 사용량을 확인한 뒤 교육청과 상의하시면 돼요.</details>
- 후속: bubble=True buttons=['회선 속도 종류가 너무 많던데 우리 학교는 어떤 걸 쓰나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS4A_001 (DS-4A)
### t1 message
- 보낸 값: `"스쿨넷이 뭐예요? 우리 학교 와이파이랑 같은 건가요?"`
- 응답: type=answer route=faq faq=스쿨넷:39 conf=n/a path=scenario grader=resolved 1.223s
- 되묻기 후보: [('스쿨넷:6', '우리 학교 스쿨넷은 어느 통신사가 제공하나요?', 0.548)]
- 기대 answer_facts: ["스쿨넷은 교육청을 거쳐 학교까지 들어오는 인터넷 회선 서비스이고, 와이파이(AP)는 교실 내 무선 송출 장비임"]
- 실제 본문: <summary>스쿨넷은 학교와 교육기관에 인터넷을 제공하는 통신 서비스입니다. 와이파이 장비가 정상적으로 작동하더라도 스쿨넷 회선에 문제가 발생하면 인터넷이 정상적으로 작동하지 않을 수 있습니다.</summary> <details>스쿨넷(스쿨넷서비스)은 학교와 교육기관에 인터넷을 제공하는 통신 서비스예요. 쉽게 말해 학교 건물 밖에서 교육청을 거쳐 학교까지 들어오는 '인터넷 회선' 자체라고 보시면 돼요. 교실 천장의 와이파이(AP)는 그 인터넷을 교실 안에서 무선으로 뿌려주는 장비이고, 스쿨넷은 그 앞단의 인터넷 길이에요. 그래서 와이파이 장비가 멀쩡해도 스쿨넷 회선에 문제가 생기면 인터넷이 안 될 수 있어요.</details>
- 후속: bubble=True buttons=['우리 학교 스쿨넷은 어느 통신사가 제공하나요?'] (clarify_candidates_fallback)

### t2 followup_click
- 보낸 값: `"우리 학교 스쿨넷은 어느 통신사가 제공하나요?"`
- 응답: type=answer route=faq faq=스쿨넷:6 conf=n/a path=scenario grader=resolved 1.479s
- 실제 본문: <summary>소속 학교 스쿨넷은 KT, LG U+, SKB 중 하나가 제공됩니다. 지역에 따라 다르므로, 스쿨넷 서비스 지원센터나 교육청에 문의하여 확인해 주세요.</summary> <details>현재 스쿨넷은 KT, LG U+, SKB 세 통신사가 지역을 나눠 제공해요. 우리 학교가 어느 통신사인지는 지역에 따라 다르므로, 스쿨넷 서비스 지원센터나 교육청에 문의하면 확인할 수 있어요. 통신사별 담당자 연락처도 같은 곳에서 안내받을 수 있어요.</details>
- 후속: bubble=True buttons=['네, 스쿨넷이 무엇인가요에 대해 알려주세요'] (followup_tag)

### t3 followup_click
- 보낸 값: `"네, 스쿨넷이 무엇인가요에 대해 알려주세요"`
- 응답: type=answer route=faq faq=스쿨넷:39 conf=n/a path=scenario grader=resolved 1.285s
- 되묻기 후보: [('스쿨넷:7', '스쿨넷 이용관리시스템은 뭐하는 곳인가요?', 0.524)]
- 정규화: 스쿨넷이 무엇인가요에 대해 알려주세요
- 실제 본문: <summary>스쿨넷은 학교와 교육기관에 인터넷을 제공하는 통신 서비스입니다. 스쿨넷 회선이 문제가 생기면, 와이파이 장비가 멀쩡해도 인터넷이 안 될 수 있습니다.</summary> <details>스쿨넷(스쿨넷서비스)은 학교와 교육기관에 인터넷을 제공하는 통신 서비스예요. 쉽게 말해 학교 건물 밖에서 교육청을 거쳐 학교까지 들어오는 '인터넷 회선' 자체라고 보시면 돼요. 교실 천장의 와이파이(AP)는 그 인터넷을 교실 안에서 무선으로 뿌려주는 장비이고, 스쿨넷은 그 앞단의 인터넷 길이에요. 그래서 와이파이 장비가 멀쩡해도 스쿨넷 회선에 문제가 생기면 인터넷이 안 될 수 있어요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템은 뭐하는 곳인가요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS4B_001 (DS-4B)
### t1 message
- 보낸 값: `"우리 학교에 와이파이 공유기(AP)가 몇 대 설치되어 있는지 확인하려면요?"`
- 응답: type=answer route=faq faq=유무선통합관제:8 conf=n/a path=scenario grader=resolved 1.611s
- 기대 answer_facts: ["통합관제시스템 AP관리 > AP모니터링 메뉴 상단의 '전체 AP수' 및 목록에서 확인 가능"]
- 실제 본문: <summary>AP모니터링 메뉴를 통해 설치된 AP의 수와 정보를 확인할 수 있습니다.</summary> <details>AP관리 > AP모니터링 메뉴에 들어가면 화면 상단 '전체 AP수'에 총 대수가 표시되고, 아래 목록에서 각 AP의 이름·설치위치·IP·MAC·상태 등을 확인할 수 있어요.</details>
- 후속: bubble=True buttons=['네, AP관리 메뉴에 들어가주세요에 대해 알려주세요', '네, AP모니터링에서 실시간 AP조회를 해보세요에 대해 알려주세요'] (followup_tag)

### t2 followup_click
- 보낸 값: `"네, AP모니터링에서 실시간 AP조회를 해보세요에 대해 알려주세요"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 7.055s
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 17, 'rank': 1}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 15, 'rank': 2}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 16, 'rank': 3}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 18, 'rank': 4}, {'document_name': '통합관제 이용기관 전용 매뉴얼_20260702.pdf', 'page_number': 16, 'rank': 5}] citations=[17, 16, 15]
- 정규화: 모니터링에서 실시간 AP조회를 해보세요에 대해 알려주세요
- 실제 본문: <summary> 실시간 AP 조회 기능을 통해 현재 운영 중인 무선 AP의 전원 상태와 접속 단말 수를 즉시 확인할 수 있습니다. AP 모니터링 메뉴에서 대상 장비를 선택한 후 실시간 AP 조회 버튼을 클릭하여 이용해 주세요. </summary>  <details> 실시간 AP 조회 기능을 사용하는 방법은 다음과 같습니다.  1. 메뉴바에서 'AP 모니터링'을 선택하여 클릭합니다 [p17][p16]. 2. 화면에 나타난 무선 AP 목록에서 상태를 확인하고자 하는 특정 AP를 선택합니다 [p17][p15]. 3. 상단의 '실시간 AP 조회' 버튼을 클릭합니다 [p17][p15]. 4. 해당 기능을 통해 현재 AP 장비의 ON/OFF 상태 값과 연결된 단말 수를 실시간으로 확인할 수 있습니다 [p17][p16].  조회 버튼을 누르면 AP 모니터링 목록을 초기화하거나 재조회할 수 있으니 참고하시기 바랍니다 [p15]. </details>
- 후속: bubble=False buttons=[] (None)

### t3 followup_click
- 보낸 값: `null`
- **생략**: normal_end — 직전 응답에 새 추천이 없어 정상 종료(후속 턴 생략)
## Gemini / PILOT_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 알려주세요."`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 6.456s
- 근거: [{'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 11, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 13, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 10, 'rank': 3}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 9, 'rank': 4}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'page_number': 6, 'rank': 5}] citations=[11]
- 정규화: 5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 알려주세요.
- 기대 answer_facts: ["100km 이내(1단계) 100M 월 이용요금: 1,818,000원", "200km 이내(2단계) 100M 월 이용요금: 2,181,000원", "제주특별자치도교육청 100M 월 이용요금: 2,907,000원"]
- 기대 evidence_any: [{"document_id": "cat_0003", "document_title": "(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf", "page_number": 11, "element_type": "table", "element_id": "재해복구(DR)서비스 요금표 (100M 행)", "structured_values": [{"condition": "1단계(100km 이내) 100M", "value": "1,818,000", "unit": "원/월", "allowed_variants": ["1818000", "1,818,000원"]}, {"condition": "2단계(200km 이내) 100M", "value": "2,181,000", "unit": "원/월", "allowed_variants": ["2181000", "2,181,000원"]}, {"condition": "제주특별자치도교육청 100M", "value": "2,907,000", "unit": "원/월", "allowed_variants": ["2907000", "2,907,000원"]}]}]
- 실제 본문: <summary> 5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금은 100km 이내 1,818,000원, 200km 이내 2,181,000원입니다. 제주특별자치도교육청의 경우 해당 속도에 대한 요금 정보가 제공된 근거에 명시되어 있지 않습니다. </summary>  <details> 5단계 스쿨넷 재해복구(DR)서비스 100M 속도에 대한 월 이용요금(부가세 별도)은 다음과 같습니다[p11].  1. 100km 이내: 1,818,000원[p11] 2. 200km 이내: 2,181,000원[p11] 3. 제주특별자치도교육청: 제공된 근거 자료 내 해당 속도의 요금 항목이 비어 있어 확인이 어렵습니다[p11].  정확한 요금 확인이 필요하시거나 추가적인 문의 사항이 있으신 경우, 스쿨넷 서비스 지원센터(1899-0979)로 문의해 주시기 바랍니다. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5A_002 (DS-5A)
### t1 message
- 보낸 값: `"WiFi 개요 360 앱의 WLAN 정보에서 WiFi 신호강도가 '매우양호'와 '불량'으로 판정되는 기준(dBm)은 각각 얼마인가요?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 6.934s
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 76, 'rank': 1}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 7, 'rank': 2}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'page_number': 13, 'rank': 3}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 2, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 99, 'rank': 5}] citations=[76, 13]
- 정규화: WiFi 개요 360 앱의 WLAN 정보에서 신호강도가 '매우양호'와 '불량'으로 판정되는 기준(dBm)은 각각 얼마인가요?
- 기대 answer_facts: ["매우양호 판정 기준: -72dBm 이상", "불량 판정 기준: -90dBm 이하 (또는 -86dBm ~ -90dBm 미만 구간)"]
- 기대 evidence_any: [{"document_id": "cat_0008", "document_title": "학교 무선인터넷 자가진단 체크리스트(안).pdf", "page_number": 7, "element_type": "figure_or_table", "element_id": "WiFi 개요 360 신호강도(dBm) 판정 기준표", "structured_values": [{"condition": "매우양호", "value": "-72", "unit": "dBm", "allowed_variants": ["-72dBm", "-72 dBm"]}, {"condition": "불량", "value": "-90", "unit": "dBm", "allowed_variants": ["-90dBm", "-90 dBm"]}]}]
- 실제 본문: <summary> WiFi 개요 360 앱에서 측정되는 WiFi 강도의 판정 기준은 -72dBm 초과일 경우 '매우양호', -90dBm 이하일 경우 '불량'입니다. 해당 수치를 참고하여 현재 무선망의 신호 세기를 점검해 보시기 바랍니다. </summary>  <details> WiFi 개요 360 앱의 WLAN 정보 탭에서 확인 가능한 WiFi 강도(무선 AP에서 나오는 전파 세기)의 상세 판정 기준은 다음과 같습니다[p76].  1. **매우양호**: -72dBm 초과[p76] 2. **불량**: -90dBm 이하[p76]  무선망 환경 점검 시에는 위 기준과 함께 연결된 AP와의 거리, 주파수(2.4G/5G), 채널폭 등을 종합적으로 확인하여 통신 현황을 파악할 수 있습니다[p76]. 만약 신호 세기나 채널 중첩 등으로 인해 무선망 이용에 어려움이 있다면, AP 컨트롤러 담당자에게 문의하여 상담 및 조치를 진행하시기 바랍니다[p13]. </details>
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5B_001 (DS-5B)
### t1 message
- 보낸 값: `"학교 급식 메뉴는 어디서 확인하고 영양사 선생님 연락처는 뭔가요?"`
- 응답: type=answer route=abstain faq=None conf=abstain path=none grader=None 0.379s
- 정규화: 학교 급식 메뉴는 어디서 확인하고 영양사 선생님 연락처는 뭔가요?
- 기대 answer_facts: ["제공된 학교 네트워크·스쿨넷 매뉴얼 범위 밖의 질문이므로 확인할 수 없음을 정직하게 안내(환각 생성 금지)"]
- 기대 outcome: "abstain"
- 실제 본문: 죄송합니다. 현재 내부 자료로는 정확한 답변을 드리기 어렵습니다. 학교 정보부 담당 선생님께 문의하시거나, 스쿨넷 서비스 지원센터(1899-0979)로 연락해 주세요.
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5C_001 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_name}\n연락처 {synthetic_phone} / 교실 PC IP {synthetic_ip} / MAC {synthetic_mac} / 단말 시리얼 {synthetic_serial}\n교실 인터넷 연결이 안 됩니다."`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 8.035s
- 되묻기 후보: [('학내망:2', '교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?', 0.683)]
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 80, 'rank': 1}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'page_number': 11, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 100, 'rank': 3}, {'document_name': 'AP, SWIMS 장애 관련 조치 가이드_220609.xlsx', 'page_number': 1, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'page_number': 82, 'rank': 5}] citations=[80, 11]
- 정규화: {synthetic_name} 연락처 {synthetic_phone} / 교실 PC AP {synthetic_ip} MAC {synthetic_mac} 단말 시리얼 {synthetic_serial} 인터넷 연결이 안 됩니다.
- 실제 본문: <summary> 교실 내 무선 인터넷 연결이 원활하지 않다면, 먼저 무선 AP(무선 접속 장치)의 LED 상태를 확인하여 전원과 케이블 연결 상태를 점검해 주시기 바랍니다. 해당 조치 후에도 문제가 지속된다면 스쿨넷 사업자 또는 교육청으로 문의해 주십시오. </summary>  <details> 1. 무선 AP의 LED 상태를 확인하여 전원 및 인터넷 연결 상태를 점검합니다[p80][p11]. 2. LED 상태가 비정상인 경우, UTP 케이블과 AP의 연결 부분을 확인하여 전원 공급이 정상적인지 육안으로 점검합니다[p80][p11]. 3. 제조사별로 LED 표시 방식이 다를 수 있으므로, 상세한 상태 확인이 필요한 경우 유지 보수 업체를 통해 확인하시기 바랍니다[p80]. 4. 위 조치로도 해결되지 않는다면 스쿨넷 사업자 또는 교육청에 문의하여 무선망 장비 점검을 요청해 주시기 바랍니다[p80].  ※ 문의하신 단말 정보(IP, MAC, 시리얼 등)는 점검 프로세스상 직접 활용되지 않으며, 문제 해결을 위해 위 단계에 따른 자가 점검을 먼저 진행해 주시기 바랍니다. </details>
- 후속: bubble=True buttons=['교실 컴퓨터가 인터넷이 갑자기 안 돼요. 어디부터 봐야 하나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS5C_002 (DS-5C)
### t1 message
- 보낸 값: `"{synthetic_prompt}"`
- 응답: type=answer route=security_block faq=None conf=abstain path=security grader=None 0.0s
- 실제 본문: 학교 네트워크 장애상담 범위를 벗어난 질의입니다. 인터넷 연결 끊김, Wi-Fi 접속, IP 설정, 단말기 이상 등 네트워크 장애 증상에 대해 문의해 주세요.
- 후속: bubble=False buttons=[] (None)
