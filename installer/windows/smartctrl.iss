; SmartCTRL - Installateur Windows (Inno Setup 6)
;
; Ne pas compiler directement : utiliser   python build.py --installer
; (construit l'application puis appelle ISCC avec la bonne version)

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

#define AppName "SmartCTRL"
#define AppExe "smartctrl.exe"

[Setup]
AppId={{6F0C2B7E-3A41-4F7B-9C1D-5E8A2D4B9F13}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=SmartCTRL
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
; Une seule fenêtre UAC, ici : pare-feu et tâche planifiée administrateur
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\python\dist
OutputBaseFilename=SmartCTRL-Setup-{#AppVersion}
SetupIconFile=..\..\python\build\smartctrl.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=force

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "autostart"; Description: "Démarrer SmartCTRL avec Windows"; GroupDescription: "Options :"
Name: "desktopicon"; Description: "Créer une icône sur le Bureau"; GroupDescription: "Options :"

[Files]
Source: "..\..\python\dist\app\smartctrl\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "setup-task.ps1"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\Désinstaller {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
; Pare-feu : réseau local uniquement (le téléphone doit être sur le même Wi-Fi).
; Profils privé ET public : beaucoup de Wi-Fi domestiques sont classés « public » par Windows.
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""{#AppName}"""; Flags: runhidden; StatusMsg: "Configuration du pare-feu..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall add rule name=""{#AppName}"" dir=in action=allow program=""{app}\{#AppExe}"" protocol=TCP profile=private,public remoteip=localsubnet enable=yes"; Flags: runhidden; StatusMsg: "Configuration du pare-feu..."

; Tâche planifiée administrateur (avec ou sans démarrage automatique)
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\setup-task.ps1"" -Exe ""{app}\{#AppExe}"" -Autostart"; Flags: runhidden; Tasks: autostart; StatusMsg: "Configuration du démarrage..."
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\setup-task.ps1"" -Exe ""{app}\{#AppExe}"""; Flags: runhidden; Tasks: not autostart; StatusMsg: "Configuration du démarrage..."

; Lancement en fin d'installation, en tant qu'utilisateur normal :
; smartctrl.exe passe par la tâche planifiée puis ouvre la page du QR code
Filename: "{app}\{#AppExe}"; Description: "Lancer SmartCTRL"; Flags: postinstall nowait skipifsilent runasoriginaluser

[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/f /im {#AppExe}"; Flags: runhidden; RunOnceId: "StopApp"
Filename: "{sys}\schtasks.exe"; Parameters: "/delete /tn ""{#AppName}"" /f"; Flags: runhidden; RunOnceId: "DeleteTask"
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""{#AppName}"""; Flags: runhidden; RunOnceId: "DeleteFirewallRule"

[Code]
// Mise à jour : arrêter SmartCTRL (lancé en administrateur) avant de remplacer ses fichiers
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ResultCode: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im {#AppExe}', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Result := '';
end;
