@echo off
chcp 65001 >nul
REM Cai thu vien Python va dang ky server MCP tim-tai-lieu vao Claude Desktop (backup .bak).
REM Claude Code: cai plugin bang /plugin (xem README.md), khong can buoc 2.
cd /d "%~dp0"
if not exist "tim_tai_lieu\google_scholar_server.py" (echo LOI: chay file nay trong thu muc cong-cu-luan-van. & pause & exit /b 1)

echo [1/2] Cai thu vien Python ...
python -m pip install --upgrade -r requirements.txt
if errorlevel 1 (echo LOI: pip install that bai. & pause & exit /b 1)

echo [2/2] Dang ky server vao claude_desktop_config.json ...
python -c "import json,os,sys,shutil;p=os.path.join(os.environ['APPDATA'],'Claude','claude_desktop_config.json');os.makedirs(os.path.dirname(p),exist_ok=True);c=json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {};os.path.exists(p) and shutil.copy(p,p+'.bak');c.setdefault('mcpServers',{})['tim-tai-lieu']={'command':sys.executable,'args':[os.path.join(os.getcwd(),'tim_tai_lieu','google_scholar_server.py')]};json.dump(c,open(p,'w',encoding='utf-8'),indent=2,ensure_ascii=False);print('OK:',p)"
if errorlevel 1 (echo LOI: khong ghi duoc config. & pause & exit /b 1)

python tim_tai_lieu\test_tim_tai_lieu.py
echo.
echo Xong. Thoat han Claude Desktop (ca icon khay he thong) roi mo lai.
echo Can them Tectonic (hoac MiKTeX/TeX Live co XeLaTeX) de dung PDF: https://tectonic-typesetting.github.io
pause
