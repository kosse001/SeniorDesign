#define ProductName "Network Knight Beta AI"
#ifdef TestBuild
#define StartupValue "NetworkKnightBetaInstallerVerification"
#else
#define StartupValue "NetworkKnightBeta"
#endif
[Setup]
#ifdef TestBuild
AppId=NetworkKnightBetaInstallerVerification
#else
AppId=NetworkKnightBetaAI
#endif
AppName={#ProductName}
AppVersion=1.0.0
AppPublisher=Network Knight Senior Design Team
DefaultDirName={localappdata}\Programs\Network Knight Beta AI
DefaultGroupName=Network Knight Beta AI
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\installer-output
#ifdef TestBuild
OutputBaseFilename=Network-Knight-Installer-Verification
#else
OutputBaseFilename=Network-Knight-Beta-AI-Setup
#endif
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\NetworkKnight.exe
CloseApplications=yes
RestartApplications=no
SetupLogging=yes
DisableProgramGroupPage=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: checkedonce
Name: "autostart"; Description: "Start monitoring automatically when I sign in to Windows"; Flags: checkedonce

[Files]
Source: "..\staging\*"; DestDir: "{app}"; Excludes: "__pycache__\*,*.pyc"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Network Knight"; Filename: "{app}\NetworkKnight.exe"
Name: "{userdesktop}\Network Knight"; Filename: "{app}\NetworkKnight.exe"; Tasks: desktopicon
Name: "{group}\Uninstall Network Knight"; Filename: "{uninstallexe}"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#StartupValue}"; ValueData: """{app}\NetworkKnight.exe"" --background"; Tasks: autostart; Flags: uninsdeletevalue

[Run]
Filename: "{app}\NetworkKnight.exe"; Description: "Open Network Knight setup and status"; Flags: nowait postinstall skipifsilent

[Code]
function StopInstalled(Directory: String): Boolean;
var ExitCode: Integer;
begin
  Result := True;
  if FileExists(Directory + '\NetworkKnight.exe') then
    Result := Exec(Directory + '\NetworkKnight.exe', '--stop', Directory, SW_HIDE, ewWaitUntilTerminated, ExitCode) and (ExitCode = 0);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if not StopInstalled(ExpandConstant('{app}')) then
    Result := 'Network Knight is still running. Stop monitoring from its control window, then retry.';
end;

function InitializeUninstall(): Boolean;
begin
  Result := StopInstalled(ExpandConstant('{app}'));
  if not Result then
    MsgBox('Monitoring could not be stopped. Stop it from Network Knight, then uninstall again. Your saved data has not been removed.', mbError, MB_OK);
end;
