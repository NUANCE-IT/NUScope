; Inno Setup script for the NUScope Studio Windows installer.
; Built by .github/workflows/app.yml after PyInstaller has produced build\dist\NUScope Studio\.
;   iscc /DAppVersion=0.7.0 packaging\windows\installer.iss
; Installs per user by default (no administrator rights needed); an administrator can choose all users.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
; Never change AppId: Windows uses it to recognise an older NUScope Studio and upgrade it in place.
AppId={{10532FE3-C753-4BC3-B367-DD282AFE04BC}
AppName=NUScope Studio
AppVersion={#AppVersion}
AppPublisher=NUANCE Center, Northwestern University
AppPublisherURL=https://github.com/NUANCE-IT/NUScope
AppCopyright=Roberto dos Reis, NUANCE Center, Northwestern University
DefaultDirName={autopf}\NUScope Studio
DefaultGroupName=NUScope Studio
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\build\installer
OutputBaseFilename=NUScope-Studio-{#AppVersion}-windows-x64-setup
SetupIconFile=..\icons\nuscope-studio.ico
UninstallDisplayIcon={app}\NUScope Studio.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
LicenseFile=..\..\LICENSE

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "..\..\build\dist\NUScope Studio\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\NUScope Studio"; Filename: "{app}\NUScope Studio.exe"
Name: "{group}\Uninstall NUScope Studio"; Filename: "{uninstallexe}"
Name: "{autodesktop}\NUScope Studio"; Filename: "{app}\NUScope Studio.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\NUScope Studio.exe"; Description: "Open NUScope Studio"; Flags: nowait postinstall skipifsilent
