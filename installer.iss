#define MyAppName "Stream2Heart"
#define MyAppProductName "Stream2Heart Live Translator"
#define MyAppVersion "1.1.21"
#define MyAppPublisher "finedesignz"
#define MyAppURL "https://github.com/finedesignz/avorythm"

[Setup]
AppId={{94B1C6EA-3971-4040-A056-BD631F49FA39}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
LicenseFile=LICENSE
InfoBeforeFile=PRIVACY.md
DefaultDirName={localappdata}\Programs\finedesignz\Stream2Heart
DefaultGroupName=Stream2Heart
UsePreviousAppDir=no
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Stream2Heart-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile=extension\icons\Stream2Heart.ico
UninstallDisplayIcon={app}\Stream2Heart.exe
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
VersionInfoCompany={#MyAppPublisher}
VersionInfoCopyright=Copyright (c) 2026 Mohammad Saleh Mahdinejad and contributors
VersionInfoDescription=Stream2Heart multilingual live translation installer
VersionInfoProductName={#MyAppProductName}
VersionInfoProductVersion={#MyAppVersion}
VersionInfoVersion={#MyAppVersion}.0

[Files]
Source: "dist\Stream2Heart\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
Type: filesandordirs; Name: "{localappdata}\Programs\Voxilyra"
Type: filesandordirs; Name: "{localappdata}\Programs\LingoDub"
Type: filesandordirs; Name: "{localappdata}\Programs\Dubira"
Type: filesandordirs; Name: "{localappdata}\Programs\Lingora"
Type: filesandordirs; Name: "{localappdata}\Programs\Stream2Heart"

[Icons]
Name: "{group}\Stream2Heart"; Filename: "{app}\Stream2Heart.exe"
Name: "{autodesktop}\Stream2Heart"; Filename: "{app}\Stream2Heart.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: checkedonce

[Run]
Filename: "{app}\Stream2Heart.exe"; Description: "Launch Stream2Heart"; Flags: nowait postinstall skipifsilent
