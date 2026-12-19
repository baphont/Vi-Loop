"""Package Windows applications for use without an external Python installation."""
from pathlib import Path
import os
import tempfile,subprocess,sys
from package import pack

if __name__ == '__main__':
    root=Path(__file__).resolve().parent
    icon=root/'docs/jc-display.png'
    for stem,title in [('Vi-iLoop', 'Vi-iLoop'), ('Vi-VLoop', 'Vi-Loop')]:
        with tempfile.TemporaryDirectory(prefix='jcw-build-') as temp:
            args=[sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--windowed',
                  '--workpath',temp+'/work','--specpath',temp,'--distpath',temp+'/dist',
                  '--add-data',str(root/'fonts')+';fonts','--name',title,'--icon',str(icon),'--add-data',str(icon)+';docs']
            for mod in ['QtQml','QtQuick','QtWebChannel','QtWebEngineCore']:
                args+=['--exclude-module','PySide6.'+mod]
            if title!='Vi-Las':args+=['--collect-all','imageio_ffmpeg']
            subprocess.run(args+[str(root/(stem+'.py'))],cwd=root,check=True)
            pack(Path(temp)/'dist'/title,Path(os.environ.get('JC_DIST', root/'dist')),icon,title.replace(' Pro','-pro'),'1.2.3.0')
