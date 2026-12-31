#ifndef MyAppVersion
  #define MyAppVersion "1.0.3"
#endif
#define MyAppName "Ship War"
#define MyAppExeName "Ship War.exe"

[Setup]
AppId={{C8D09B4F-79FF-4BFE-93B0-21247F8A34B1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=TLC Software
AppPublisherURL=https://tlc-software.netlify.app/
AppSupportURL=https://github.com/tiago-lcustodio/Ship-War
DefaultDirName={localappdata}\Programs\Ship War
DefaultGroupName=Ship War
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist-installer
OutputBaseFilename=Ship-War-Setup-{#MyAppVersion}-x64
SetupIconFile=..\build\ship-war.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked

[Files]
Source: "..\dist\Ship War\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Ship War"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Ship War"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,Ship War}"; Flags: nowait postinstall skipifsilent
