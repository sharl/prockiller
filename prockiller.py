# -*- coding: utf-8 -*-
import binascii
import ctypes
import io
import os
import threading

import darkdetect as dd
import psutil
from PIL import Image, ImageEnhance
from pystray import Icon, Menu, MenuItem
from xdg_base_dirs import xdg_config_home

TITLE = 'prockiller'
config = 'list.txt'
CONFIG = xdg_config_home() / TITLE / config
INTERVAL = 1

PreferredAppMode = {
    'Light': 0,
    'Dark': 1,
}
# https://github.com/moses-palmer/pystray/issues/130
ctypes.windll['uxtheme.dll'][135](PreferredAppMode[dd.theme()])


class taskTray:
    def __init__(self):
        self.stop_event = threading.Event()
        self.enable = True
        self.lastmod = None

        icon_image = Image.open(io.BytesIO(binascii.unhexlify(ICON.replace('\n', '').strip())))
        dimm_image = ImageEnhance.Brightness(icon_image.convert('RGB')).enhance(0.5).convert('L')
        self.icon = {
            True: icon_image,
            False: dimm_image,
        }
        self.app = Icon(name=f'PYTHON.win32.{TITLE}', title=TITLE, icon=self.icon[self.enable])
        self.items = {
            # item: bool
        }

    def buildMenu(self):
        try:
            marks = ('#', ';')
            lines = []
            with open(CONFIG) as fd:
                for line in fd.read().strip().split('\n'):
                    item = line.strip()
                    # start marks as comment
                    if item.startswith(marks):
                        continue
                    for mark in marks:
                        if mark in item:
                            item = item[:item.index(mark)].strip()
                    if not item:
                        continue
                    lines.append(item)
                    if item not in self.items:
                        self.items[item] = True
            # item deleted
            deleted = []
            for item in self.items:
                if item not in lines:
                    deleted.append(item)
            if deleted:
                for item in deleted:
                    del self.items[item]
        except Exception:
            pass

        menu = [
            MenuItem('Enable', self.toggleEnable, default=True, checked=lambda _: self.enable),
            Menu.SEPARATOR,
        ]

        for item in self.items:
            menu.append(MenuItem(item, self.toggleItem, checked=lambda x: self.items[str(x)]))

        menu.append(Menu.SEPARATOR)
        menu.append(MenuItem('Exit', self.stopApp))
        return Menu(*menu)

    def toggleEnable(self):
        self.enable = not self.enable
        self.app.icon = self.icon[self.enable]

    def toggleItem(self, _, _item):
        item = str(_item)
        self.items[item] = not self.items[item]

    def doTask(self):
        while not self.stop_event.is_set():
            # rebuild menu when CONFIG changed
            timestamp = os.path.getmtime(CONFIG)
            if self.lastmod != timestamp:
                self.lastmod = timestamp
                self.app.menu = self.buildMenu()
                self.app.update_menu()

            if not self.enable:
                if self.stop_event.wait(INTERVAL):
                    break
                continue

            for item in self.items:
                if self.items[item]:
                    for proc in psutil.process_iter(['name']):
                        if proc.info['name'] == item:
                            print(f"process '{item}' found")
                            try:
                                proc.terminate()
                                print(f"process '{item}' terminated")
                            except psutil.NoSuchProcess:
                                print(f"process '{item}' already not exist")
                            except Exception as e:
                                print(f"process '{item}': {e}")

            if self.stop_event.wait(INTERVAL):
                break

    def stopApp(self):
        self.stop_event.set()
        self.app.stop()

    def runApp(self):
        self.stop_event.clear()

        threading.Thread(target=self.doTask).start()

        self.app.run()


ICON = """
89504e470d0a1a0a0000000d4948445200000010000000100803000000282d0f53000000206348524d00007a26000080840000fa00000080e8000075
300000ea6000003a98000017709cba513c00000195504c5445fcfcfcfbfbfbf8f8f8fefefeebebebbcbcbc8c8c8c6c6c6c5b5b5b5858586565658484
84d0d1d1dededefdfdfdffffffeaeaeabdbcbda7a7a7afaeaeb8b8b8b5b5b5a3a3a38686855857563b3a3a7b7a7ae4e4e4787878404040c3c3c3fafa
fabdbdbd3b3b3abfbebe7e7e7d828181f8f7f7f9f9f9e6e6e6636363f7f8f78686862e2e2db9b9b8262626e1e1e1f6f7f6f7f7f7b9b9b96a6a6a0909
083d3d3e2424241d1c1ca8a8a89e9d9d9999995d5d5d0000000908080101010404040403033b3b3b929291ececec989898a5a5a5ababab0605050201
01040403020202020201030202474747b9b8b7b0afad3332320b0b0b0101000303021f1f1f151515454545818181adadada2a2a21212110d0d0cf0ef
ef767575535353828282c0c0c06e6e6e1b1c1b313131ddddddd1d1d06b6b6be5e5e5f7f8f8b0b0af5d5c5b020102030303161616ececebdbdbdb6969
69f9faf97b7b7bd2d2d19b9b9b9696964f4f4f070707080707a6a6a56d6d6de8e8e8121111555554f0eff0d9d9d95b5b5a4e4e4e4242413d3c3c3d3d
3d444444797978919091a9cc084000000001624b47440f18ba00d9000000097048597300006d5800006d5801d2b43e340000000774494d4507e90909
0b010e7f713eb6000000fd4944415418d30d8e555702011844bf6515b1180c0c8c55d155b1b095116c605903bb1b13bb5bccdfed3eceb9f79e332222
8a4d4d4bb7673832b3b27372ad2d4eb8f2f20b0add45c525a51e8bab65e515762754a8024fa58886aaea1a6f2dea341df50daa48237c4dcdbe9656b4
f9d1ee85288ad6d1d9d5ddd30b55415f3f44478003c1d0208786dd23a363108c331c891a3193062726a7ac649af119739673f3e4c2e21264992bab34
c374acad7363730bb2cd9d388d107781bdc4fe01e4f0e898c64992a7670ace2fa0c925ae188e9991c83570730b5d6cb8e37d34fac047e0290145f0fc
c22099e42bde027eeb39de3f529f5fdf3fa95fb8fe2ce11f27f132aa5a72d4590000000049454e44ae426082
"""

if __name__ == '__main__':
    taskTray().runApp()
