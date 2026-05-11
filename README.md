# Discord Soundboard

Q/W/E/R 키로 MP3 효과음을 재생하는 Windows용 사운드보드입니다.
각 키는 개별 볼륨을 갖고, 여러 효과음이 서로 겹쳐 재생됩니다.

## 실행

```powershell
cd C:\Users\admin\keyboard-sound-player
python key_sound_ui.py
```

필요 패키지:

```powershell
pip install -r requirements.txt
```

## GitHub에 올리기

GitHub CLI가 설치되어 있고 로그인되어 있으면 아래 명령으로 저장소 생성과 push를 한 번에 할 수 있습니다.

```powershell
.\scripts\publish_github.ps1
```

기본 저장소:

```text
gangbin0616/keyboard-sound-player
```

## MP3 구간 선택

1. 원하는 키 줄에서 `Edit`를 누릅니다.
2. `Choose MP3`로 파일을 고릅니다.
3. 파형에서 원하는 구간을 마우스로 드래그합니다.
4. `Play Selection`으로 선택한 구간을 들어봅니다.
5. 마음에 들면 `Use This Clip`을 누릅니다.
6. 메인 화면에서 `Start hotkeys`를 누르면 Q/W/E/R 키로 재생됩니다.

파형 위에 마우스를 올리면 현재 초 지점이 `Cursor`에 표시됩니다.
드래그로 고른 구간은 시작/끝 초가 자동으로 저장됩니다.

## Discord 마이크로 보내기

중요: 일반 프로그램만으로 Discord의 "마이크 장치"를 새로 만들 수는 없습니다.
마이크처럼 넣으려면 Voicemeeter 같은 가상 오디오 장치가 필요합니다.

권장 구조:

```text
기존 마이크        -> Voicemeeter Hardware Input 1 -> B1
이 앱 효과음 출력  -> Voicemeeter AUX Input         -> B1
Discord 입력       -> Voicemeeter Output
```

컴퓨터 전체 소리가 Discord로 들어가면, Voicemeeter에서 데스크탑 오디오가 들어오는 줄의 `B1`을 끄세요.
Discord로 보내고 싶은 줄만 `B1`을 켜면 됩니다.
