# PyInstaller spec: pyinstaller --noconfirm windows/dynamic-island.spec
a = Analysis(["dynamic_island.py"], pathex=[], binaries=[], datas=[], hiddenimports=[], hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="DynamicIsland", debug=False, strip=False, upx=True, console=False)
