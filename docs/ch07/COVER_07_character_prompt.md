# 표지 지시문 — 제7장 캐릭터를 설계도로 그리기

> **지난 지시문입니다.** 새 요청은 `docs/genspark/`(REQ_3)을 쓰세요.

| 항목 | 내용 |
|---|---|
| 키 · 판 | cover_07 · L (16:9, 1920 이상) |
| 장소 (앵커) | 밤의 연구실 안 캐릭터 설계실 |
| 주제 은유 | 벽의 여섯 구역 설계도 보드에서 빛줄기가 뻗어, 이젤 위 같은 얼굴 스케치 석 장(정면·옆·3/4)으로 이어진다 |
| 네 캐릭터 포즈 | 박사: 가운데 뒤에서 턱에 손 / 조수: 이젤 옆에서 검지를 세워 설명 / 초파리: 왼쪽에서 오른쪽을 보며 스케치를 가리킴 / 주판봇: 오른쪽에서 왼쪽을 보며 주판을 듦 |
| 대체 글 (alt) | 밤의 연구실에서 네 캐릭터가 여섯 구역 설계도 보드와 같은 얼굴 스케치 석 장을 둘러싼 표지 |
| 앞 표지와 다른 점 | 6장 표지(카페 카운터·여덟 자리 주문 카드)와 겹치지 않게 이젤과 스케치를 중심 소품으로 |

현재 저장소의 `assets/cover_07.webp`는 캐릭터 팩 그림으로 합성한 **임시판**입니다. 정식판을 받으면 같은 이름으로 바꾸고, 페이지(단일 파일)에 넣은 base64 표지도 교체합니다.

**참고 이미지 (함께 올리기):** 네 캐릭터 기본 그림 4장 (기준: GitHub `adminmrobo/fruitfly-lab-expressions`)

**Genspark에 붙여 넣기 ↓**
```
웹페이지 맨 위에 거는 표지 그림 1장을 만들어 줘.
- 비율 16:9, 가로 1920px 이상
- 첨부한 참고 이미지의 네 캐릭터(박사, 조수, 초파리 연구원, 주판봇)를 같은 그림체·같은 외형으로, 넷 모두 등장
- 그림 안에 글자·숫자·로고를 넣지 말 것
- 얼굴과 손은 가장자리에서 떨어진 가운데 영역에, 왼쪽 아래 구석은 어둡고 단순하게
아래 영어 프롬프트를 그대로 써 줘.

Website top cover illustration, wide 16:9.
Match the art style, proportions and colors of the attached reference images exactly.
Cozy night laboratory mood, purple light, soft magenta and green fluorescent accents.
Scene: a character design room inside the night lab, a wall board divided into six colored blank slots, a wooden easel with three sketches of the same pink-haired girl face (front, side, three-quarter), a small camera on a tripod and a softbox light.
All four characters together:
  chibi scientist, thin teal rectangular glasses, spiky black hair with one white streak, small ponytail at the back, white lab coat over black vest and tie, standing at the back center with a hand on his chin;
  girl researcher, long pink hair with two round buns and a navy streak, blue eyes, white lab coat over lavender hoodie, jeans, beside the easel raising one index finger to explain;
  anthropomorphic fruit fly researcher, black body, big red compound eyes, blue helmet with a gold stripe and pink and blue cables, white lab coat over a black vest, black gloves, transparent wings, on the left facing right, pointing at the sketches with one eye narrowed;
  boxy beige retro CRT-monitor robot, dark green screen face with mint pixel eyes and mouth, short antenna topped with a red-brown abacus bead, gray segmented arms, two small tank treads, on the right facing left, holding up a wooden abacus.
Visual metaphor of the topic: thin beams of light flow from the six slots of the board into the three matching sketches, without any text.
Composition: keep every face and hand inside the central safe area (12% margin left and right, 10% top, 18% bottom); keep the bottom-left corner dark and simple; the light falls on the easel.
Mood: curious, friendly rivalry, the moment before the result.
No text, no letters, no numbers, no logos, no weapons, no cigarettes, no alcohol, no blood, no real brands.
```

**고칠 때 (같은 대화에서):** `Same four characters, same art style and composition. Change only: {고칠 점}. Still no text.`
