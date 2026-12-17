from ppadb.client import Client
import os
import sys
import time

def adb_connect():
    client = Client(host="127.0.0.1", port=5037) 
    try:
        all_devices = client.devices()  # 연결된 모든 디바이스 (허용 안 된 기기 포함)
    except RuntimeError:  # adb 서버가 꺼져 있으면 여기서 오류가 납니다.
        print('adb 서버에 연결할 수 없습니다. adb 서버가 실행 중인지 확인하세요.')
        print('- Windows: 이 폴더에서 platform-tools\\adb.exe devices 를 한 번 실행하면 서버가 켜집니다.')
        print('- macOS/Linux: README.md의 "adb 서버 켜기"를 참고하세요.')
        sys.exit(1)

    find_devices = client.devices(state="device")  # 'USB 디버깅 허용'까지 끝난 디바이스만

    if len(find_devices) == 0:
        print('사용할 수 있는 스마트폰을 찾지 못했습니다.')
        print('- USB 케이블이 연결되어 있는지 확인하세요. (충전 전용 케이블은 안 됩니다)')
        print('- 휴대폰의 개발자 옵션에서 USB 디버깅을 켜세요.')
        print('- 휴대폰 화면에 뜬 "USB 디버깅 허용" 창에서 허용을 누르세요.')
        for d in all_devices:  # 연결은 됐지만 아직 쓸 수 없는 기기를 알려 줍니다.
            print(f'  허용되지 않았거나(unauthorized) 오프라인(offline)인 기기: {d.serial}')
        sys.exit(1)

    device = find_devices[0]
    print(f'찾은 디바이스: {device.serial}')
    if len(find_devices) > 1:
        print(f'디바이스가 {len(find_devices)}대 연결되어 있어 첫 번째({device.serial})를 사용합니다.')

    return device, client

device, client = adb_connect()

device.shell('input keyevent 64')  # 웹 브라우저를 실행합니다.
# 브라우저가 안 열리면 (요즘 휴대폰은 keyevent 64를 무시하기도 합니다) 위 줄 대신 아래 줄을 쓰세요.
# device.shell('am start -a android.intent.action.VIEW -d https://www.naver.com')
time.sleep(2.0)

xyPosition = "423 136" 
device.shell(f'input tap {xyPosition}')  # 주소창으로 이동하여 터치합니다. 좌표는 휴대폰마다 다릅니다(화면 크기는 adb shell wm size 로 확인).
time.sleep(2.0)

url = "www.naver.com"   # URL을 입력합니다.
device.shell(f'input text {url}')
time.sleep(2.0)

device.shell('input keyevent 66')  # 엔터를 누릅니다.
time.sleep(2.0)

result = device.screencap()  # 스크린 캡쳐한 화면을 result 변수에 넣어줍니다.
# 이 파이썬 파일이 있는 폴더에 screen_result.png의 이름으로 캡쳐한 사진을 저장합니다.
# (저장소에 들어 있는 예시 사진 screen.png를 덮어쓰지 않도록 이름을 다르게 했습니다.)
save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'screen_result.png')
if not result:  # 캡쳐 결과가 비어 있으면 빈 파일을 만들지 않습니다.
    print('화면 캡쳐 결과가 비어 있어 저장하지 않았습니다. 휴대폰 화면이 켜져 있는지 확인하고 다시 실행하세요.')
    sys.exit(1)
with open(save_path, "wb") as fp:  # with문을 사용하면 close를 하지 않아도 with블록이 끝나면 자동으로 close해준다.
    fp.write(result)
print(f'캡쳐한 화면을 저장했습니다: {save_path}')
