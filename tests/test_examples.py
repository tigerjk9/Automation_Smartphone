"""예제 3개를 가짜 adb 서버로 시험합니다. 휴대폰도, 진짜 adb 도 필요 없습니다.

저장소 폴더에서 실행하세요: python -m unittest discover -s tests
"""
import ast
import importlib.util
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest

from fake_adb import FakeAdb, make_png

TESTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS)
FIND, OPEN, ALL = 'main18-1.py', 'main18-2.py', 'main18-3.py'
READ_ONLY = ('wm size', 'getprop ')  # 휴대폰을 조작하지 않고 읽기만 하는 명령


def setUpModule():
    if importlib.util.find_spec('ppadb') is None:
        raise RuntimeError('먼저 pip install -r requirements.txt 를 실행하세요.')


class ExampleTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()  # 예제를 임시 폴더에 복사해 실행하므로 저장소에 사진이 생기지 않습니다.
        self.addCleanup(shutil.rmtree, self.folder)
        self.saved = os.path.join(self.folder, 'screen_result.png')

    def run_port(self, name, port, serial='', option=''):
        with open(os.path.join(ROOT, name), encoding='utf-8') as fp:
            code = fp.read()
        if serial:
            self.assertEqual(code.count('SERIAL = ""'), 1)
            code = code.replace('SERIAL = ""', f'SERIAL = "{serial}"')
        script = os.path.join(self.folder, name)
        with open(script, 'w', encoding='utf-8') as fp:
            fp.write(code)
        # 한국어 Windows 콘솔(cp949)에서 못 쓰는 글자를 출력하면 여기서 오류가 납니다.
        result = subprocess.run(
            [sys.executable, '-W', 'ignore', os.path.join(TESTS, 'run_example.py'), script, str(port), option],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.folder, timeout=30,
            env={**os.environ, 'PYTHONIOENCODING': 'cp949', 'PYTHONUTF8': '0'})
        self.assertEqual(result.stderr.decode('cp949', 'replace'), '')  # 영어 traceback 이 나오면 안 됩니다.
        return result.returncode, result.stdout.decode('cp949')

    def run_example(self, name, serial='', option='', **phone):
        """가짜 서버를 켜고 예제를 실행해 (종료 코드, 출력, 휴대폰이 받은 명령) 을 돌려줍니다."""
        with FakeAdb(**phone) as adb:
            code, output = self.run_port(name, adb.port, serial, option)
        return code, output, adb.commands

    def actions(self, commands):
        return [command for _, command in commands if not command.startswith(READ_ONLY)]


