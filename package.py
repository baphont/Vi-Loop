"""Build an extract-once Windows EXE from a tested PyInstaller --onedir output."""
from pathlib import Path
import sys,os,zipfile,hashlib,tempfile,subprocess,json,shutil,time
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pack(folder,out,icon,key,version):
    folder=Path(folder).resolve()
    title=folder.name
    exe=folder/(title+'.exe')
    assert exe.is_file() and (folder/'_internal').is_dir(),str(exe)
    out=Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    cc=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    launcher=Path(__file__).resolve().with_name('Launcher.cs')
    with tempfile.TemporaryDirectory(prefix='jcw-package-') as tmp:
        tmp=Path(tmp)
        from PIL import Image
        with Image.open(icon) as im:im.convert('RGBA').save(tmp/'app.ico',sizes=[(v,v) for v in (16,24,32,48,64,128,256)])
        manifest=[]
        with zipfile.ZipFile(tmp/'package.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for f in sorted(folder.rglob('*')):
                if f.is_dir():continue
                rel=f.relative_to(folder).as_posix()
                assert f.resolve().is_relative_to(folder) and '\t' not in rel
                if not (rel.startswith('_internal/') or rel==exe.name):raise ValueError(rel)
                manifest.append(rel+'\t'+str(f.stat().st_size)+'\t'+(digest(f) if f==exe else ''))
                z.write(f,rel)
        h=digest(tmp/'package.zip')
        (tmp/'files.txt').write_text('\n'.join(manifest),encoding='utf8')
        def cs(s):return json.dumps(s,ensure_ascii=False)
        (tmp/'BuildInfo.cs').write_text(f'''using System.Reflection;
[assembly: AssemblyCompany("JC.WAAKU")]
[assembly: AssemblyCopyright("JC.WAAKU")]
[assembly: AssemblyTitle({cs(title+'｜JC.WAAKU')})]
[assembly: AssemblyProduct({cs(title)})]
[assembly: AssemblyVersion("{version}")]
[assembly: AssemblyFileVersion("{version}")]
internal static class Build {{
 public const string Id="{h}", Title={cs(title)}, Key={cs(key)}, Exe={cs(exe.name)};
}}''',encoding='utf-8-sig')
        cmd=[str(cc),'/nologo','/utf8output','/codepage:65001','/target:winexe','/platform:x64','/optimize+','/r:System.Drawing.dll','/r:System.Windows.Forms.dll','/r:System.IO.Compression.dll','/win32icon:app.ico','/resource:package.zip,runtime','/resource:files.txt,files','/out:bootstrap.exe',str(launcher),str(launcher.with_name('BrandFont.cs')),'BuildInfo.cs']
        subprocess.run(cmd,cwd=tmp,check=True)
        dst=out/exe.name
        shutil.copy2(tmp/'bootstrap.exe',dst)
        assert digest(dst)==digest(tmp/'bootstrap.exe')
        print(title,dst.stat().st_size,h[:24],flush=True)
        return dst
if __name__=='__main__':
    pack(*sys.argv[1:])
