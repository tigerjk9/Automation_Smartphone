# 스마트폰 자동화 (ppadb)

파이썬으로 USB에 연결한 안드로이드 스마트폰을 조작하는 예제입니다.
[pure-python-adb](https://pypi.org/project/pure-python-adb/)(코드에서는 `ppadb`) 라이브러리가
컴퓨터의 adb 서버(127.0.0.1:5037)에 접속해 휴대폰에 명령을 보냅니다.

## 예제 파일과 실행 순서

| 순서 | 파일 | 하는 일 |
|---|---|---|
| 1 | `main18-1.py` | 연결된 스마트폰마다 상태와 해결 방법을 보여 주고, 쓸 수 있는 기기의 모델명·안드로이드 버전·화면 크기를 출력합니다. 먼저 이것으로 연결을 점검하세요. |
| 2 | `main18-2.py` | 스마트폰에서 웹 브라우저를 엽니다 (`input keyevent 64`). |
| 3 | `main18-3.py` | 브라우저를 열고, 화면 크기에 맞춰 계산한 주소창 위치를 터치한 뒤 `www.naver.com`을 입력하고 엔터를 누른 다음, 화면을 캡쳐해 `screen_result.png`로 저장합니다. |

실행 결과는 아래 예시 사진(`screen.png`, 1080×1920)과 비슷합니다.
예시를 덮어쓰지 않도록 `screen_result.png`라는 다른 이름으로 저장됩니다.

<img src="screen.png" alt="main18-3.py 실행 결과 예시: 브라우저에 네이버 첫 화면이 열린 모습" width="240">

## 따라 하기 체크리스트

- [ ] 예제를 내려받고 그 폴더에서 명령 창을 열었다. (0번)
- [ ] `python --version`에 파이썬 3 버전이 나온다. (0번)
- [ ] 휴대폰에서 USB 디버깅을 켜고 케이블로 연결했다. (1번)
- [ ] `pip install -r requirements.txt`가 오류 없이 끝났다. (2번)
- [ ] `adb devices`에 내 기기가 `device`로 보인다. (3번)
- [ ] `main18-1.py`를 실행해 `찾은 디바이스: ...`를 확인했다. (4번)
- [ ] `main18-2.py`를 실행해 휴대폰에서 브라우저가 열리는 것을 확인했다. (4번)
- [ ] `main18-3.py`를 실행해 `screen_result.png`가 저장된 것을 확인했다. (4번)

## 0. 예제 내려받기

1. 아래 두 방법 중 하나로 내려받습니다.
   - **zip**: [저장소 페이지](https://github.com/tigerjk9/Automation_Smartphone)에서 **Code → Download ZIP**을 누르고 압축을 풉니다.
   - **git**: `git clone https://github.com/tigerjk9/Automation_Smartphone.git`
2. 명령 창(Windows는 명령 프롬프트나 PowerShell, macOS/Linux는 터미널)을 열고 `main18-1.py`가 있는 폴더로 이동합니다.
   ```
   cd 내려받은_폴더_경로
   ```
3. 파이썬이 설치되어 있는지 확인합니다. `Python 3.`으로 시작하는 버전이 나오면 됩니다.
   ```
   python --version
   ```
   나오지 않으면 [python.org](https://www.python.org/downloads/)에서 설치하세요.
   macOS/Linux에서는 `python`, `pip` 대신 `python3`, `pip3`라고 입력해야 할 수 있습니다.

## 1. 스마트폰 준비

1. **개발자 옵션 켜기**: 설정 → 휴대전화 정보 → 소프트웨어 정보 → **빌드번호**를 7번 누릅니다.
   (메뉴 이름은 제조사마다 조금 다릅니다.)
2. **USB 디버깅 켜기**: 설정 → 개발자 옵션 → **USB 디버깅**을 켭니다.
3. 데이터 전송이 되는 USB 케이블로 컴퓨터에 연결합니다. (충전 전용 케이블은 안 됩니다.)
4. 처음 연결하면 휴대폰에 **"USB 디버깅 허용"** 창(컴퓨터의 RSA 키 지문)이 뜹니다.
   **허용**을 누르세요. "이 컴퓨터에서 항상 허용"에 체크하면 다음부터는 묻지 않습니다.
   이 창에서 허용하지 않으면 기기가 `unauthorized` 상태로 남아 예제가 동작하지 않습니다.

## 2. 파이썬 라이브러리 설치

```bash
pip install -r requirements.txt
```

설치 이름은 `pure-python-adb`이고 코드에서는 `import ppadb`로 씁니다.
`ppadb`는 PyPI에 없는 이름이라 `pip install ppadb`로는 설치되지 않습니다.

## 3. adb 서버 켜기

예제를 실행하기 전에 컴퓨터에서 adb 서버가 켜져 있어야 합니다.
`adb devices`를 한 번 실행하면 서버가 켜지고, 연결된 기기 목록이 나옵니다.

- **Windows**: 이 저장소에 adb가 들어 있습니다. 저장소 폴더에서 아래 명령을 실행하세요.
  ```
  platform-tools\adb.exe devices
  ```
  `platform-tools` 폴더는 r31.0.3 버전이고, 같은 곳의 `platform-tools_r33.0.3-windows.zip`은 r33.0.3 버전입니다.
  새 버전을 쓰려면 zip을 풀어서 그 안의 `adb.exe`를 실행하면 됩니다.
- **macOS**: `brew install --cask android-platform-tools` 로 설치하거나,
  [공식 platform-tools](https://developer.android.com/tools/releases/platform-tools)를 내려받아 압축을 풀고
  `adb devices`를 실행합니다.
- **Linux**: `sudo apt install adb` (Debian/Ubuntu) 로 설치하거나 공식 platform-tools zip을 씁니다.
  기기가 `no permissions`로 보이면 udev 규칙이 필요합니다. Debian/Ubuntu에서는
  `sudo apt install android-sdk-platform-tools-common` 후 `sudo usermod -aG plugdev $USER` 하고 다시 로그인하세요.

정상이라면 아래처럼 기기가 `device` 상태로 보입니다.

```
List of devices attached
R3CN1234567     device
```

## 4. 실행과 예상 출력

기기 이름과 숫자는 휴대폰마다 다릅니다.

```bash
python main18-1.py
```

```
연결된 기기: 1대
- R3CN1234567: device
  모델명: SM-G000N / 안드로이드 버전: 14 / 화면 크기: 1080x2400
찾은 디바이스: R3CN1234567
```

```bash
python main18-2.py
```

```
찾은 디바이스: R3CN1234567
브라우저를 엽니다
명령을 보냈습니다. 휴대폰 화면을 확인하세요.
- 브라우저가 안 열렸다면 이 파일에서 am start 가 적힌 주석 줄로 바꿔 실행하세요.
```

```bash
python main18-3.py
```

```
찾은 디바이스: R3CN1234567
[1/5] 브라우저를 엽니다
[2/5] 주소창을 누릅니다 (좌표 423 170)
[3/5] 주소를 입력합니다 (www.naver.com)
[4/5] 엔터를 누릅니다
[5/5] 화면을 캡쳐합니다
캡쳐한 화면을 저장했습니다: C:\...\Automation_Smartphone\screen_result.png
```

캡쳐 파일은 실행한 위치와 상관없이 항상 `main18-3.py`와 같은 폴더에 저장됩니다.
(주피터 노트북처럼 파일 위치를 알 수 없는 곳에서는 현재 폴더에 저장됩니다.)

### 휴대폰이 여러 대일 때

`main18-2.py`와 `main18-3.py`는 첫 번째 기기를 사용합니다. 다른 기기를 쓰려면 `main18-1.py`에 나온
시리얼을 파일 위쪽의 `SERIAL`에 적으세요.

```python
SERIAL = "R3CN1234567"
```

## 문제 해결

| 화면에 나온 메시지 | 원인 | 해결 방법 |
|---|---|---|
| `ppadb 라이브러리가 없습니다. ...` | 라이브러리를 설치하지 않았습니다. | `pip install -r requirements.txt`를 실행하세요. |
| `adb 서버에 연결할 수 없습니다. ...` | adb 서버가 꺼져 있습니다. | 위의 "3. adb 서버 켜기"대로 `adb devices`를 한 번 실행한 뒤 다시 실행하세요. |
| `adb 서버가 기기 목록을 주지 않았습니다. ...` | adb 서버는 켜져 있지만 요청을 거절했습니다. | `adb kill-server` 후 `adb devices`를 실행하세요. 함께 나온 `원래 이유`도 확인하세요. |
| `사용할 수 있는 스마트폰을 찾지 못했습니다.` | 휴대폰이 컴퓨터에 안 보이거나 아직 쓸 수 없는 상태입니다. | `main18-1.py`를 실행해 기기 상태를 보고 아래 "기기 상태" 표를 따라 하세요. |
| `SERIAL 에 적은 기기(...)를 쓸 수 없습니다. ...` | 시리얼이 틀렸거나 그 기기가 `device` 상태가 아닙니다. | 함께 나온 기기 목록에서 시리얼을 복사해 적으세요. 비워 두면 첫 번째 기기를 씁니다. |
| `휴대폰과 통신이 끊겨 멈췄습니다. ...` | 실행하는 도중에 케이블이 빠졌거나 연결이 끊겼습니다. | 케이블을 다시 꽂고 `main18-1.py`로 확인한 뒤 다시 실행하세요. |
| `휴대폰이 명령을 거부해서 멈췄습니다. ...` | 휴대폰이 오류를 돌려주었습니다. 바로 윗줄 `휴대폰의 답`에 내용이 있습니다. | `INJECT_EVENTS`나 `SecurityException`이 보이면 개발자 옵션에 USB 디버깅으로 입력을 허용하는 항목이 따로 있는지 확인하세요. |
| `화면 크기를 읽지 못해 기본 좌표를 그대로 씁니다.` | 휴대폰이 화면 크기를 알려 주지 않았습니다. | 주소창이 안 눌리면 아래 "주의할 점"의 터치 좌표를 보고 직접 적으세요. |
| `온전한 화면 사진을 받지 못해 저장하지 않았습니다. ...` | 캡쳐가 비어 있거나 중간에 끊겼거나, 사진 대신 오류 글이 왔습니다. | 화면을 켜고 잠금을 푼 뒤 다시 실행하세요. 함께 나온 `받은 내용`도 확인하세요. |
| 처음 실행할 때 `SyntaxWarning: invalid escape sequence ...` 여러 줄 | 오래된 ppadb 라이브러리가 최신 파이썬(3.12 이상)에서 내는 경고입니다. | 동작에는 문제가 없고, 두 번째 실행부터는 보통 나오지 않습니다. 무시해도 됩니다. |
| 오류 없이 끝났는데 브라우저가 안 열림 | 휴대폰이 `keyevent 64`를 무시합니다. | 아래 "주의할 점"을 보세요. |

### 기기 상태

`main18-1.py`는 기기마다 상태를 보여 줍니다.

| 상태 | 뜻 | 해결 방법 |
|---|---|---|
| `device` | 바로 쓸 수 있습니다. | |
| `unauthorized` | 휴대폰에서 "USB 디버깅 허용"을 누르지 않았습니다. | 휴대폰 화면의 허용 창에서 **허용**을 누르세요. 창이 안 보이면 케이블을 다시 꽂거나 `adb kill-server` 후 `adb devices`를 실행하세요. |
| `offline` | 연결이 불안정합니다. | 케이블을 다시 꽂고, 그대로이면 휴대폰을 껐다 켜세요. |
| `no permissions` | Linux에서 USB 권한이 없습니다. | "3. adb 서버 켜기"의 Linux 부분을 따라 하세요. |
| `recovery`, `sideload`, `bootloader` | 휴대폰이 평소 화면이 아닌 특수 모드로 켜져 있습니다. | 휴대폰을 다시 시작하세요. |
| 목록에 없음 (`연결된 기기: 0대`) | 휴대폰이 컴퓨터에 안 보입니다. | 케이블(데이터 전송용인지)과 USB 디버깅을 확인하세요. Windows는 제조사 USB 드라이버가 필요할 수 있습니다. |

## 주의할 점

- **keyevent 64**: `input keyevent 64`(KEYCODE_EXPLORER)는 요즘 휴대폰에서 아무 일도 하지 않는 경우가 많습니다.
  그러면 `main18-3.py`는 오류 없이 홈 화면을 터치하게 됩니다. 브라우저가 안 열리면 코드의 주석에 있는
  `send('am start -a android.intent.action.VIEW -d https://www.naver.com')`을 대신 쓰세요.
- **터치 좌표**: `main18-3.py`는 1080×1920 화면에서 찾은 주소창 좌표 `423 136`을 내 휴대폰 화면 크기의 비율로 바꿔 씁니다.
  상태바와 주소창 높이는 화면 크기에 비례해 늘어나지 않으므로 이 값은 **근사값**입니다. 브라우저에 따라서도 위치가 다릅니다.
  주소창이 안 눌리면 개발자 옵션의 **포인터 위치**를 켜서 좌표를 직접 찾고, `[2/5]`를 출력하는 줄 바로 위에
  `x, y = 540, 200`처럼 적으세요. 휴대폰은 세로로 두고 실행하세요.
- **input text 제한**: `input text`는 영어·숫자 위주로만 입력됩니다. 띄어쓰기는 `%s`로 바꿔 써야 하고
  (`input text hello%sworld`), 한글은 이 방법으로 입력할 수 없습니다.

## 테스트 실행 (예제를 고치는 사람용)

휴대폰 없이 예제 3개를 확인합니다. 라이브러리를 설치한 뒤 저장소 폴더에서 실행하세요.

```bash
python -m unittest discover -s tests
```

테스트는 가짜 adb 서버를 켜고, 예제의 모든 접속을 그쪽으로 돌립니다.
진짜 adb 서버가 켜져 있고 휴대폰이 연결되어 있어도 그 휴대폰은 건드리지 않습니다.
