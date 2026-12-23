"""예제 하나를 가짜 adb 서버에 연결해 실행합니다. 테스트가 부르는 파일이라 직접 실행할 일은 없습니다.

사용법: python run_example.py 예제파일 가짜서버포트 [no-ppadb | no-file]

안전장치: 예제는 5037 포트(진짜 adb 서버)로 접속하려 하지만, 여기서 모든 접속을 가짜 서버의 포트로
돌려놓습니다. 그래서 진짜 adb 서버가 켜져 있고 휴대폰이 연결되어 있어도 그 휴대폰은 건드리지 않습니다.
"""
import runpy
import socket
import sys
import time

script, port, option = sys.argv[1], int(sys.argv[2]), (sys.argv[3:] or [''])[0]
if port == 5037:
    sys.exit('5037 은 진짜 adb 서버의 포트라서 테스트에 쓸 수 없습니다.')

real_connect = socket.socket.connect


def fake_connect(self, address):
    if address != ('127.0.0.1', 5037):
        raise AssertionError(f'예상하지 못한 주소로 접속하려고 했습니다: {address}')
    return real_connect(self, ('127.0.0.1', port))


socket.socket.connect = fake_connect
time.sleep = lambda seconds: None  # 기다리는 시간을 없앱니다.

if option == 'no-ppadb':  # 라이브러리를 설치하지 않은 컴퓨터 흉내
    sys.modules['ppadb'] = None
if option == 'no-file':  # 주피터 노트북처럼 __file__ 이 없는 환경 흉내
    with open(script, encoding='utf-8') as fp:
        exec(compile(fp.read(), 'notebook', 'exec'), {'__name__': '__main__'})
else:
    runpy.run_path(script, run_name='__main__')
