"""진짜 휴대폰 없이 예제를 시험하기 위한 가짜 adb 서버입니다. (표준 라이브러리만 사용)"""
import socket
import struct
import threading
import zlib


def make_png(width=8, height=8):
    """아주 작은 온전한 PNG 사진을 만듭니다."""
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    pixels = (b'\0' + b'\x20\x60\xa0' * width) * height
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(pixels)) + chunk(b'IEND', b''))


class FakeAdb:
    """비어 있는 포트에서 켜지고, 휴대폰이 받은 명령을 commands 에 (시리얼, 명령) 으로 적어 둡니다."""

    def __init__(self, devices=(('S1', 'device'),), replies=None, screencap=None,
                 fail_list='', close_list=False, drop_after=None):
        self.devices = dict(devices)
        self.replies = {  # 명령이 이 글자로 시작하면 이 답을 보냅니다. 없으면 빈 답입니다.
            'getprop ro.product.model': 'TEST-PHONE\n',
            'getprop ro.build.version.release': '14\n',
            'wm size': 'Physical size: 1080x1920\n',
            **(replies or {}),
        }
        self.screencap = make_png() if screencap is None else screencap
        self.fail_list = fail_list    # 기기 목록 요청에 보낼 FAIL 이유
        self.close_list = close_list  # 기기 목록 요청에 답하지 않고 끊기
        self.drop_after = drop_after  # 명령을 이만큼 받은 뒤 휴대폰이 사라짐
        self.commands = []

    def __enter__(self):
        self.server = socket.socket()
        self.server.bind(('127.0.0.1', 0))  # 0 은 '아무 빈 포트' 입니다. 5037 은 쓰지 않습니다.
        self.server.listen(20)
        self.port = self.server.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True).start()
        return self

    def __exit__(self, *_):
        self.server.close()

    def _accept(self):
        while True:
            try:
                conn = self.server.accept()[0]
            except OSError:  # 서버를 닫으면 끝납니다.
                return
            threading.Thread(target=self._talk, args=(conn,), daemon=True).start()

    @staticmethod
    def _read(conn, size):
        data = b''
        while len(data) < size:
            part = conn.recv(size - len(data))
            if not part:
                raise OSError('closed')
            data += part
        return data

    def _talk(self, conn):
        with conn:
            try:
                serial = None
                while True:
                    message = self._read(conn, int(self._read(conn, 4), 16)).decode()
                    if message.startswith('host:transport:'):
                        serial = message[len('host:transport:'):]
                        reason = self._why_not(serial)
                        if reason:
                            return self._fail(conn, reason)
                        conn.sendall(b'OKAY')
                    elif message.startswith('shell:') and serial:
                        return self._shell(conn, serial, message[len('shell:'):])
                    elif message == 'host:devices':
                        return self._list(conn)
                    else:
                        return self._fail(conn, f'unknown host service: {message}')
            except OSError:
                pass

    def _why_not(self, serial):
        state = self.devices.get(serial)
        if state is None or (self.drop_after is not None and len(self.commands) >= self.drop_after):
            return f"device '{serial}' not found"
        if state == 'unauthorized':
            return "device unauthorized.\nThis adb server's $ADB_VENDOR_KEYS is not set"
        return '' if state == 'device' else f'device {state}'

    def _fail(self, conn, reason):
        conn.sendall(b'FAIL%04x' % len(reason) + reason.encode())

    def _list(self, conn):
        if self.close_list:
            return
        if self.fail_list:
            return self._fail(conn, self.fail_list)
        text = ''.join(f'{serial}\t{state}\n' for serial, state in self.devices.items()).encode()
        conn.sendall(b'OKAY%04x' % len(text) + text)

    def _shell(self, conn, serial, command):
        self.commands.append((serial, command))
        reply = b''
        if command == '/system/bin/screencap -p':
            reply = self.screencap
        for start, text in self.replies.items():
            if command.startswith(start):
                reply = text.encode()
        conn.sendall(b'OKAY' + reply)
