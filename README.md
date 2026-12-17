# 스마트폰 자동화 (ppadb)

파이썬으로 USB에 연결한 안드로이드 스마트폰을 조작하는 예제입니다.
[pure-python-adb](https://pypi.org/project/pure-python-adb/)(코드에서는 `ppadb`) 라이브러리가
컴퓨터의 adb 서버(127.0.0.1:5037)에 접속해 휴대폰에 명령을 보냅니다.

## 예제 파일과 실행 순서

| 순서 | 파일 | 하는 일 |
|---|---|---|
| 1 | `main18-1.py` | 연결된 스마트폰을 찾아 시리얼 번호를 출력합니다. 먼저 이것으로 연결을 확인하세요. |
| 2 | `main18-2.py` | 스마트폰에서 웹 브라우저를 엽니다 (`input keyevent 64`). |
| 3 | `main18-3.py` | 브라우저를 열고 주소창을 터치한 뒤 `www.naver.com`을 입력하고 엔터를 누른 다음, 화면을 캡쳐해 `screen_result.png`로 저장합니다. |

`screen.png`는 `main18-3.py`를 실행했을 때 얻는 결과의 예시(1080×1920)입니다.
실행 결과는 예시를 덮어쓰지 않도록 `screen_result.png`라는 다른 이름으로 저장됩니다.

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
`pip install ppadb`는 다른 패키지라서 동작하지 않습니다.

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

```bash
python main18-1.py
```

```
찾은 디바이스: R3CN1234567
```

```bash
python main18-3.py
```

```
찾은 디바이스: R3CN1234567
캡쳐한 화면을 저장했습니다: C:\...\Automation_Smartphone\screen_result.png
```

캡쳐 파일은 실행한 위치와 상관없이 항상 `main18-3.py`와 같은 폴더에 저장됩니다.
휴대폰을 2대 이상 연결하면 `디바이스가 2대 연결되어 있어 첫 번째(...)를 사용합니다.` 라는 줄이 함께 나옵니다.

## 문제 해결

| 화면에 나온 메시지 | 원인 | 해결 방법 |
|---|---|---|
| `adb 서버에 연결할 수 없습니다. adb 서버가 실행 중인지 확인하세요.` | adb 서버가 꺼져 있습니다. | 위의 "3. adb 서버 켜기"대로 `adb devices`를 한 번 실행한 뒤 다시 실행하세요. |
| `사용할 수 있는 스마트폰을 찾지 못했습니다.` (아래에 기기 목록 없음) | 휴대폰이 컴퓨터에 안 보입니다. | 케이블(데이터 전송용인지), USB 디버깅 켜짐 여부를 확인하세요. Windows는 제조사 USB 드라이버가 필요할 수 있습니다. |
| `허용되지 않았거나(unauthorized) 오프라인(offline)인 기기: ...` | 휴대폰에서 "USB 디버깅 허용"을 누르지 않았거나 연결이 불안정합니다. | 휴대폰 화면의 허용 창에서 **허용**을 누르세요. 창이 안 보이면 케이블을 다시 꽂거나 `adb kill-server` 후 `adb devices`를 실행하세요. |
| `디바이스가 2대 연결되어 있어 첫 번째(...)를 사용합니다.` | 기기가 여러 대 연결되어 있습니다. | 원하는 기기만 남기고 나머지는 연결을 해제하세요. |
| `화면 캡쳐 결과가 비어 있어 저장하지 않았습니다. ...` | 휴대폰이 캡쳐 이미지를 보내지 않았습니다. | 화면이 켜져 있고 잠금이 풀려 있는지 확인하고 다시 실행하세요. |
| 처음 실행할 때 `SyntaxWarning: invalid escape sequence ...` 여러 줄 | 오래된 ppadb 라이브러리가 최신 파이썬(3.12 이상)에서 내는 경고입니다. | 동작에는 문제가 없고, 두 번째 실행부터는 보통 나오지 않습니다. 무시해도 됩니다. |
| 오류 없이 끝났는데 브라우저가 안 열림 | 휴대폰이 `keyevent 64`를 무시합니다. | 아래 "주의할 점"을 보세요. |

## 주의할 점

- **keyevent 64**: `input keyevent 64`(KEYCODE_EXPLORER)는 요즘 휴대폰에서 아무 일도 하지 않는 경우가 많습니다.
  그러면 `main18-3.py`는 오류 없이 홈 화면을 터치하게 됩니다. 브라우저가 안 열리면 코드의 주석에 있는
  `device.shell('am start -a android.intent.action.VIEW -d https://www.naver.com')`을 대신 쓰세요.
- **터치 좌표**: `main18-3.py`의 주소창 좌표 `423 136`은 특정 휴대폰 화면에 맞춘 값입니다.
  `adb shell wm size`로 화면 크기를 확인하고, 개발자 옵션의 **포인터 위치**를 켜서 주소창 좌표를 직접 찾아 바꾸세요.
- **input text 제한**: `input text`는 영어·숫자 위주로만 입력됩니다. 띄어쓰기는 `%s`로 바꿔 써야 하고
  (`input text hello%sworld`), 한글은 이 방법으로 입력할 수 없습니다.
