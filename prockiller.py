# -*- coding: utf-8 -*-
import ctypes
import os
import threading

import darkdetect as dd
import psutil
from PIL import Image, ImageEnhance
from pystray import Icon, Menu, MenuItem
from xdg_base_dirs import xdg_config_home

from utils import resource_path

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

        icon_image = Image.open(resource_path('Assets/sample.ico'))
        dimm_image = ImageEnhance.Brightness(icon_image.convert('RGB')).enhance(0.5).convert('L')
        self.icon = {
            True: icon_image,
            False: dimm_image,
        }
        self.app = Icon(name=f'PYTHON.win32.{TITLE}', title=TITLE, icon=self.icon[self.enable])
        self.items = {
            # item: bool
        }
        # prepare config
        os.makedirs(xdg_config_home() / TITLE, exist_ok=True)
        CONFIG.touch()

    def buildMenu(self):
        try:
            marks = ('#', ';')
            lines = []
            try:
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
            except Exception:
                pass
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


if __name__ == '__main__':
    taskTray().runApp()
