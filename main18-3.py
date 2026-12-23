import os
import re
import sys
import time

try:
    from ppadb.client import Client
except ImportError:
    print('ppadb 라이브러리가 없습니다. 이 폴더에서 pip install -r requirements.txt 를 먼저 실행하세요.')
    sys.exit(1)

SERIAL = ""  # 휴대폰이 여러 대면 쓸 기기의 시리얼을 적으세요. 예: "R3CN1234567" (비우면 첫 번째 기기)

def adb_connect():  # 연결방법을 함수화
    client = Client(host="127.0.0.1", port=5037)
    try:
        find_devices = client.devices(state="device")   # 'USB 디버깅 허용'까지 끝난 디바이스만
        all_devices = find_devices or client.devices()  # 하나도 없으면 허용 안 된 기기까지 다시 찾아봅니다.
    except (RuntimeError, OSError, ValueError) as error:
        if 'connecting to' in str(error):  # adb 서버가 꺼져 있으면 접속부터 실패합니다.
            print('adb 서버에 연결할 수 없습니다. adb 서버가 실행 중인지 확인하세요.')
            print('- Windows: 이 폴더에서 platform-tools\\adb.exe devices 를 한 번 실행하면 서버가 켜집니다.')
            print('- macOS/Linux: README.md의 "adb 서버 켜기"를 참고하세요.')
        else:  # 서버는 켜져 있는데 요청을 거절했습니다.
            print('adb 서버가 기기 목록을 주지 않았습니다. adb kill-server 후 adb devices 를 실행하고 다시 해 보세요.')
        print('- 원래 이유:', str(error).split('\n')[0])
        sys.exit(1)

    if len(find_devices) == 0:
        print('사용할 수 있는 스마트폰을 찾지 못했습니다. main18-1.py 를 실행하면 기기 상태와 해결 방법이 나옵니다.')
        for d in all_devices:  # 연결은 됐지만 아직 쓸 수 없는 기기를 알려 줍니다.
            print(f'- 허용되지 않았거나(unauthorized) 오프라인(offline)인 기기: {d.serial}')
        sys.exit(1)

    device = find_devices[0]
    if SERIAL:  # 시리얼을 적어 두었다면 그 기기를 고릅니다.
        serials = [d.serial for d in find_devices]
        if SERIAL not in serials:
            print(f'SERIAL 에 적은 기기({SERIAL})를 쓸 수 없습니다. 연결과 시리얼을 확인하세요.')
            print('- 지금 쓸 수 있는 기기:', ', '.join(serials))
            sys.exit(1)
        device = find_devices[serials.index(SERIAL)]

    print(f'찾은 디바이스: {device.serial}')
    if len(find_devices) > 1 and not SERIAL:
        print(f'디바이스가 {len(find_devices)}대 연결되어 있어 첫 번째({device.serial})를 사용합니다. 바꾸려면 SERIAL 에 시리얼을 적으세요.')
    return device, client

def send(command):  # 휴대폰에 명령을 보내고, 휴대폰의 답을 확인합니다.
    reply = ' '.join(device.shell(command).split())  # 잘 되면 보통 아무 답도 오지 않습니다.
    if reply:
        print(f'  휴대폰의 답: {reply[:200]!a}')  # !a 는 콘솔이 못 쓰는 글자가 섞여도 오류 없이 출력합니다.
    if any(word in reply for word in ('Exception', 'Error:', '/sh:', 'cmd: ')):  # 거부할 때 오는 말들
        print('휴대폰이 명령을 거부해서 멈췄습니다. README.md의 "문제 해결"을 참고하세요.')
        sys.exit(1)

# 캡쳐한 사진은 이 파이썬 파일이 있는 폴더에 screen_result.png 로 저장합니다. (예시 사진 screen.png 를 덮어쓰지 않는 이름)
folder = os.getcwd()  # 주피터 노트북처럼 __file__ 이 없으면 현재 폴더를 씁니다.
if '__file__' in globals():
    folder = os.path.dirname(os.path.abspath(__file__))
save_path = os.path.join(folder, 'screen_result.png')

device, client = adb_connect()

try:
    print('[1/5] 브라우저를 엽니다')
    send('input keyevent 64')
    # 브라우저가 안 열리면 (요즘 휴대폰은 keyevent 64를 무시하기도 합니다) 위 줄 대신 아래 줄을 쓰세요.
    # send('am start -a android.intent.action.VIEW -d https://www.naver.com')
    time.sleep(2.0)

    x, y = 423, 136  # 화면 크기가 1080x1920 인 휴대폰에서 찾은 주소창 좌표입니다.
    size = device.shell('wm size')  # 내 휴대폰의 화면 크기를 물어봅니다. 크기를 바꿔 둔 휴대폰은 Override 가 진짜입니다.
    found = re.search(r'Override size: (\d+)x(\d+)', size) or re.search(r'Physical size: (\d+)x(\d+)', size)
    if found:  # 내 화면 크기에 맞춰 같은 비율의 위치로 바꿉니다.
        x = round(x * int(found.group(1)) / 1080)
        y = round(y * int(found.group(2)) / 1920)
    else:
        print('  화면 크기를 읽지 못해 기본 좌표를 그대로 씁니다.')
    # 주소창 높이는 비율대로 커지지 않아 조금 어긋날 수 있습니다. 그러면 여기에 x, y = 540, 200 처럼 직접 적으세요.
    print(f'[2/5] 주소창을 누릅니다 (좌표 {x} {y})')
    send(f'input tap {x} {y}')
    time.sleep(2.0)

    url = "www.naver.com"  # 입력할 주소입니다.
    print(f'[3/5] 주소를 입력합니다 ({url})')
    send(f'input text {url}')
    time.sleep(2.0)

    print('[4/5] 엔터를 누릅니다')
    send('input keyevent 66')
    time.sleep(2.0)

    print('[5/5] 화면을 캡쳐합니다')
    result = device.screencap()  # 스크린 캡쳐한 화면을 result 변수에 넣어줍니다.
except (RuntimeError, OSError, ValueError) as error:  # 도중에 케이블이 빠지면 여기로 옵니다.
    print('휴대폰과 통신이 끊겨 멈췄습니다. 케이블을 확인하고 main18-1.py 로 연결을 점검하세요.')
    print('- 원래 이유:', str(error).split('\n')[0])
    sys.exit(1)

# PNG 사진은 항상 정해진 글자로 시작하고 끝납니다. 둘 다 있어야 온전한 사진입니다.
start = result.find(b'\x89PNG\r\n\x1a\n')
end = result.rfind(b'IEND\xaeB`\x82')
if start == -1 or end < start:
    print('온전한 화면 사진을 받지 못해 저장하지 않았습니다. 휴대폰 화면을 켜고 다시 실행하세요.')
    print(f'- 받은 내용({len(result)}바이트)의 첫 부분: {bytes(result[:60])}')
    sys.exit(1)
with open(save_path, "wb") as fp:  # with문을 사용하면 close를 하지 않아도 with블록이 끝나면 자동으로 close해준다.
    fp.write(result[start:end + 8])  # 사진 앞뒤에 다른 글이 붙어 와도 사진만 저장합니다. (끝 표시가 8바이트)
print(f'캡쳐한 화면을 저장했습니다: {save_path}')
