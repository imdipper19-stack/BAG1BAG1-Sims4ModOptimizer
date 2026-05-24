#ifndef MyAppName
  #define MyAppName "Sims 4 Mod Optimizer"
#endif
#ifndef MyAppVersion
  #define MyAppVersion "0.1.1"
#endif
#ifndef MyAppPublisher
  #define MyAppPublisher "BAG1BAG1"
#endif
#ifndef MyAppURL
  #define MyAppURL "https://github.com/imdipper19-stack/BAG1BAG1-Sims4ModOptimizer"
#endif
#ifndef MyAppSupportURL
  #define MyAppSupportURL "https://t.me/BAG1BAG1"
#endif
#ifndef MyAppUpdatesURL
  #define MyAppUpdatesURL "https://github.com/imdipper19-stack/BAG1BAG1-Sims4ModOptimizer/releases"
#endif
#ifndef MyAppExeName
  #define MyAppExeName "Sims 4 Mod Optimizer.exe"
#endif

[Setup]
AppId={{3B6E0DC3-9B11-45E1-9B2E-18C08F8E4E3B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppSupportURL}
AppUpdatesURL={#MyAppUpdatesURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=..\dist\installer
OutputBaseFilename=Sims4ModOptimizerSetup
SetupIconFile=..\s4mo\assets\icon.ico
WizardImageFile=..\s4mo\assets\installer_wizard.bmp
WizardSmallImageFile=..\s4mo\assets\installer_banner.bmp
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
UninstallDisplayIcon={app}\{#MyAppExeName}
VersionInfoVersion={#MyAppVersion}
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} Setup
VersionInfoProductName={#MyAppName}

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Удалить {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Запустить {#MyAppName}"; Flags: nowait postinstall skipifsilent