class ConnectTest(ExampleTest):
    """연결 단계: 예제 3개가 모두 같은 방식으로 안내해야 합니다."""

    def test_server_off(self):
        with socket.socket() as closed:  # 포트만 잡고 listen 하지 않으면 접속이 거절됩니다.
            closed.bind(('127.0.0.1', 0))
            for name in (FIND, OPEN, ALL):
                with self.subTest(name):
                    code, output = self.run_port(name, closed.getsockname()[1])
                    self.assertEqual(code, 1)
                    self.assertIn('adb 서버에 연결할 수 없습니다', output)
                    self.assertIn('원래 이유: ERROR: connecting to 127.0.0.1:5037', output)

    def test_server_refuses(self):
        for name in (FIND, OPEN, ALL):
            for phone in ({'fail_list': 'device list broken'}, {'close_list': True}):
                with self.subTest(name, **phone):
                    code, output, _ = self.run_example(name, **phone)
                    self.assertEqual(code, 1)
                    self.assertIn('adb 서버가 기기 목록을 주지 않았습니다', output)
                    self.assertNotIn('adb 서버에 연결할 수 없습니다', output)
                    self.assertIn(phone.get('fail_list', '원래 이유:'), output)

    def test_no_device(self):
        for name in (FIND, OPEN, ALL):
            with self.subTest(name):
                code, output, _ = self.run_example(name, devices=())
                self.assertEqual(code, 1)
                self.assertIn('사용할 수 있는 스마트폰을 찾지 못했습니다', output)

    def test_only_unauthorized(self):
        for name in (OPEN, ALL):
            with self.subTest(name):
                code, output, commands = self.run_example(name, devices=[('S1', 'unauthorized')])
                self.assertEqual((code, commands), (1, []))
                self.assertIn('오프라인(offline)인 기기: S1', output)

    def test_library_missing(self):
        for name in (FIND, OPEN, ALL):
            with self.subTest(name):
                code, output, _ = self.run_example(name, option='no-ppadb')
                self.assertEqual(code, 1)
                self.assertIn('pip install -r requirements.txt', output)

    def test_two_devices(self):
        two = [('S1', 'device'), ('S2', 'device')]
        for name in (OPEN, ALL):
            with self.subTest(name):
                code, output, commands = self.run_example(name, devices=two)
                self.assertEqual((code, {serial for serial, _ in commands}), (0, {'S1'}))
                self.assertIn('디바이스가 2대 연결되어 있어 첫 번째(S1)를 사용합니다', output)

                code, output, commands = self.run_example(name, devices=two, serial='S2')
                self.assertEqual((code, {serial for serial, _ in commands}), (0, {'S2'}))
                self.assertIn('찾은 디바이스: S2', output)
                self.assertNotIn('첫 번째', output)

                code, output, commands = self.run_example(name, devices=two, serial='S9')
                self.assertEqual((code, commands), (1, []))
                self.assertIn('S9', output)
                self.assertIn('지금 쓸 수 있는 기기: S1, S2', output)

    def test_copied_functions_are_same(self):
        """main18-2 와 main18-3 에 복사해 둔 함수가 서로 달라지지 않았는지 봅니다."""
        found = []
        for name in (OPEN, ALL):
            with open(os.path.join(ROOT, name), encoding='utf-8') as fp:
                code = fp.read()
            functions = [node for node in ast.parse(code).body if isinstance(node, ast.FunctionDef)]
            lines = code.splitlines()
            found.append({f.name: lines[f.lineno - 1:f.end_lineno] for f in functions})
        self.assertEqual(set(found[0]), {'adb_connect', 'send'})
        self.assertEqual(found[0], found[1])

    def test_real_adb_port_is_never_touched(self):
        """5037 포트에 덫을 놓고 예제를 실행해, 아무도 접속하지 않는지 봅니다."""
        with socket.socket() as trap:
            try:
                trap.bind(('127.0.0.1', 5037))
            except OSError:
                self.skipTest('5037 포트를 이미 쓰고 있습니다. (진짜 adb 서버가 켜져 있는 것 같습니다)')
            trap.listen(5)
            trap.settimeout(0.2)
            self.assertEqual(self.run_example(ALL)[0], 0)
            with self.assertRaises(socket.timeout):
                trap.accept()


class FindTest(ExampleTest):
    """main18-1.py: 연결 점검"""

    def test_one_device(self):
        code, output, commands = self.run_example(FIND)
        self.assertEqual((code, self.actions(commands)), (0, []))  # 읽기만 하고 조작은 하지 않습니다.
        self.assertIn('- S1: device', output)
        self.assertIn('모델명: TEST-PHONE / 안드로이드 버전: 14 / 화면 크기: 1080x1920', output)
        self.assertIn('찾은 디바이스: S1\n', output.replace('\r\n', '\n'))

    def test_each_state(self):
        long_text = 'no permissions (user in plugdev group; are your udev rules wrong?); see [http://example.com]'
        for state, solution in (('unauthorized', '허용을 누르세요'), ('offline', '케이블을 뺐다가'),
                                (long_text, 'Linux'), ('recovery', '복구 모드'), ('sideload', '업데이트 설치 모드'),
                                ('authorizing', '잠시 뒤에'), ('host', '평소 화면으로')):
            with self.subTest(state):
                code, output, commands = self.run_example(FIND, devices=[('S1', state)])
                self.assertEqual((code, commands), (1, []))
                self.assertIn(f'- S1: {state.split(" (")[0]}', output)
                self.assertIn('해결: ', output)
                self.assertIn(solution, output)
                self.assertNotIn('찾은 디바이스', output)

    def test_mixed_states(self):
        code, output, _ = self.run_example(
            FIND, devices=[('S1', 'unauthorized'), ('S2', 'device'), ('S3', 'device')])
        self.assertEqual(code, 0)
        self.assertIn('연결된 기기: 3대', output)
        self.assertIn('찾은 디바이스: S2', output)
        self.assertIn('디바이스가 2대 연결되어 있어 첫 번째(S2)를 사용합니다', output)

    def test_override_size_and_empty_answers(self):
        code, output, _ = self.run_example(FIND, replies={
            'wm size': 'Physical size: 1440x3200\nOverride size: 1080x2400\n', 'getprop': ''})
        self.assertEqual(code, 0)
        self.assertIn('모델명: 알 수 없음 / 안드로이드 버전: 알 수 없음 / 화면 크기: 1080x2400', output)

    def test_disconnected_while_asking(self):
        code, output, _ = self.run_example(FIND, drop_after=1)
        self.assertEqual(code, 1)
        self.assertIn('기기 정보를 읽지 못했습니다', output)
        self.assertIn("device 'S1' not found", output)


