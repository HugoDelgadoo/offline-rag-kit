# PyInstaller spec for the standalone offline-rag.exe (one file, console app).
#
# Build from the repository root (see .github/workflows/build-exe.yml):
#   python -m pip install . pyinstaller==6.22.3
#   python -m PyInstaller --clean --noconfirm packaging/offline-rag.spec
# The result is dist/offline-rag.exe (dist/offline-rag on Linux/macOS).
from PyInstaller.utils.hooks import collect_all

# PyMuPDF ships its MuPDF libraries as binaries inside the package; collect all of it.
datas, binaries, hiddenimports = collect_all("pymupdf")

a = Analysis(
    ["offline_rag_exe.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=["tkinter"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="offline-rag",
    console=True,
    upx=False,
    strip=False,
    debug=False,
)
