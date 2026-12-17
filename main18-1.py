import sys

from ppadb.client import Client  # adb 사용을 위해 라이브러리 가져오기 (pip 패키지 이름은 pure-python-adb)

client = Client(host="127.0.0.1", port=5037) # 127.0.0.1 IP의 5037 포트로 접속합니다. ADB 사용을 위한 고정 IP와 포트주소입니다.

try:
    all_devices = client.devices()  # 연결된 모든 디바이스 (허용 안 된 기기 포함)
except RuntimeError:  # adb 서버가 꺼져 있으면 여기서 오류가 납니다.
    print('adb 서버에 연결할 수 없습니다. adb 서버가 실행 중인지 확인하세요.')
    print('- Windows: 이 폴더에서 platform-tools\\adb.exe devices 를 한 번 실행하면 서버가 켜집니다.')
    print('- macOS/Linux: README.md의 "adb 서버 켜기"를 참고하세요.')
    sys.exit(1)

find_devices = client.devices(state="device")  # 'USB 디버깅 허용'까지 끝난 디바이스만 가져옵니다.

if len(find_devices) == 0:  # 디바이스를 찾지 못했다면 코드 종료합니다.
    print('사용할 수 있는 스마트폰을 찾지 못했습니다.')
    print('- USB 케이블이 연결되어 있는지 확인하세요. (충전 전용 케이블은 안 됩니다)')
    print('- 휴대폰의 개발자 옵션에서 USB 디버깅을 켜세요.')
    print('- 휴대폰 화면에 뜬 "USB 디버깅 허용" 창에서 허용을 누르세요.')
    for d in all_devices:  # 연결은 됐지만 아직 쓸 수 없는 기기를 알려 줍니다.
        print(f'  허용되지 않았거나(unauthorized) 오프라인(offline)인 기기: {d.serial}')
    sys.exit(1)

device = find_devices[0]
print(f'찾은 디바이스: {device.serial}')  # 찾은 디바이스의 시리얼 번호를 출력합니다.
if len(find_devices) > 1:
    print(f'디바이스가 {len(find_devices)}대 연결되어 있어 첫 번째({device.serial})를 사용합니다.')
