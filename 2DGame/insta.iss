[Setup]
AppName=2DRPG
AppVersion=1.0
DefaultDirName={pf}\2DRPG
DefaultGroupName=2DRPG
OutputDir=Output
OutputBaseFilename=2DRPG_Installer
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\main.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\*"; DestDir: "{app}\assets"; Flags: recursesubdirs

[Icons]
Name: "{group}\2DRPG"; Filename: "{app}\main.exe"
Name: "{group}\Uninstall 2DRPG"; Filename: "{uninstallexe}"