class ControlTest(ExampleTest):
    """main18-2.py, main18-3.py: 휴대폰 조작"""

    def test_open_browser(self):
        code, output, commands = self.run_example(OPEN)
        self.assertEqual((code, commands), (0, [('S1', 'input keyevent 64')]))
        self.assertIn('명령을 보냈습니다', output)
        self.assertIn('안 열렸다면', output)

    def test_all_steps_in_order(self):
        code, output, commands = self.run_example(ALL)
        self.assertEqual(code, 0)
        self.assertEqual(self.actions(commands), [
            'input keyevent 64', 'input tap 423 136', 'input text www.naver.com', 'input keyevent 66',
            '/system/bin/screencap -p'])
        places = [output.index(f'[{number}/5]') for number in range(1, 6)]
        self.assertEqual(places, sorted(places))
        self.assertIn('캡쳐한 화면을 저장했습니다', output)
        with open(self.saved, 'rb') as fp:
            self.assertEqual(fp.read(), make_png())

    def test_tap_follows_screen_size(self):
        for size, tap in (('Physical size: 1080x1920\n', '423 136'),
                          ('Physical size: 1080x2400\n', '423 170'),
                          ('Physical size: 1440x3200\r\nOverride size: 720x1600\r\n', '282 113'),
                          ('', '423 136'),
                          ('java.lang.SecurityException: 0x0\n', '423 136')):
            with self.subTest(size):
                code, output, commands = self.run_example(ALL, replies={'wm size': size})
                self.assertEqual(code, 0)
                self.assertEqual(self.actions(commands)[1], f'input tap {tap}')
                self.assertIn(f'(좌표 {tap})', output)
                self.assertEqual('화면 크기를 읽지 못해' in output, 'size:' not in size)

    def test_phone_refuses(self):
        for answer in ("Exception occurred while executing 'tap':\njava.lang.SecurityException: INJECT_EVENTS \u2713\n",
                       'Error: Invalid arguments for command: input\n',
                       '/system/bin/sh: input: not found\n',
                       "cmd: Can't find service: input\n"):
            for name in (OPEN, ALL):
                with self.subTest(name, answer=answer):
                    code, output, commands = self.run_example(name, replies={'input': answer})
                    self.assertEqual((code, len(commands)), (1, 1))  # 첫 명령에서 바로 멈춥니다.
                    self.assertIn('휴대폰이 명령을 거부해서 멈췄습니다', output)
                    self.assertIn(answer.split()[0], output)
                    self.assertNotIn('명령을 보냈습니다', output)
                    self.assertFalse(os.path.exists(self.saved))

    def test_harmless_answer_is_not_refusal(self):
        answer = 'WARNING: linker: something is deprecated\n'
        code, output, _ = self.run_example(ALL, replies={'input': answer})
        self.assertEqual(code, 0)
        self.assertIn('휴대폰의 답', output)

    def test_disconnected_while_running(self):
        for name, last in ((OPEN, 1), (ALL, 6)):  # main18-3 은 화면 크기 조회까지 명령이 6개입니다.
            for count in range(last):
                with self.subTest(name, count=count):
                    code, output, commands = self.run_example(name, drop_after=count)
                    self.assertEqual((code, len(commands)), (1, count))
                    self.assertIn('통신이 끊겨 멈췄습니다', output)
                    self.assertIn("device 'S1' not found", output)
                    self.assertFalse(os.path.exists(self.saved))

    def test_broken_screencap_is_not_saved(self):
        for picture in (b'', b'/system/bin/sh: screencap: not found\n', make_png()[:40], make_png()[8:]):
            with self.subTest(picture):
                code, output, _ = self.run_example(ALL, screencap=picture)
                self.assertEqual(code, 1)
                self.assertIn('온전한 화면 사진을 받지 못해', output)
                self.assertIn(repr(picture[:60]), output)
                self.assertFalse(os.path.exists(self.saved))

    def test_warning_around_screencap_is_removed(self):
        code, _, _ = self.run_example(ALL, screencap=b'[Warning] Multiple displays\n' + make_png() + b'\nbye')
        self.assertEqual(code, 0)
        with open(self.saved, 'rb') as fp:
            self.assertEqual(fp.read(), make_png())

    def test_without_file_name(self):
        """__file__ 이 없는 환경에서는 현재 폴더에 저장합니다."""
        code, _, _ = self.run_example(ALL, option='no-file')
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(self.saved))


if __name__ == '__main__':
    unittest.main()
