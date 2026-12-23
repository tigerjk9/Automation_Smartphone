import re
import sys

try:
    from ppadb.client import Client  # adb 사용을 위해 라이브러리 가져오기 (pip 패키지 이름은 pure-python-adb)
    from ppadb.device import Device
except ImportError:
    print('ppadb 라이브러리가 없습니다. 이 폴더에서 pip install -r requirements.txt 를 먼저 실행하세요.')
    sys.exit(1)

client = Client(host="127.0.0.1", port=5037)  # 127.0.0.1 IP의 5037 포트로 접속합니다. ADB 사용을 위한 고정 IP와 포트주소입니다.

try:
    with client.create_connection() as conn:  # adb 서버에 접속해서
        conn.send('host:devices')             # 연결된 기기 목록을 달라고 하고
        answer = conn.receive()               # 답을 받습니다. 한 줄에 '시리얼(탭)상태' 가 하나씩 들어 있습니다.
except (RuntimeError, OSError, ValueError) as error:
    if 'connecting to' in str(error):  # adb 서버가 꺼져 있으면 접속부터 실패합니다.
        print('adb 서버에 연결할 수 없습니다. adb 서버가 실행 중인지 확인하세요.')
        print('- Windows: 이 폴더에서 platform-tools\\adb.exe devices 를 한 번 실행하면 서버가 켜집니다.')
        print('- macOS/Linux: README.md의 "adb 서버 켜기"를 참고하세요.')
    else:  # 서버는 켜져 있는데 요청을 거절했습니다.
        print('adb 서버가 기기 목록을 주지 않았습니다. adb kill-server 후 adb devices 를 실행하고 다시 해 보세요.')
    print('- 원래 이유:', str(error).split('\n')[0])
    sys.exit(1)

# 상태마다 무엇을 하면 되는지 적어 둔 표입니다. 상태가 device 이면 바로 쓸 수 있습니다.
solutions = {
    'unauthorized': '휴대폰 화면에 뜬 "USB 디버깅 허용" 창에서 허용을 누르세요. 창이 없으면 케이블을 다시 꽂으세요.',
    'offline': '케이블을 뺐다가 다시 꽂으세요. 그대로이면 휴대폰을 껐다 켜세요.',
    'no permissions': '컴퓨터(Linux)에 USB 권한이 없습니다. README.md의 "adb 서버 켜기"에서 Linux 부분을 따라 하세요.',
    'authorizing': '연결하는 중입니다. 잠시 뒤에 다시 실행하세요.',
    'connecting': '연결하는 중입니다. 잠시 뒤에 다시 실행하세요.',
    'recovery': '휴대폰이 복구 모드입니다. 휴대폰을 다시 시작해 평소 화면으로 켜세요.',
    'sideload': '휴대폰이 업데이트 설치 모드입니다. 휴대폰을 다시 시작해 평소 화면으로 켜세요.',
    'bootloader': '휴대폰이 부트로더 모드입니다. 휴대폰을 다시 시작해 평소 화면으로 켜세요.',
}

lines = answer.splitlines()
find_devices = []  # 바로 쓸 수 있는 기기의 시리얼을 모읍니다.
print(f'연결된 기기: {len(lines)}대')

for line in lines:
    serial, _, state = line.partition('\t')
    if state.startswith('no permissions'):  # 뒤에 긴 영어 설명이 붙어 와서 앞부분만 씁니다.
        state = 'no permissions'
    print(f'- {serial}: {state}')
    if state != 'device':
        print('  해결:', solutions.get(state, '케이블을 다시 꽂고 휴대폰을 평소 화면으로 켠 뒤 다시 실행하세요.'))
        continue

    try:  # 쓸 수 있는 기기라면 휴대폰에 직접 물어봅니다.
        device = Device(client, serial)
        model = device.shell('getprop ro.product.model').strip()
        version = device.shell('getprop ro.build.version.release').strip()
        size = device.shell('wm size')
    except (RuntimeError, OSError, ValueError) as error:  # 그 사이에 연결이 끊긴 경우입니다.
        print('  해결: 기기 정보를 읽지 못했습니다. 케이블을 다시 꽂고 다시 실행하세요.')
        print('  원래 이유:', str(error).split('\n')[0])
        continue
    # 화면 크기를 따로 바꿔 둔 휴대폰은 Override size 가 실제로 쓰는 크기입니다.
    found = re.search(r'Override size: (\d+x\d+)', size) or re.search(r'Physical size: (\d+x\d+)', size)
    size = found.group(1) if found else '알 수 없음'
    print(f'  모델명: {model or "알 수 없음"} / 안드로이드 버전: {version or "알 수 없음"} / 화면 크기: {size}')
    find_devices.append(serial)

if len(find_devices) == 0:  # 쓸 수 있는 디바이스가 없다면 코드 종료합니다.
    print('사용할 수 있는 스마트폰을 찾지 못했습니다.')
    if len(lines) > 0:
        print('- 위에 적힌 해결 방법대로 한 뒤 다시 실행하세요.')
    else:
        print('- USB 케이블이 연결되어 있는지 확인하세요. (충전 전용 케이블은 안 됩니다)')
        print('- 휴대폰의 개발자 옵션에서 USB 디버깅을 켜세요.')
        print('- 휴대폰 화면에 뜬 "USB 디버깅 허용" 창에서 허용을 누르세요.')
    sys.exit(1)

print(f'찾은 디바이스: {find_devices[0]}')  # 찾은 디바이스의 시리얼 번호를 출력합니다.
if len(find_devices) > 1:
    print(f'디바이스가 {len(find_devices)}대 연결되어 있어 첫 번째({find_devices[0]})를 사용합니다.')
    print('- 다른 기기를 쓰려면 main18-2.py, main18-3.py 위쪽의 SERIAL 에 시리얼을 적으세요.')
