// JC.WAAKU Windows x64 launcher. Compile with BuildInfo.cs and the embedded package.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Windows.Forms;
using System.Runtime.InteropServices;
using System.Drawing;

static class Launcher {
    [DllImport("kernel32.dll")] static extern ushort GetUserDefaultUILanguage();
    static string TextFor(string zh,string en,string ja) {
        int lang=GetUserDefaultUILanguage()&1023;
        string test=Environment.GetEnvironmentVariable("JC_UI_LANG")??"";
        if(test.Length>0)lang=test.StartsWith("zh")?4:test.StartsWith("ja")?17:9;
        return lang==4?zh:lang==17?ja:en;
    }
    static bool Test {get{return Environment.GetEnvironmentVariable("JC_UI_TEST")=="smoke";}}
    static string Quote(string arg) {
        var s=new StringBuilder("\""); int n=0;
        foreach(char c in arg){
            if(c=='\\'){n++;continue;}
            if(c=='"')s.Append('\\',2*n+1);else s.Append('\\',n);
            s.Append(c);n=0;
        }
        return s.Append('\\',2*n).Append('"').ToString();
    }
    static string Hash(Stream stream){
        using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
    }
    static string Under(string root,string name){
        string path=Path.GetFullPath(Path.Combine(root,name));
        if(!path.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase)||
           name.Contains(":")||Path.IsPathRooted(name))throw new InvalidDataException("Invalid package path.");
        return path;
    }
    static bool Link(string path){return (File.GetAttributes(path)&FileAttributes.ReparsePoint)!=0;}
    static void CreateFolder(string path){
        Directory.CreateDirectory(path);
        if(Link(path))throw new IOException("Invalid runtime directory.");
    }
    static bool Complete(string folder){
        string mark=Path.Combine(folder,".complete");
        if(!File.Exists(mark)||Link(folder)||Link(mark)||File.ReadAllText(mark)!=Build.Id)return false;
        // Only inspect the local runtime. Do not open the large embedded archive on warm starts.
        using(var list=new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("files"))){
            string line;
            while((line=list.ReadLine())!=null){
                var pair=line.Split('\t');
                string path=Under(folder,pair[0]);
                var f=new FileInfo(path);
                if(!f.Exists || (f.Attributes&FileAttributes.ReparsePoint)!=0 || f.Length!=long.Parse(pair[1]))return false;
                if(pair[0]==Build.Exe){
                    using(var input=File.OpenRead(path))if(Hash(input)!=pair[2])return false;
                }
            }
        }
        return true;
    }
    static void Extract(string temp){
        using(var form=new Form())
        using(var zipData=Assembly.GetExecutingAssembly().GetManifestResourceStream("runtime")){
            var bar=new ProgressBar{Dock=DockStyle.Bottom,Height=6};
            var label=new Label{Text=TextFor("首次啟動，正在準備元件…","Preparing files for the first launch…","初回起動の準備中…"),Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleCenter};
            form.StartPosition=FormStartPosition.CenterScreen;
            form.FormBorderStyle=FormBorderStyle.None;
            form.ShowInTaskbar=false;
            form.ClientSize=new Size(360,100);
            form.BackColor=Color.FromArgb(33,34,36);form.ForeColor=Color.White;
            if(Hash(zipData)!=Build.Id)throw new InvalidDataException("Package checksum mismatch.");
            zipData.Position=0;
            using(var fonts=new ZipArchive(zipData,ZipArchiveMode.Read,true)){
                var entry=fonts.GetEntry("_internal/fonts/WAAKUFold-SemiBold.ttf");
                if(entry!=null)using(var stream=entry.Open())form.Font=BrandFont.Load(stream,11);
            }
            zipData.Position=0;form.Text=Build.Title+"｜JC.WAAKU";
            form.Controls.Add(label);form.Controls.Add(bar);
            if(!Test){form.Show();form.Refresh();}
            zipData.Position=0;
            using(var zip=new ZipArchive(zipData,ZipArchiveMode.Read)){
                long total=zipData.Length,done=0;
                foreach(var entry in zip.Entries){
                    string target=Under(temp,entry.FullName);
                    Directory.CreateDirectory(Path.GetDirectoryName(target));
                    using(var input=entry.Open())
                    using(var output=new FileStream(target,FileMode.CreateNew,FileAccess.Write,FileShare.None))
                        input.CopyTo(output);
                    done+=entry.CompressedLength;
                    if(!Test&&!form.IsDisposed){bar.Value=(int)Math.Min(100,done*100/total);Application.DoEvents();}
                }
            }
            File.WriteAllText(Path.Combine(temp,".complete"),Build.Id);
        }
    }
    static string Prepare(){
        var root=Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        if(String.IsNullOrEmpty(root))throw new IOException("LocalAppData unavailable.");
        foreach(string part in new[]{"JC.WORK","Runtime",Build.Key}){
            root=Path.Combine(root,part);CreateFolder(root);
        }
        string folder=Path.Combine(root,Build.Id.Substring(0,24));
        using(var guard=new Mutex(false,@"Local\JCWORK.Runtime."+Build.Id)){
            bool held=false;
            try{
                try{held=guard.WaitOne(TimeSpan.FromMinutes(3));}catch(AbandonedMutexException){held=true;}
                if(!held)throw new TimeoutException();
                if(!Complete(folder)){
                    var temp=Path.Combine(root,"pending-"+Guid.NewGuid().ToString("N"));
                    CreateFolder(temp);
                    try{
                        Extract(temp);
                        if(!Complete(temp))throw new InvalidDataException("Runtime verification failed.");
                        if(Directory.Exists(folder)){
                            if(Link(folder))throw new IOException("Unexpected link.");
                            Directory.Move(folder,folder+".incomplete-"+Guid.NewGuid().ToString("N"));
                        }
                        Directory.Move(temp,folder);
                    }finally{
                        if(Directory.Exists(temp)&&!Link(temp))Directory.Delete(temp,true);
                    }
                }
                return Path.Combine(folder,Build.Exe);
            }finally{if(held)guard.ReleaseMutex();}
        }
    }
    [STAThread] static int Main(string[] args){
        try{
            string exe=Prepare();
            var start=new ProcessStartInfo(exe,String.Join(" ",Array.ConvertAll(args,Quote))){
                WorkingDirectory=Environment.CurrentDirectory,UseShellExecute=false
            };
            using(var child=Process.Start(start)){child.WaitForExit();return child.ExitCode;}
        }catch(Exception ex){
            if(!Test)MessageBox.Show(TextFor("無法啟動。請確認可用磁碟空間或重新下載。","Cannot start. Check free disk space or download again.","起動できません。空き容量を確認するか、再ダウンロードしてください。")+"\n"+ex.Message,Build.Title+"｜JC.WAAKU",MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}