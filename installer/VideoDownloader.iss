; VideoDownloader_Setup.iss

[Setup]
AppId=VideoDownloader
AppName=VANO
AppVersion=1.4.0
AppPublisher=VANO

DefaultDirName={autopf}\VideoDownloader
DefaultGroupName=VideoDownloader
DisableProgramGroupPage=yes

ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

OutputDir=..\dist-installer
OutputBaseFilename=VideoDownloader_Setup

SetupIconFile=icon.ico
UninstallDisplayIcon={app}\vano-app-icon.ico
ChangesAssociations=yes

Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[Files]
Source: "..\dist\VideoDownloader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\brand\vano-app-icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\VANO"; Filename: "{app}\VideoDownloader.exe"; IconFilename: "{app}\vano-app-icon.ico"; AppUserModelID: "VANO.VideoDownloader.Desktop"
Name: "{group}\{cm:UninstallProgram,VANO}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\VANO"; Filename: "{app}\VideoDownloader.exe"; Tasks: desktopicon; IconFilename: "{app}\vano-app-icon.ico"; AppUserModelID: "VANO.VideoDownloader.Desktop"

[Run]
Filename: "{app}\VideoDownloader.exe"; Description: "Executar VANO"; Flags: nowait postinstall skipifsilent
