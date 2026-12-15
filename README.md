# prockiller

~/.config/prockiller/list.txt に記述されているプロセスを強制終了します

## Run

```
git clone https://github.com/sharl/prockiller.git
cd prockiller
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python prockiller.py
```

### Re-run

```powershell
cd prockiller
.\.venv\Scripts\activate
python prockiller.py
```

## Build

```powershell
pip install pyinstaller
pyinstaller "prockiller.py" "--onefile" "--noconsole" "--icon=Assets/sample.ico" "--exclude-module=PIL._avif" "--exclude-module=PIL._webp" "--exclude-module=PIL._imagingcms" "--exclude-module=PIL._imagingtk" "--add-data=Assets/sample.ico;Assets"
```