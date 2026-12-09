#!/usr/bin/env python3
"""토스(앱인토스)용 바나나스닥 빌드.

원본 index.html 은 그대로 두고, 아래 문구 교체표를 적용한 사본을 toss/dist/ 에 만든다.
원본을 고치면 이 스크립트만 다시 돌리면 된다.

    python3 toss/build.py

교체할 문구가 원본에서 사라졌거나 개수가 달라지면 멈춘다(조용히 빠뜨리지 않게).
"""
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "toss" / "dist"

# (원본, 바꿀 문구, 원본에 있어야 하는 개수)
# 순서 중요: 긴 문구를 먼저 바꾼다.
REPL = [
    # 1. 한강·마포대교 → 아나바다·절약 캠페인
    ("'한강 수영선수','물온도 체크 완료… 수영복 챙겨라'",
     "'아나바다 홍보대사','아껴 쓰고 바꿔 쓰자'", 1),
    ("'한강 수온 몇도냐'", "'아나바다 운동 시작'", 2),
    ("'한강 갈 때가 됐다'", "'허리띠 졸라맨다'", 1),
    ("'한강 뷰 예약 완료'", "'돼지저금통 배 가르러 간다'", 1),
    ("'마포대교 가는 버스 몇 번이지'", "'오늘부터 무지출 챌린지'", 1),
    ("'한강 입수각'", "'내일부터 도시락 싼다'", 1),
    ("'광기의 물타기 끝에 한강 정모'", "'광기의 물타기 끝에 거지방 입장'", 2),
    ("'숏 치다가 한강 간 사람 개추'", "'숏 치다가 보일러 끈 사람 개추'", 1),
    ("'한강 물온도 체크'", "'가계부 펼쳤다'", 2),
    ("'🌊 한강 입수'", "'♻️ 아나바다 동참'", 1),
    # 2. 욕설
    ("'나스닥은 신이고 나는 병신이다'", "'나스닥은 신이고 나는 원숭이다'", 2),
    ("'샤갈!!'", "'아오!!'", 2),
    ("'샤갈'", "'아오'", 1),
    # 3. 대통령 밈
    ("'(속보) 美 대통령 타코 떴다!!!'", "'(속보) 관세 또 미뤄졌다!!!'", 1),
    ("'美 대통령 타코 떴다!!!'", "'관세 또 미뤄졌다!!!'", 1),
    ("'타코오~?'", "'또 미룬다고?'", 1),
    ("'타코할 때 되긴 함'", "'이쯤 되면 또 미루겠지'", 1),
    ("'美 대통령 \"관세 유예\" 발표'", "'美 정부 \"관세 유예\" 발표'", 1),
    ("'美 대통령 관세 발표'", "'美 정부 관세 폭탄 발표'", 1),
    # 4. 칭호 그림: 물에 빠진 원숭이 → "아나바다" 팻말 든 원숭이
    ("swim:'#3b5dc9'", "swim:'#4b6b3a'", 1),
    ("swim:'panic'", "swim:'idle'", 1),
    ("case'swim':R(-6,10,22,4,'B');R(-6,10,22,1,'c');R(2,3,2,1,'c');R(6,3,2,1,'c');"
     "R(12,-4,1,3,'w');R(12,0,1,1,'w');break;",
     "case'swim':R(12,-2,1,14,'N');R(9,-8,7,6,'N');R(10,-7,5,4,'S');"
     "c.save();c.fillStyle='#1a1c2c';c.font='bold 11px sans-serif';"
     "c.textAlign='center';c.textBaseline='middle';"
     "c.fillText('아나',(ox+12.5)*sc,(oy-5.9)*sc);c.fillText('바다',(ox+12.5)*sc,(oy-4.1)*sc);"
     "c.restore();break;", 1),
    # 5. 공유 카드: 게임은 1분이다
    ("'너도 2분 NQ 단타 ㄱㄱ'", "'너도 1분 NQ 단타 ㄱㄱ'", 1),
]

# 다 바꾼 뒤에 남아 있으면 안 되는 말. (단어, 남아도 되는 개수)
#  - 한강: '한강뷰 아파트 계약하러 간다'(돈 번 자랑) 1개만 허용
#  - 병신: 닉네임 금지어 목록 NBAN 1개만 허용(화면에 안 나옴)
FORBID = [("한강", 1), ("마포대교", 0), ("병신", 1), ("샤갈", 0),
          ("대통령", 0), ("타코", 0), ("2분", 0)]

ASSETS = ["manifest.webmanifest", "bgm.ogg", "bgm.m4a", "favicon.ico", "favicon.png",
          "apple-touch-icon.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png"]


def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    out = src
    bad = []
    for old, new, n in REPL:
        got = out.count(old)
        if got != n:
            bad.append(f"  {old[:40]!r}: {n}개 있어야 하는데 {got}개")
            continue
        out = out.replace(old, new)
    for word, ok in FORBID:
        got = out.count(word)
        if got > ok:
            bad.append(f"  남은 금지어 {word!r}: {got}개 (허용 {ok}개)")
    if bad:
        print("빌드 멈춤:\n" + "\n".join(bad))
        sys.exit(1)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "index.html").write_text(out, encoding="utf-8")
    for a in ASSETS:
        shutil.copy2(ROOT / a, OUT / a)
    print(f"완료: {OUT / 'index.html'} (교체 {len(REPL)}종)")


if __name__ == "__main__":
    main()
