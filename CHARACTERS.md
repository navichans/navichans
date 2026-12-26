# Character assets

프로필에 선택 메뉴를 노출하지 않습니다. [profile-config.json](profile-config.json)의 `lineup`에서 최대 5개 캐릭터 선택. `appearance`는 `random`, `pixel-basic`, `pixel-meme`, `illustration-basic`, `illustration-meme` 중 하나. 자동 게시 및 정기 커밋은 중단했습니다. 수동 작업으로 미리보기를 생성한 뒤 승인받아 게시합니다. GitHub 프로필은 마지막 승인된 모드로 표시됩니다.

| ID | 도트 기본 | 도트 팜술 | 일러스트 기본 | 일러스트 팜술 |
|---|---|---|---|---|
| gpt | <img src="assets/characters/gpt-basic-v9.svg" width="112"> | <img src="assets/characters/gpt-meme-v9.svg" width="112"> | <img src="assets/characters/gpt-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/gpt-illustration-meme-v2.svg" width="112"> |
| claude | <img src="assets/characters/claude-basic-v9.svg" width="112"> | <img src="assets/characters/claude-meme-v9.svg" width="112"> | <img src="assets/characters/claude-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/claude-illustration-meme-v2.svg" width="112"> |
| gemini | <img src="assets/characters/gemini-basic-v9.svg" width="112"> | <img src="assets/characters/gemini-meme-v9.svg" width="112"> | <img src="assets/characters/gemini-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/gemini-illustration-meme-v2.svg" width="112"> |
| deepseek | <img src="assets/characters/deepseek-basic-v9.svg" width="112"> | <img src="assets/characters/deepseek-meme-v9.svg" width="112"> | <img src="assets/characters/deepseek-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/deepseek-illustration-meme-v2.svg" width="112"> |
| grok | <img src="assets/characters/grok-basic-v9.svg" width="112"> | <img src="assets/characters/grok-meme-v9.svg" width="112"> | <img src="assets/characters/grok-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/grok-illustration-meme-v2.svg" width="112"> |
| qwen | <img src="assets/characters/qwen-basic-v9.svg" width="112"> | <img src="assets/characters/qwen-meme-v9.svg" width="112"> | <img src="assets/characters/qwen-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/qwen-illustration-meme-v2.svg" width="112"> |
| kimi | <img src="assets/characters/kimi-basic-v9.svg" width="112"> | <img src="assets/characters/kimi-meme-v9.svg" width="112"> | <img src="assets/characters/kimi-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/kimi-illustration-meme-v2.svg" width="112"> |
| glm | <img src="assets/characters/glm-basic-v9.svg" width="112"> | <img src="assets/characters/glm-meme-v9.svg" width="112"> | <img src="assets/characters/glm-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/glm-illustration-meme-v2.svg" width="112"> |
| doubao | <img src="assets/characters/doubao-basic-v9.svg" width="112"> | <img src="assets/characters/doubao-meme-v9.svg" width="112"> | <img src="assets/characters/doubao-illustration-basic-v2.svg" width="112"> | <img src="assets/characters/doubao-illustration-meme-v2.svg" width="112"> |

기본 동작은 12개 원본 작화 위치(기존 그림 + 새로 그린 사이 자세 또는 12개 신규 전체 작화), 팜술은 원본 GIF의 7개 키 자세와 사이 자세를 추가한 14개 신규 작화를 사용. 보간·모핑·형태 변형 없음. 팜술은 화면 왼쪽 주먹을 계속 들고 오른쪽 주먹은 낮게 유지, 골반은 왼쪽에, 몸통은 오른쪽으로 기울인 채 짧게 내려갔다 올라오는 동일 방향 동작입니다. 약 660ms이고 돌아오는 구간에 그려진 기존 자세 일부를 사용합니다.

시안 참고: [국내 LLM 의인화](https://github.com/nonunsaram/ai-chan-sheets-kr), [중국 AI 娘 설정자료](https://github.com/lmy414/ai-chan-sheets). 원화/보완물 라이선스는 각 출처 참조. 프로필 에셋은 별도 제작.
