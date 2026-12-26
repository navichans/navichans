# 프로필 상단 그림 교체

1. `assets/hero-art.jpg`를 새 이미지로 로컬에서 교체합니다. 2.4:1에 가까운 가로 이미지가 적합하며, 다른 비율은 가운데를 기준으로 잘립니다.
2. 로컬 렌더러 또는 수동 GitHub Actions **Profile appearance**를 실행해 검수용 결과를 생성합니다. 자동 커밋과 푸시는 하지 않습니다. 이미지에서 선화 경로를 추출하여 영역별로 큰 윤곽부터 세부 선까지 한 획씩 그린 후, 캔버스 전체에 넓은 붓으로 밑칠한 후 영역별 밑색, 명암, 중간 디테일, 마지막 세부 색을 순서대로 누적한 54개 프레임을 생성합니다.
3. 전체 재생 시간은 9초이며 선화 3.15초(35%), 채색 5.85초(65%)입니다. 완료 후 미리보기를 검수하고 승인받은 뒤에만 커밋합니다. GitHub 이미지 캐시에 따라 잠시 이전 그림이 보일 수 있습니다.

렌더링으로 생성되는 파일: `assets/hero-v7-basic-base.svg`, `assets/hero-v6-meme-base.svg`, `assets/profile-v9-basic.svg`, `assets/profile-v9-meme.svg`, `assets/profile-v2-illustration-basic.svg`, `assets/profile-v2-illustration-meme.svg`, `assets/hero-art-manifest.json`.

이미지 파일만 변경하며, 기존 캐릭터·프로젝트·갤러리·푸터는 유지합니다.

수동 실행(저장소 루트에서):
```sh
python -m pip install numpy==2.2.6 Pillow==11.3.0 opencv-python-headless==4.12.0.88
python tools/render-hero-art.py
python tools/compose-profile.py
```
