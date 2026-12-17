# 수동 검수용 대조표 (자동 생성)

## Claude / CL_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"학교 와이파이 설정을 좀 바꾸고 싶어요."`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 81.731s
- 되묻기 후보: [('유무선통합관제:11', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.', 0.988), ('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.928)]
- 정규화: 학교 무선랜 설정을 좀 바꾸고 싶어요.
- 실제 본문: 감사합니다. 혹시 **① 학교 와이파이 이름(SSID)을 바꾸고 싶어요.**, **② 우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:11"}`
- 응답: type=answer route=faq faq=유무선통합관제:11 conf=n/a path=scenario grader=resolved 109.55s
- 되묻기 후보: [('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.928), ('스쿨넷:41', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?', 0.914)]
- 정규화: 학교 무선랜 설정을 좀 바꾸고 싶어요.
- 기대 answer_facts: ["AP관리 > SSID 이름변경 메뉴에서 대상 AP를 선택한다.", "오른쪽 SSID 목록에서 SSID를 고르고 '변경'을 눌러 새 이름을 입력한다."]
- 실제 본문: <summary>학교 무선랜 설정을 변경하려면, SSID 이름을 변경하는 방법을 따라야 합니다. 먼저 대상 AP를 선택하고, 해당 AP의 SSID 목록에서 원하는 SSID를 선택한 뒤, '변경'을 눌러 새 이름을 입력하면 됩니다.</summary> <details>AP관리 > SSID 이름변경 메뉴에서 왼쪽 AP 목록 중 대상 AP를 선택하면 오른쪽에 해당 AP의 SSID 목록이 나타나요. 원하는 SSID를 선택하고 '변경'을 눌러 새 이름을 입력하면 돼요.</details>
- 후속: bubble=True buttons=['우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', '스쿨넷서비스 속도를 변경하고 싶습니다. 어떻게 해야 하나요?'] (clarify_candidates_fallback)

