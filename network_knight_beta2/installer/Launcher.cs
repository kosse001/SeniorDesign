using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Threading;
using System.Text;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;

static class App {
    public static readonly string Home = AppDomain.CurrentDomain.BaseDirectory;
    public static string Data = Environment.GetEnvironmentVariable("NK_DESKTOP_DATA") ?? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NetworkKnightBeta", "Data");
    public static string Python { get { return Path.Combine(Home,"runtime","python.exe"); } }
    public static string PythonW { get { return Path.Combine(Home,"runtime","pythonw.exe"); } }
    public static string Script { get { return Path.Combine(Home,"app","desktop.py"); } }
    public static string Exe { get { return Path.Combine(Home,"NetworkKnight.exe"); } }
    public static bool PreviewMode=false;
    public static JavaScriptSerializer Json = new JavaScriptSerializer();
    public static string Q(string value) { return "\"" + value.Replace("\"", "\\\"") + "\""; }
    public static string Str(Dictionary<string,object> d,string k,string fallback="") { return d.ContainsKey(k) && d[k]!=null ? Convert.ToString(d[k]) : fallback; }
    public static Dictionary<string,object> Read(string name) {
        try { return Json.Deserialize<Dictionary<string,object>>(File.ReadAllText(Path.Combine(Data,name))); }
        catch { return new Dictionary<string,object>(); }
    }
    public static void ProtectData() {
        if(Directory.Exists(Data))return;
        Directory.CreateDirectory(Data);
        var security = new DirectorySecurity(); security.SetAccessRuleProtection(true,false);
        foreach(var sid in new SecurityIdentifier[] { WindowsIdentity.GetCurrent().User, new SecurityIdentifier(WellKnownSidType.LocalSystemSid,null), new SecurityIdentifier(WellKnownSidType.BuiltinAdministratorsSid,null) })
            security.AddAccessRule(new FileSystemAccessRule(sid,FileSystemRights.FullControl,InheritanceFlags.ContainerInherit|InheritanceFlags.ObjectInherit,PropagationFlags.None,AccessControlType.Allow));
        Directory.SetAccessControl(Data,security);
    }
    public static Dictionary<string,object> Helper(string command,string input) {
        var info = new ProcessStartInfo(Python,Q(Script)+" "+command+" --data "+Q(Data));
        info.UseShellExecute=false; info.CreateNoWindow=true; info.WindowStyle=ProcessWindowStyle.Hidden;
        info.RedirectStandardInput=true; info.RedirectStandardOutput=true; info.RedirectStandardError=true; info.WorkingDirectory=Home;
        using(var p=Process.Start(info)) {
            var output=p.StandardOutput.ReadToEndAsync();var error=p.StandardError.ReadToEndAsync();
            if(input!=null) p.StandardInput.Write(input);p.StandardInput.Close();
            if(!p.WaitForExit(120000)){ p.Kill(); throw new Exception("Setup took too long. Check launcher.log and retry."); }
            try { return Json.Deserialize<Dictionary<string,object>>(output.Result.Trim()); }
            catch { throw new Exception("Setup could not complete. " + error.Result.Substring(0,Math.Min(900,error.Result.Length))); }
        }
    }
    [DllImport("kernel32.dll",SetLastError=true)] static extern IntPtr OpenProcess(uint access,bool inherit,int pid);
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)] static extern bool QueryFullProcessImageName(IntPtr process,int flags,StringBuilder name,ref int length);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr handle);
    [DllImport("kernel32.dll")] static extern bool GetExitCodeProcess(IntPtr process,out uint code);
    public static bool OwnedProcessAlive(Dictionary<string,object> state) {
        int pid; if(!Int32.TryParse(Str(state,"pid"),out pid))return false;
        IntPtr handle=OpenProcess(0x1000,false,pid);if(handle==IntPtr.Zero)return false;
        try {uint code;int length=2048;var name=new StringBuilder(length);return GetExitCodeProcess(handle,out code) && code==259 && QueryFullProcessImageName(handle,0,name,ref length) && String.Equals(name.ToString(),PythonW,StringComparison.OrdinalIgnoreCase);}
        finally {CloseHandle(handle);}
    }
    public static Dictionary<string,object> RuntimeState() {
        var state=Read("status.json");if(OwnedProcessAlive(state))return state;
        var launch=Read("launch.json");if(OwnedProcessAlive(launch))return launch;
        DateTime a,b;if(DateTime.TryParse(Str(launch,"updated"),out a) && (!DateTime.TryParse(Str(state,"updated"),out b) || a>b)) {
            launch["state"]="error";launch["message"]="The background process stopped before startup completed. Open the diagnostic log, then retry.";return launch;
        }
        return state;
    }
    public static void Start() {
        if(!File.Exists(Path.Combine(Data,"settings.json")))throw new Exception("Complete Setup first.");
        if(OwnedProcessAlive(RuntimeState())) return;
        File.Delete(Path.Combine(Data,"stop.request"));
        var info=new ProcessStartInfo(PythonW,Q(Script)+" run --data "+Q(Data));
        info.UseShellExecute=false; info.CreateNoWindow=true;info.WindowStyle=ProcessWindowStyle.Hidden;info.WorkingDirectory=Home;
        using(var p=Process.Start(info)) {
            var pending=new Dictionary<string,object>{{"pid",p.Id},{"state","starting"},{"message","Starting monitoring and checking its dependencies..."},{"updated",DateTime.UtcNow.ToString("o")}};
            File.WriteAllText(Path.Combine(Data,"launch.json"),Json.Serialize(pending));
        }
    }
    public static bool Stop() {
        if(!Directory.Exists(Data))return true;
        var state=RuntimeState();
        if(!OwnedProcessAlive(state))return true;
        File.WriteAllText(Path.Combine(Data,"stop.request"),DateTime.UtcNow.ToString("o"));
        for(int i=0;i<180;i++){ if(!OwnedProcessAlive(state))return true;Thread.Sleep(1000); }
        return false;
    }
    public static void AutoStart(bool enabled) {
        using(var key=Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Run")) {
            if(enabled)key.SetValue("NetworkKnightBeta",Q(Exe)+" --background");else key.DeleteValue("NetworkKnightBeta",false);
        }
    }
    public static bool AutoEnabled() { try {using(var key=Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Run"))return key!=null && key.GetValue("NetworkKnightBeta")!=null;} catch(System.Security.SecurityException){return false;} }
    [STAThread] public static int Main(string[] args) {
        try {
            for(int i=0;i+1<args.Length;i++)if(args[i]=="--data-dir")Data=Path.GetFullPath(args[i+1]);
            if(args.Length>0 && args[0]=="--check") {
                var r=Helper("doctor",null); if(args.Length>1)File.WriteAllText(args[1],Json.Serialize(r));return Convert.ToBoolean(r["ok"])?0:1;
            }
            if(args.Length>0 && args[0]=="--stop")return Stop()?0:1;
            ProtectData();
            if(args.Length>0 && args[0]=="--background") {
                if(File.Exists(Path.Combine(Data,"settings.json")))Start();return 0;
            }
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            if(args.Length>1 && args[0]=="--preview") {
                PreviewMode=true; using(var f=new ControlCenter()) { f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-10000,-10000);f.ShowInTaskbar=false;f.Show();Application.DoEvents();f.PerformLayout(); using(var bmp=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(bmp,new Rectangle(0,0,f.Width,f.Height));bmp.Save(args[1]);} }
                return 0;
            }
            Application.Run(new ControlCenter());return 0;
        } catch(Exception ex) {
            if(args.Length>1 && args[0]=="--preview")File.WriteAllText(args[1]+".error.txt",ex.ToString());
            if(args.Length==0)MessageBox.Show(ex.Message,"Network Knight",MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}

class ControlCenter : Form {
    protected override bool ShowWithoutActivation {get{return App.PreviewMode;}}
    Label state=new Label(),message=new Label(),details=new Label();
    Button open=new Button(); CheckBox automatic=new CheckBox();
    TabControl tabs=new TabControl(); TabPage setup=new TabPage("Setup");
    ComboBox role=new ComboBox(); CheckBox shared=new CheckBox();
    GroupBox serverGroup,agentGroup,tlsGroup;
    Dictionary<string,TextBox> inputs=new Dictionary<string,TextBox>();
    System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer();
    bool busy=false,opening=false;
    public ControlCenter() {
        Text="Network Knight | Monitoring Control"; Size=new Size(820,800);MinimumSize=new Size(800,600);StartPosition=FormStartPosition.CenterScreen;
        Font=new Font("Segoe UI",10);BackColor=Color.FromArgb(245,248,252);
        var heading=new Label {Text="NETWORK KNIGHT",ForeColor=Color.FromArgb(16,60,90),Font=new Font("Segoe UI",21,FontStyle.Bold),Dock=DockStyle.Top,Height=65,Padding=new Padding(22,16,0,0)};
        tabs.Dock=DockStyle.Fill;var status=new TabPage("Monitoring");status.Padding=new Padding(24);
        var panel=new FlowLayoutPanel{Dock=DockStyle.Fill,FlowDirection=FlowDirection.TopDown,WrapContents=false,AutoScroll=true};
        state.Font=new Font("Segoe UI",23,FontStyle.Bold);state.Size=new Size(690,52);
        message.Size=new Size(690,125);details.Size=new Size(690,95);details.ForeColor=Color.DimGray;
        panel.Controls.Add(state);panel.Controls.Add(message);panel.Controls.Add(details);
        open=Button("Open dashboard",delegate {OpenDashboard();});open.Width=210;panel.Controls.Add(open);
        var row=new FlowLayoutPanel {Width=690,Height=65};
        row.Controls.Add(Button("Start monitoring",async delegate {await Work(delegate {App.Start();return "Starting monitoring. Status will update here.";});}));
        row.Controls.Add(Button("Stop monitoring",async delegate {await Work(delegate {if(!App.Stop())throw new Exception("Monitoring is still stopping. Wait and try again; no data was deleted.");return "Monitoring stopped. Saved logs remain available.";});}));
        panel.Controls.Add(row);
        automatic.Text="Start monitoring automatically when I sign in to Windows";automatic.Width=690;automatic.Height=35;automatic.Checked=App.AutoEnabled();
        automatic.CheckedChanged+=delegate{try{App.AutoStart(automatic.Checked);}catch(Exception e){MessageBox.Show(e.Message);}};panel.Controls.Add(automatic);
        var access=new Label {Width=690,Height=80,Text="Closing this window or the browser leaves monitoring running. Automatic startup uses your Windows account permissions. Some Security logs require administrator access; denied sources are reported on Agent health."};panel.Controls.Add(access);
        panel.Controls.Add(Button("Restart with administrator access",async delegate {
            await Work(delegate {
                if(!App.Stop())throw new Exception("Wait for monitoring to stop first.");
                try {Process.Start(new ProcessStartInfo(App.Exe,"--background --data-dir "+App.Q(App.Data)){UseShellExecute=true,Verb="runas",WorkingDirectory=App.Home});}
                catch {throw new Exception("Administrator access was not granted. Use Start monitoring to resume with normal permissions.");}
                return "Administrator startup requested. Check the status above.";
            });
        },330));
        var lower=new FlowLayoutPanel {Width=690,Height=65};lower.Controls.Add(Button("Open diagnostic log",delegate{var file=Path.Combine(App.Data,"launcher.log");if(File.Exists(file))Process.Start("notepad.exe",App.Q(file));else MessageBox.Show("No runtime log yet. Complete Setup and start monitoring first.");},220));
        lower.Controls.Add(Button("Setup instructions",delegate{Process.Start(new ProcessStartInfo(Path.Combine(App.Home,"app","INSTALLATION.html")){UseShellExecute=true});},210));panel.Controls.Add(lower);
        status.Controls.Add(panel);tabs.TabPages.Add(status);tabs.TabPages.Add(setup);BuildSetup();Controls.Add(tabs);Controls.Add(heading);
        var config=App.Read("settings.json");if(config.Count==0)tabs.SelectedTab=setup;else {LoadSetup(config);try{App.Start();}catch(Exception e){message.Text=e.Message;}}
        timer.Interval=2000;timer.Tick+=delegate{RefreshStatus();};timer.Start();RefreshStatus();
    }
    Button Button(string text,EventHandler action,int width=195) {var b=new Button{Text=text,Width=width,Height=44,Margin=new Padding(0,8,10,8),FlatStyle=FlatStyle.System};b.Click+=action;return b;}
    GroupBox Group(string title,FlowLayoutPanel parent) {var g=new GroupBox{Text=title,Width=710,AutoSize=false,Height=50,Padding=new Padding(12)};var p=new TableLayoutPanel{AutoSize=false,Dock=DockStyle.Fill,ColumnCount=2,Width=675};p.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute,215));p.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute,450));g.Controls.Add(p);parent.Controls.Add(g);return g;}
    void Field(GroupBox g,string key,string caption,string value="",bool password=false,bool file=false) {
        var p=(TableLayoutPanel)g.Controls[0];int row=p.RowCount++;g.Height=50+p.RowCount*39;p.RowStyles.Add(new RowStyle(SizeType.Absolute,39));
        p.Controls.Add(new Label{Text=caption,AutoSize=true,Padding=new Padding(0,8,0,0)},0,row);
        var box=new TextBox{Text=value,UseSystemPasswordChar=password,Width=file?335:430,Margin=new Padding(0,6,0,0)};inputs[key]=box;
        if(file){var holder=new FlowLayoutPanel{Width=445,Height=38};holder.Controls.Add(box);var browse=new Button{Text="Browse",Width=85,Height=29,Margin=new Padding(8,4,0,0)};browse.Click+=delegate{using(var dialog=new OpenFileDialog{Filter="PEM files|*.pem;*.crt;*.key|All files|*.*"})if(dialog.ShowDialog()==DialogResult.OK)box.Text=dialog.FileName;};holder.Controls.Add(browse);p.Controls.Add(holder,1,row);}else p.Controls.Add(box,1,row);
    }
    void BuildSetup() {
        setup.Padding=new Padding(16);var p=new FlowLayoutPanel{Dock=DockStyle.Fill,AutoScroll=true,FlowDirection=FlowDirection.TopDown,WrapContents=false};
        p.Controls.Add(new Label{Text="Choose what this computer will do. Stop monitoring before changing setup.",Width=700,Height=32});
        role.DropDownStyle=ComboBoxStyle.DropDownList;role.Items.AddRange(new object[]{"Central server + this computer's agent","Agent only — sends logs to your central server"});role.SelectedIndex=0;role.Width=700;p.Controls.Add(role);
        serverGroup=Group("Central server",p);Field(serverGroup,"company","Company / lab name","My Lab");Field(serverGroup,"username","Admin username","admin");Field(serverGroup,"password","Password (12+ characters)","",true);Field(serverGroup,"confirm","Confirm password","",true);Field(serverGroup,"port","Dashboard port","8787");
        shared.Text="Allow other lab computers to connect (requires HTTPS certificates)";shared.Width=700;shared.Height=35;p.Controls.Add(shared);
        tlsGroup=Group("Shared server HTTPS",p);Field(tlsGroup,"hostname","Server LAN IP / DNS name");Field(tlsGroup,"cert_file","Server certificate PEM","",false,true);Field(tlsGroup,"key_file","Server private key PEM","",false,true);Field(tlsGroup,"server_ca","Trusted CA PEM","",false,true);tlsGroup.Visible=false;
        agentGroup=Group("Connect this agent",p);Field(agentGroup,"url","HTTPS server address","https://");Field(agentGroup,"token","This device's credential","",true);Field(agentGroup,"agent_ca","Trusted CA PEM (optional)","",false,true);agentGroup.Visible=false;
        EventHandler choose=delegate{bool isServer=role.SelectedIndex==0;serverGroup.Visible=isServer;shared.Visible=isServer;tlsGroup.Visible=isServer&&shared.Checked;agentGroup.Visible=!isServer;};role.SelectedIndexChanged+=choose;shared.CheckedChanged+=choose;
        p.Controls.Add(new Label{Text="For a new server, create your own administrator account. Existing accounts and logs are preserved. Agents need their own enrollment credential from Devices. No sample logs are added.",Width=700,Height=65});
        p.Controls.Add(Button("Save setup and start monitoring",async delegate {
            var data=new Dictionary<string,object>();foreach(var item in inputs)data[item.Key]=item.Value.Text;
            data["role"]=role.SelectedIndex==0?"server":"agent";data["shared"]=shared.Checked;data["ca_file"]=inputs[role.SelectedIndex==0?"server_ca":"agent_ca"].Text;
            if(role.SelectedIndex==0 && inputs["password"].Text!=inputs["confirm"].Text){MessageBox.Show("Passwords do not match.");return;}
            string serialized=App.Json.Serialize(data);
            bool saved = await Work(delegate{var reply=App.Helper("configure",serialized);if(!Convert.ToBoolean(reply["ok"]))throw new Exception(App.Str(reply,"message"));App.Start();return App.Str(reply,"message");});
            inputs["password"].Clear();inputs["confirm"].Clear();inputs["token"].Clear();
            if(saved){tabs.SelectedIndex=0;opening=true;}
        },350));setup.Controls.Add(p);
    }
    void LoadSetup(Dictionary<string,object> d) {
        bool server=App.Str(d,"role")=="server";role.SelectedIndex=server?0:1;role.Enabled=false;
        if(server){inputs["port"].Text=App.Str(d,"port","8787");shared.Checked=App.Str(d,"host")=="0.0.0.0";inputs["hostname"].Text=App.Str(d,"hostname");inputs["cert_file"].Text=App.Str(d,"cert_file");inputs["key_file"].Text=App.Str(d,"key_file");inputs["server_ca"].Text=App.Str(d,"ca_file");}
        else {inputs["url"].Text=App.Str(d,"url");inputs["agent_ca"].Text=App.Str(App.Read(Path.Combine("agent","config.json")),"ca_file");}
    }
    async Task<bool> Work(Func<string> action) {
        if(busy)return false;busy=true;tabs.Enabled=false;message.Text="Working... Please wait.";
        try {string result=await Task.Factory.StartNew(action);message.Text=result;return true;}
        catch(Exception e){MessageBox.Show(e.Message,"Network Knight needs attention",MessageBoxButtons.OK,MessageBoxIcon.Warning);message.Text=e.Message;return false;}
        finally{busy=false;tabs.Enabled=true;RefreshStatus();}
    }
    void RefreshStatus() {
        if(busy)return;var s=App.RuntimeState();string value=App.Str(s,"state","not configured");bool alive=App.OwnedProcessAlive(s);
        if(!alive && value!="error")value=File.Exists(Path.Combine(App.Data,"settings.json"))?"stopped":"setup needed";
        DateTime updated; if(alive && DateTime.TryParse(App.Str(s,"updated"),out updated) && (DateTime.UtcNow-updated.ToUniversalTime()).TotalSeconds>45)value="status delayed";
        state.Text=value.ToUpperInvariant();state.ForeColor=value=="running"?Color.ForestGreen:value=="error"?Color.Firebrick:Color.FromArgb(30,80,110);
        message.Text=App.Str(s,"message","Open Setup to configure this computer.");
        details.Text="Last update: "+App.Str(s,"updated","Not started")+"\nAgent check-in: "+App.Str(s,"last_contact","Not received yet")+"\nQueued records: "+App.Str(s,"queued","0")+"\nWindows access: "+(App.Str(s,"administrator")=="True"?"Administrator":"Standard account")+" | AI libraries: "+(s.ContainsKey("versions")?"Verified":"Not checked yet");
        open.Enabled=alive && (value=="running" || value=="attention" || value=="waiting");
        if(opening && open.Enabled && value!="waiting"){opening=false;OpenDashboard();}
    }
    void OpenDashboard(){string url=App.Str(App.Read("settings.json"),"url");if(Uri.IsWellFormedUriString(url,UriKind.Absolute))Process.Start(new ProcessStartInfo(url){UseShellExecute=true});}
}