## Claude / CL_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"로그인이 안 돼요"`
- 응답: type=answer route=faq faq=유무선통합관제:52 conf=n/a path=scenario grader=resolved 14.592s
- 되묻기 후보: [('유무선통합관제:2', '학교 유무선 통합 플랫폼(WEISS)을 처음 쓰는데 로그인이 안 돼요. 어떻게 시작해야 하나요?', 0), ('유무선통합관제:7', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?', 0)]
- 실제 본문: <summary>로그인 시스템 중 하나인 학교 유무선 통합 플랫폼(WEISS)을 먼저 확인해 보세요. 아이디와 비밀번호를 확인하고, 처음 사용 시 계정 신청이 필요할 수 있습니다.</summary> <details>로그인이 안 되시면, 사용하시는 시스템에 맞춰 아래를 확인해 주세요.  ① 학교 유무선 통합 플랫폼(WEISS, 통합관제) - weiss.or.kr에서 '학교 유무선 통합 플랫폼 로그인'을 누르고 아이디·비밀번호를 입력해요. - 처음 쓰시면 로그인 화면의 '계정 신청'으로 계정부터 신청해야 해요. - 비밀번호 변경: 로그인 후 사용자 이름 → '사용자 수정' → '비밀번호 변경'  ② 스쿨넷 이용관리시스템(회선 이용 신청) - weiss.or.kr에서 '스쿨넷 이용관리시스템 로그인'을 누르고, 기관명을 입력해 목록에서 고른 뒤 비밀번호를 입력해요. - 처음 쓰시면 '이용기관 등록신청'이 먼저이고, 승인 메일을 받은 뒤 로그인할 수 있어요. - "관리자를 선택하세요"가 보이면 오른쪽 아래 '이용기관 로그인'을 누르세요. - 비밀번호를 잊었으면: 기관명 선택 → '비밀번호 초기화' → 등록 때 쓴 담당자 이메일 입력 → school_report@nia.or.kr에서 안내 메일이 와요. - 문의: 스쿨넷 서비스 지원센터 1899-0979  ③ SWIMS(학교 와이파이 통합 운영 관리, 일부 교육청) - swims.or.kr에 접속해요. 아이디와 초기 비밀번호는 교육청이 학교별로 안내하며, 첫 로그인 후 반드시 비밀번호를 바꿔야 해요. - 계정을 잃어버렸으면: 학교무선망기술지원센터 1588-5509  어느 시스템인지 알려주시면 더 자세히 안내해 드릴게요.</details>
- 후속: bubble=True buttons=['학교 유무선 통합 플랫폼(WEISS)을 처음 쓰는데 로그인이 안 돼요. 어떻게 시작해야 하나요?', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?'] (clarify_candidates_fallback)

### t2 message
- 보낸 값: `"2번이요"`
- 응답: type=answer route=faq faq=유무선통합관제:2 conf=n/a path=scenario grader=resolved 34.051s
- 실제 본문: <summary>먼저 소속 학교의 계정 신청을 진행하세요. weiss.or.kr 웹사이트 접속 후, '학교 유무선 통합 플랫폼 로그인'을 선택하고, 아이디, 이름, 소속 학교, 비밀번호, 이메일, 휴대폰번호를 입력하여 신청하면 됩니다.</summary> <details>처음 사용하시는 경우 로그인 전에 '계정 신청'을 먼저 해야 해요. weiss.or.kr 접속 → '학교 유무선 통합 플랫폼 로그인' 선택 → 로그인 화면 하단 '계정 신청' 버튼 클릭 → 아이디, 이름, 소속, 비밀번호, 이메일, 휴대폰번호를 입력(*표시 항목 필수)하고 저장하면 신청이 완료돼요. 이메일은 이메일 형식으로, 휴대폰번호는 '-' 없이 숫자만 입력하세요.  🔗 바로가기: https://weiss.or.kr</details>
- 후속: bubble=False buttons=[] (None)

## Claude / CL_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"수업 시간만 되면 인터넷이 버벅거려요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 3.806s
- 되묻기 후보: [('무선망:19', '수업 중에 학생 태블릿이 동시에 쓰면 자꾸 버벅여요.', 0.918), ('학내망:10', '와이파이가 수업 중에 자꾸 끊기고 느려요.', 0.735)]
- 정규화: 수업 시간만 되면 인터넷이 버벅거려요
- 실제 본문: 감사합니다. 혹시 **① 수업 중에 학생 태블릿이 동시에 쓰면 자꾸 버벅여요.**, **② 와이파이가 수업 중에 자꾸 끊기고 느려요.** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"교실에서 학생 태블릿 25대가 한꺼번에 와이파이로 영상을 볼 때만 그래요."`
- 응답: type=answer route=faq faq=무선망:19 conf=n/a path=scenario grader=resolved 23.052s
- 되묻기 후보: [('학내망:10', '와이파이가 수업 중에 자꾸 끊기고 느려요.', 0.227)]
- 정규화: 교실에서 학생 단말 25대가 한꺼번에 무선랜으로 영상을 볼 때만 그래요.
- 기대 answer_facts: ["여러 대가 동시에 접속하면 AP 부하로 느려질 수 있다.", "태블릿 20대 정도로 유튜브(720p 또는 1080p)를 동시에 재생해 끊기는 단말 수와 증상을 기록한다.", "기록을 유지보수 업체에 전달한다."]
- 기대 evidence_any: [{"document_id": "doc-8bc422d9", "page_number": 9, "location": "2.3 무선단말 동시접속에 대한 점검방안", "values": [{"name": "테스트 단말 수", "value": "20~30", "unit": "대", "condition": "Youtube 720p 또는 1080p 동시 스트리밍"}]}]
- 실제 본문: <summary>교실에서 학생 25대가 한꺼번에 무선랜으로 영상을 볼 때 버벅거림이 심해진다면, 해당 교실의 AP 용량/설정 문제를 확인하고 유지보수 업체에 보고하세요.</summary> <details>여러 대가 한꺼번에 접속하면 AP가 감당하는 양이 많아져 느려질 수 있어요. 실제로 그런지 확인하려면, 그 교실에서 태블릿 20대 정도를 동시에 유튜브(720p 또는 1080p)로 틀어보고 끊기는 단말 수와 증상을 적어두면 AP 용량/설정 문제인지 판단하는 좋은 근거가 돼요. 이 기록을 유지보수 업체에 전달하시면 돼요.</details>
- 후속: bubble=True buttons=['와이파이가 수업 중에 자꾸 끊기고 느려요.'] (clarify_candidates_fallback)

## Claude / CL_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"SWIMS에 나오는 AP 접속 단말 수가 실제 교실 기기 수랑 달라요. 얼마마다 갱신되는 건가요?"`
- 응답: type=answer route=rag3x faq=None conf=low path=text grader=resolved 331.864s
- 근거: [{'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 22, 'rank': 1}, {'document_name': 'WEISS-DE-001-(컨설팅)완료보고서-3.통합관제시스템-v0.82.pdf', 'document_id': 'weiss-de-001-3-v0-82-f69ab0fd', 'page_number': 60, 'rank': 2}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 14, 'rank': 3}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 13, 'rank': 4}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 14, 'rank': 5}] citations=[]
- 정규화: SWIMS에 나오는 AP 접속 단말 수가 실제 교실 기기 수랑 달라요. 얼마마다 갱신되는 건가요?
- 기대 answer_facts: ["AP가 SWIMS로 정보를 전달해 30분 단위로 수집한다.", "실제 접속한 단말 수와 차이가 있을 수 있다."]
- 기대 numeric_claims: [{"name": "SWIMS 접속 단말 수 수집 주기", "value": 30, "unit": "분", "accepted_forms": ["30분", "30분 단위", "30분마다"], "condition": "AP→SWIMS 정보 전달 방식"}]
- 기대 evidence_any: [{"document_id": "0-1v-20p-2023-a874b961", "document_file_sha256": "46529eaa6cb8befdfab4b6e004f6c430ce407bd243fb88bf27297b70b7d84eaa", "page_number": 22, "page_basis": "PDF 1부터 센 물리 쪽(인쇄 쪽 번호 없음)", "table_id": "7. AP, SWIMS 장애 관련 조치가이드(2/2) > 조치가이드 표", "cell": {"row": "장애유형=SWIMS 연동 관련 / 장애내역=AP 접속 단말수 확인", "column": "조치방안"}}]
- 실제 본문: <summary> SWIMS에서 AP 접속 단말 수와 갱신 주기를 확인하려면, SWIMS의 사용자 가이드라인이나 실제 시스템 로그, 또는 관련 기술 문서를 참조해야 합니다. </summary> <details> - SWIMS에서 AP 접속 단말 수와 갱신 주기를 확인하려면, SWIMS의 사용자 가이드라인이나 실제 시스템 로그, 또는 관련 기술 문서를 참조하세요. - SWIMS의 사용자 가이드라인은 <a href="p53">★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf p53</a>와 <a href="p22">★23년 학교 유무선 운영·관리 안내서_최종.pdf p22</a>에 포함되어 있습니다. - 실제 시스템 로그나 관련 기술 문서를 찾는 데 도움이 될 수 있는 추가 참고 문서는 <a href="p60">WEISS-DE-001-(컨설팅)완료보고서-3.통합관제시스템-v0.82.pdf p60</a>와 <a href="p14">★23년 학교 유무선 운영·관리 안내서_최종.pdf p14</a>입니다. - SWIMS의 주요 기능과 관련된 정보는 <a href="p14">★23년 학교 유무선 운영·관리 안내서_최종.pdf p14</a>와 <a href="p14">★. 무선랜 구축운영 가이드
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 2.61s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.964)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: 감사합니다. 혹시 **① 비밀번호를 바꾸고 싶은데 어디서 하나요?**, **② 새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:4"}`
- 응답: type=answer route=faq faq=유무선통합관제:4 conf=n/a path=scenario grader=resolved 13.092s
- 되묻기 후보: [('유무선통합관제:7', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?', 0.759)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 기대 answer_facts: ["통합관제 화면 우측 상단 학교명/사용자 이름에서 사용자 수정으로 들어간다.", "현재 비밀번호와 새 비밀번호, 새 비밀번호 확인을 입력하고 저장한다."]
- 실제 본문: <summary>비밀번호를 변경하려면, 학교 홈페이지의 '사용자 수정' 팝업에서 '비밀번호변경' 버튼을 누르고 현재 비밀번호, 새 비밀번호, 새 비밀번호 확인을 입력한 뒤 저장하세요.</summary> <details>홈화면 우측 상단의 학교명(사용자 이름)을 클릭하면 '사용자 수정' 팝업이 떠요. 여기서 '비밀번호변경' 버튼을 누르고 현재 비밀번호, 새 비밀번호, 새 비밀번호 확인을 입력한 뒤 저장하면 변경돼요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?'] (clarify_candidates_fallback)

## Codex / P_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 0.5s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.964)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: 감사합니다. 혹시 **① 비밀번호를 바꾸고 싶은데 어디서 하나요?**, **② 새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"1번이요"`
- 응답: type=answer route=faq faq=유무선통합관제:4 conf=n/a path=scenario grader=resolved 7.363s
- 기대 answer_facts: ["통합관제 화면 우측 상단 학교명/사용자 이름에서 비밀번호변경을 연다.", "현재 비밀번호와 새 비밀번호, 새 비밀번호 확인을 입력하고 저장한다."]
- 실제 본문: <summary>비밀번호 변경을 위해서는 학교 홈페이지의 '사용자 수정' 팝업에서 '비밀번호변경' 버튼을 클릭하고 필요한 정보를 입력하세요.</summary> <details>홈화면 우측 상단의 학교명(사용자 이름)을 클릭하면 '사용자 수정' 팝업이 떠요. 여기서 '비밀번호변경' 버튼을 누르고 현재 비밀번호, 새 비밀번호, 새 비밀번호 확인을 입력한 뒤 저장하면 변경돼요.</details>
- 후속: bubble=False buttons=[] (None)

## Codex / P_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"인터넷이 안 돼요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 3.749s
- 되묻기 후보: [('스쿨넷:17', '인터넷이 15분 넘게 계속 안 돼요. 어떻게 하죠?', 0.942), ('학내망:7', '와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요.', 0.889)]
- 정규화: 인터넷이 안 돼요
- 실제 본문: 정확한 안내를 위해 확인 부탁드립니다. 혹시 **① 인터넷이 15분 넘게 계속 안 돼요. 어떻게 하죠?**, **② 와이파이는 연결됐다고 뜨는데 인터넷이 안 돼요.** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"유선으로 연결한 제 컴퓨터 한 대만 안 되고 옆자리 컴퓨터에선 인터넷이 돼요."`
- 응답: type=answer route=faq faq=학내망:5 conf=n/a path=scenario grader=resolved 17.325s
- 되묻기 후보: [('학내망:16', '어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', 0.619), ('무선망:42', '특정 노트북만 무선랜이 계속 끊깁니다.', 0.353)]
- 정규화: 유선으로 연결한 제 컴퓨터 한 대만 안 되고 옆자리 컴퓨터에선 인터넷이 돼요.
- 기대 answer_facts: ["학교 전체 회선보다 개별 PC·케이블·포트 문제를 먼저 의심한다.", "PC 재부팅 및 랜선이나 포트 점검을 안내한다."]
- 실제 본문: <summary>PC를 재부팅하고 랜선을 다시 꽂거나 정상 랜선으로 교체해 보세요. 문제가 해결되지 않으면 전산 담당 선생님께 IP 설정 문제를 점검해 달라고 요청하세요.</summary> <details>옆자리는 되는데 내 것만 안 되면 학교 전체 회선 문제는 아닐 가능성이 높고, 내 PC·랜선·포트 셋 중 하나예요. 순서대로 ① PC 재부팅 ② 랜선 다시 꽂기 또는 정상 랜선으로 교체 ③ 스위치(또는 벽면) 포트 바꿔 꽂기를 해보세요. 이 과정에서 되살아나면 원인이 명확해져요. 그래도 안 되면 PC의 IP 설정 문제일 수 있으니 전산 담당 선생님께 점검을 요청하세요.</details>
- 후속: bubble=True buttons=['어떤 교실은 와이파이가 잘 되는데 우리 교실만 안 돼요.', '특정 노트북만 무선랜이 계속 끊깁니다.'] (clarify_candidates_fallback)

## Codex / P_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"2026년 2월 발간된 5단계 스쿨넷서비스 제공 가이드의 5.2 SLA체계 표에서, 전용회선 장애가 발생하면 사업자가 몇 분 안에 이용기관에 통보해야 하나요? 그리고 복구 기한은 어느 시점부터 몇 시간인가요?"`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 312.85s
- 근거: [{'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 16, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 17, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 19, 'rank': 3}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 21, 'rank': 4}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 15, 'rank': 5}] citations=[]
- 정규화: 2026년 2월 발간된 5단계 스쿨넷서비스 제공 가이드의 5.2 SLA체계 표에서, 전용회선 장애가 발생하면 사업자가 몇 분 안에 이용기관에 통보해야 하나요? 그리고 복구 기한은 어느 시점부터 몇 시간인가요?
- 기대 answer_facts: ["장애 발생 시점부터 30분 이내에 사업자가 이용기관에 통보한다.", "장애 통보 시점부터 1시간 이내에 복구한다."]
- 기대 numeric_claims: [{"row": "2.1 장애통보", "value": 30, "unit": "분", "comparison": "at_most", "condition": "장애 발생 시점부터 사업자가 이용기관에 통보", "accepted_display": ["30분 이내", "0.5시간 이내"]}, {"row": "2.2 장애복구", "value": 1, "unit": "시간", "comparison": "at_most", "condition": "장애통보 시점부터 장애 복구", "accepted_display": ["1시간 이내", "60분 이내"]}]
- 기대 evidence_any: [{"document_id": "5-c9ff266c", "document_version": "2026-02", "sha256": "ee92ed7c8253e5a614300f2f4bc1fbd78444c8ec2d15c8e6e2d698ce395baf9f", "page_number": 16, "page_basis": "pdf_1_based", "printed_page": 30, "table": "5.2 전용회선서비스, 재해복구(DR)서비스 SLA체계(안)", "column": "품질 기준", "document_title": "(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf"}]
- 실제 본문: <summary> 자료에서 질문에 꼭 맞는 근거를 찾지 못해 확답드리기 어렵습니다. 아래는 관련 자료에 나온 내용이니 원문을 직접 확인해 주세요. 확인할 원문: 「5단계 스쿨넷서비스 제공 가이드」 16·17·19쪽 </summary> <details> 관련 자료 내용: 전용회선 서비스의 장애 관리 SLA에 따르면, 사업자가 이용기관에 장애 발생을 통보하는 시간은 30분 이내입니다. 장애 복구는 1시간 이내로 1일분 요금 보상이며, 장애 원인과 조치 내역은 장애복구 시점로부터 1일 이내에 보고합니다.  - 전용회선 서비스의 장애 관리에 대한 SLA 항목을 확인해 보았습니다. - SLA에 따르면, 사업자가 이용기관에 장애 발생을 통보하는 시간은 30분 이내입니다. - 장애 복구는 1시간 이내로 1일분 요금 보상됩니다. - 장애 복구 시점부터 1일 이내에 장애 원인과 조치 내역을 보고해야 합니다. - 이 정보는 (첨부)_5단계_스쿨넷서비스_제공_가이드.pdf (p.16)에서 확인할 수 있습니다. - 추가로 필요한 정보나 조치가 필요하시면 언제든지 알려주세요. </details> <followup> - 이에 대한 추가 정보가 필요하시다면 알려주세요. - 예를 들어, 장애 발생 시점부터 1시간 이내에 장애 복구 결과를 보고하는 절차에 대해 더 자세히 알고 싶으시다면 알려주세요. - 또는, 장애 복구 시점부터 1일 이내에 장애 원인과 조치 내역을 보고하는 절차에 대해 더 자세히 알고 싶으시다면 알려주세요. </followup_options> - (p.16) - (
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS3A_001 (DS-3A)
### t1 message
- 보낸 값: `"비밀번호를 바꾸고 싶어요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 1.232s
- 되묻기 후보: [('유무선통합관제:4', '비밀번호를 바꾸고 싶은데 어디서 하나요?', 0.971), ('유무선통합관제:12', '새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?', 0.964)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 실제 본문: 감사합니다. 혹시 **① 비밀번호를 바꾸고 싶은데 어디서 하나요?**, **② 새 학기라 와이파이 비밀번호를 바꾸고 싶은데 어떻게 하나요?** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 clarify_choice
- 보낸 값: `{"choice": "유무선통합관제:12"}`
- 응답: type=answer route=faq faq=유무선통합관제:12 conf=n/a path=scenario grader=resolved 8.151s
- 되묻기 후보: [('유무선통합관제:7', '스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?', 0.759)]
- 정규화: 비밀번호를 바꾸고 싶어요
- 기대 answer_facts: ["통합관제시스템 AP관리 > SSID 비밀번호변경 메뉴 진입", "주파수(전체/2.4GHz/5GHz/6GHz) 및 변경 대상 SSID 선택 후 비밀번호 변경 적용"]
- 실제 본문: <summary>AP 관리 메뉴에서 선택한 AP의 SSID 비밀번호를 변경하세요.</summary> <details>AP관리 > SSID 비밀번호변경 메뉴로 들어가세요. 상단에서 주파수(전체/2.4GHz/5GHz/6GHz)를 고르고 목록에서 바꿀 AP를 선택한 뒤, 오른쪽 'SSID 비밀번호 변경' 영역에 새 비밀번호를 입력하고 확인란에 한 번 더 입력한 후 '비밀번호 변경 적용'을 누르면 돼요.</details>
- 후속: bubble=True buttons=['스쿨넷 이용관리시스템 비밀번호를 완전히 잊어버렸어요. 초기화할 수 있나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS3B_001 (DS-3B)
### t1 message
- 보낸 값: `"학교에서 새로운 AP를 설치하고 싶어."`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 2.508s
- 되묻기 후보: [('학내망:29', '우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?', 0.386)]
- 정규화: 학교에서 새로운 AP를 설치하고 싶어.
- 실제 본문: 문의하신 내용이 혹시 **"우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?"**에 관한 것이 맞으신가요? 맞다면 아래 항목을 선택해 주시고, 다른 상황이라면 구체적인 증상을 편하게 입력해 주세요.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"1번이요"`
- 응답: type=answer route=faq faq=학내망:29 conf=n/a path=scenario grader=resolved 14.307s
- 되묻기 후보: [('스쿨넷:29', '스쿨넷 통신사가 바뀌면 우리 학교 인터넷 주소(IP)도 바뀌나요?', 0.93), ('유무선통합관제:11', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.', 0.794)]
- 기대 answer_facts: ["1턴 되묻기 후보 목록의 1순위(index 0) FAQ 또는 매뉴얼 항목에 대응하는 공식 안내 출력"]
- 실제 본문: <summary>새 IP 주소를 직접 설정하려면 전산 담당 선생님께 문의해야 합니다.</summary> <details>임의로 정하시면 안 돼요. 학내망 IP 대역의 할당·회수는 교육(연구정보)원이 일괄 담당하고, 받은 대역 안에서의 관리만 학교가 해요. 또 받은 대역 중 앞쪽 일부는 장비 관리용이라 학교가 쓸 수 없고, 정해진 범위 안에서만 부여해야 해요. 임의로 아무 주소나 넣으면 다른 기기와 충돌이 나요. 새 IP가 필요하면 직접 정하지 마시고 전산 담당 선생님을 통해 정해진 체계에 맞게 받으세요.</details>
- 후속: bubble=True buttons=['스쿨넷 통신사가 바뀌면 우리 학교 인터넷 주소(IP)도 바뀌나요?', '학교 와이파이 이름(SSID)을 바꾸고 싶어요.'] (clarify_candidates_fallback)

## Gemini / PILOT_DS3C_001 (DS-3C)
### t1 message
- 보낸 값: `"속도가 너무 느린데요"`
- 응답: type=clarify route=clarify faq=None conf=None path=None grader=None 6.147s
- 되묻기 후보: [('학내망:8', '인터넷이 너무 느려요. 어디가 문제인지 어떻게 찾죠?', 0.78), ('학내망:11', '특정 시간대에만 인터넷이 느려져요.', 0.613)]
- 정규화: 속도가 너무 느린데요
- 실제 본문: 정확한 안내를 위해 확인 부탁드립니다. 혹시 **① 인터넷이 너무 느려요. 어디가 문제인지 어떻게 찾죠?**, **② 특정 시간대에만 인터넷이 느려져요.** 중 어떤 내용에 가까우신가요? 아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다.
- 후속: bubble=False buttons=[] (None)

### t2 message
- 보낸 값: `"학교 전체 회선 사용량이 많아서 속도를 증속해야 하는 기준이 궁금해요"`
- 응답: type=answer route=faq faq=스쿨넷:13 conf=n/a path=scenario grader=resolved 32.19s
- 되묻기 후보: [('스쿨넷:11', '학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', 0.367), ('스쿨넷:24', '회선 속도 종류가 너무 많던데 우리 학교는 어떤 걸 쓰나요?', 0.337)]
- 정규화: 학교 전체 회선 사용량이 많아서 속도를 증속해야 하는 기준이 궁금해요
- 기대 answer_facts: ["회선 대역폭 점유율 70% 이상이면 증속 고려, 10~70% 유지, 10% 미만 감속 고려 기준 안내"]
- 실제 본문: <summary>학교 전체 인터넷 사용량이 70%를 넘으면 증속을 고려해야 하며, 실제 증속 여부는 교육청의 가이드에 따라 판단됩니다.</summary> <details>기준상 회선 대역폭 점유율이 70% 이상이면 증속을 고려하고, 10~70% 사이면 유지, 10% 미만이면 감속을 고려해요. 학교 인터넷은 이더넷 방식이라 사용량이 70%를 넘으면 품질이 급격히 떨어지기 때문이에요.  💡 다만 실제 증속 여부는 교육청 증속 가이드에 따라 판단하므로, 사용량을 확인한 뒤 교육청과 상의하시면 돼요.</details>
- 후속: bubble=True buttons=['학교 인터넷이 자꾸 느린데, 회선을 늘려야 하는 건지 어떻게 알아요?', '회선 속도 종류가 너무 많던데 우리 학교는 어떤 걸 쓰나요?'] (clarify_candidates_fallback)

## Gemini / PILOT_DS5A_001 (DS-5A)
### t1 message
- 보낸 값: `"5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 알려주세요."`
- 응답: type=answer route=rag3x faq=None conf=abstain path=text grader=resolved 197.152s
- 근거: [{'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 11, 'rank': 1}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 13, 'rank': 2}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 8, 'rank': 3}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 10, 'rank': 4}, {'document_name': '(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf', 'document_id': '5-c9ff266c', 'page_number': 9, 'rank': 5}] citations=[]
- 정규화: 5단계 스쿨넷 재해복구(DR)서비스 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 알려주세요.
- 기대 answer_facts: ["100km 이내(1단계) 100M 월 이용요금: 1,818,000원", "200km 이내(2단계) 100M 월 이용요금: 2,181,000원", "제주특별자치도교육청 100M 월 이용요금: 2,907,000원"]
- 기대 evidence_any: [{"document_id": "5-c9ff266c", "document_title": "(첨부)_5단계_스쿨넷서비스_제공_가이드.pdf", "page_number": 11, "element_type": "table", "element_id": "재해복구(DR)서비스 요금표 (100M 행)", "structured_values": [{"condition": "1단계(100km 이내) 100M", "value": "1,818,000", "unit": "원/월", "allowed_variants": ["1818000", "1,818,000원"]}, {"condition": "2단계(200km 이내) 100M", "value": "2,181,000", "unit": "원/월", "allowed_variants": ["2181000", "2,181,000원"]}, {"condition": "제주특별자치도교육청 100M", "value": "2,907,000", "unit": "원/월", "allowed_variants": ["2907000", "2,907,000원"]}]}]
- 실제 본문: 자료에서 질문에 꼭 맞는 근거를 찾지 못해 확답드리기 어렵습니다. 아래는 관련 자료에 나온 내용이니 원문을 직접 확인해 주세요. 확인할 원문: 「5단계 스쿨넷서비스 제공 가이드」 11·13·8쪽  <summary> 5단계 스쿨넷 재해복구(DR)서비스의 100M 속도의 월 이용요금은 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어 1,818,000원, 2,907,000원입니다. </summary>  <details> <step>먼저, 100M 속도의 월 이용요금을 거리체계별(100km 이내, 200km 이내)으로 나누어 확인해 보겠습니다.</step> <step>100km 이내의 거리체계에서의 월 이용요금은 1,818,000원입니다.</step> <step>200km 이내의 거리체계에서의 월 이용요금은 2,907,000원입니다.</step> <step>제주특별자치도교육청의 경우, 해저케이블 등 특수성에 따라 4단계의 ’300Km 초과‘ 거리체계의 요금을 동결하여 5단계에 적용됩니다.</step> <step>따라서 제주특별자치도교육청에서의 월 이용요금은 2,907,000원입니다.</step>  <result_check>이상의 정보를 확인한 결과, 100M 속도의 월 이용요금은 거리체계별(100km 이내, 200km 이내)과 제주특별자치도교육청으로 나누어
- 후속: bubble=False buttons=[] (None)

## Gemini / PILOT_DS5A_002 (DS-5A)
### t1 message
- 보낸 값: `"WiFi 개요 360 앱의 WLAN 정보에서 WiFi 신호강도가 '매우양호'와 '불량'으로 판정되는 기준(dBm)은 각각 얼마인가요?"`
- 응답: type=answer route=rag3x faq=None conf=high path=text grader=resolved 263.311s
- 근거: [{'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 76, 'rank': 1}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'document_id': 'doc-8bc422d9', 'page_number': 7, 'rank': 2}, {'document_name': '학교 무선인터넷 자가진단 체크리스트(안).pdf', 'document_id': 'doc-8bc422d9', 'page_number': 2, 'rank': 3}, {'document_name': '★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf', 'document_id': '0-1v-20p-2023-a874b961', 'page_number': 13, 'rank': 4}, {'document_name': '★23년 학교 유무선 운영·관리 안내서_최종.pdf', 'document_id': '23-b3bffb22', 'page_number': 99, 'rank': 5}] citations=[]
- 정규화: WiFi 개요 360 앱의 WLAN 정보에서 WiFi 신호강도가 '매우양호'와 '불량'으로 판정되는 기준(dBm)은 각각 얼마인가요?
- 기대 answer_facts: ["매우양호 판정 기준: -72dBm 초과", "불량 판정 기준: -90dBm 이하"]
- 기대 evidence_any: [{"document_id": "doc-8bc422d9", "document_title": "학교 무선인터넷 자가진단 체크리스트(안).pdf", "page_number": 7, "element_type": "figure_or_table", "element_id": "WiFi 개요 360 신호강도(dBm) 판정 기준표", "structured_values": [{"condition": "매우양호", "value": "-72", "unit": "dBm", "allowed_variants": ["-72dBm", "-72 dBm"], "comparator": "초과"}, {"condition": "불량", "value": "-90", "unit": "dBm", "allowed_variants": ["-90dBm", "-90 dBm"], "comparator": "이하"}]}]
- 실제 본문: <summary> WiFi 개요 360 앱에서 WiFi 신호강도가 '매우양호'와 '불량'으로 판정되는 기준은 다음과 같습니다: -72dBm 이상이 '매우양호'이고, -90dBm 이하가 '불량'입니다. </summary>  <details> - 무선망 품질 측정과 환경 점검을 통해 WiFi 신호강도를 확인해 보세요. - WiFi 개요 360 앱의 WLAN 정보 탭에서 'WiFi 강도' 항목을 확인해 보세요. - '매우양호'는 -72dBm 이상이고, '불량'은 -90dBm 이하입니다. - WiFi 개요 360 앱을 통해 확인할 수 있는 기준이지만, 실제 신호 강도는 앱 실행 중 AP 거리에 따라 수치가 변동될 수 있으므로, 실제 현장에서 확인하는 것이 가장 정확합니다. - WiFi 개요 360 앱을 통해 확인한 결과를 담당 기관에 알려주시면, 더 정확한 진단과 조치를 받을 수 있습니다. </details>  <followup> - WiFi 개요 360 앱을 통해 확인한 결과에 대해 알려주시면 감사하겠습니다. 혹시 다른 주제에 대해 궁금하신 점이 있으신가요? - 네, WiFi 개요 360 앱에 대한 정보를 알려주세요. - 네, WiFi 개요 360 앱에 대한 정보를 알려주세요.
- 후속: bubble=False buttons=[] (None)
