Unicode true
RequestExecutionLevel user
!addplugindir /x86-unicode "${PLUGIN_DIR}"
!include "MUI2.nsh"
!include "x64.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"
!define APPKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\RustFox"
!define BRAND "..\overlay\browser\branding\unofficial"
Name "RustFox"
OutFile "..\dist\RustFox-0.2.0-win64-setup.exe"
InstallDir "$LOCALAPPDATA\Programs\RustFox"
SetCompressor /SOLID lzma
SetCompressorDictSize 32
SetDatablockOptimize on
ShowInstDetails nevershow
ShowUninstDetails nevershow
VIProductVersion "0.2.0.0"
VIAddVersionKey "ProductName" "RustFox"
VIAddVersionKey "FileDescription" "RustFox Setup"
VIAddVersionKey "FileVersion" "0.2.0"
VIAddVersionKey "CompanyName" "#liquidated"
VIAddVersionKey "LegalCopyright" "RustFox by #liquidated | Mozilla contributors | MPL 2.0"
!define MUI_ICON "${BRAND}\firefox.ico"
!define MUI_UNICON "${BRAND}\firefox.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "${BRAND}\wizWatermark.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_RIGHT
!define MUI_HEADERIMAGE_BITMAP "${BRAND}\wizHeader.bmp"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "RustFox 0.2.0"
!define MUI_WELCOMEPAGE_TEXT "Браузер для Windows x64 от #liquidated.$\r$\n$\r$\nВ этой предварительной версии интерфейс на английском языке. Обновления устанавливаются вручную со страницы релизов GitHub.$\r$\n$\r$\nУстановка для текущего пользователя в $INSTDIR. Для RustFox будет создан отдельный профиль. Ваши данные Firefox останутся на месте."
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION Launch
!define MUI_FINISHPAGE_RUN_TEXT "Открыть RustFox"
!define MUI_FINISHPAGE_LINK "Релизы и исходный код на GitHub"
!define MUI_FINISHPAGE_LINK_LOCATION "https://github.com/Justhateme0/RustFox/releases"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Russian"

Function .onInit
  SetShellVarContext current
  SetRegView 64
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "Нужна 64-разрядная версия Windows." /SD IDOK
    Abort
  ${EndIf}
  StrCpy $INSTDIR "$LOCALAPPDATA\Programs\RustFox"
  IfFileExists "$INSTDIR\*.*" 0 clear
    MessageBox MB_ICONSTOP "Папка $INSTDIR уже используется. Удалите предыдущую сборку через параметры Windows. Профиль сохранится." /SD IDOK
    Abort
  clear:
FunctionEnd

Function Launch
  Exec '"$INSTDIR\firefox.exe" -profile "$APPDATA\RustFox\Profile"'
FunctionEnd

Section "RustFox"
  SetOutPath "$INSTDIR"
  File /r "..\work\payload\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$APPDATA\RustFox\Profile"
  CreateDirectory "$SMPROGRAMS\RustFox"
  CreateShortcut "$SMPROGRAMS\RustFox\RustFox.lnk" "$INSTDIR\firefox.exe" '-profile "$APPDATA\RustFox\Profile"' "$INSTDIR\firefox.exe" 0 SW_SHOWNORMAL "" "RustFox by #liquidated"
  CreateShortcut "$SMPROGRAMS\RustFox\RustFox Private.lnk" "$INSTDIR\firefox.exe" '-profile "$APPDATA\RustFox\Profile" -private-window' "$INSTDIR\private_browsing.exe" 0 SW_SHOWNORMAL "" "RustFox Private"
  IfFileExists "$DESKTOP\RustFox.lnk" skipDesktop
    CreateShortcut "$DESKTOP\RustFox.lnk" "$INSTDIR\firefox.exe" '-profile "$APPDATA\RustFox\Profile"' "$INSTDIR\firefox.exe" 0 SW_SHOWNORMAL "" "RustFox by #liquidated"
  skipDesktop:
  WriteRegStr HKCU "${APPKEY}" "DisplayName" "RustFox"
  WriteRegStr HKCU "${APPKEY}" "DisplayVersion" "0.2.0"
  WriteRegStr HKCU "${APPKEY}" "Publisher" "#liquidated"
  WriteRegStr HKCU "${APPKEY}" "DisplayIcon" "$INSTDIR\firefox.exe,0"
  WriteRegStr HKCU "${APPKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${APPKEY}" "URLInfoAbout" "https://github.com/Justhateme0/RustFox"
  WriteRegStr HKCU "${APPKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${APPKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${APPKEY}" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  WriteRegDWORD HKCU "${APPKEY}" "EstimatedSize" "$0"
SectionEnd

Function un.onInit
  SetShellVarContext current
  SetRegView 64
  ReadRegStr $0 HKCU "${APPKEY}" "InstallLocation"
  ${If} $0 != "$INSTDIR"
  ${OrIf} $INSTDIR != "$LOCALAPPDATA\Programs\RustFox"
    Abort
  ${EndIf}
FunctionEnd

Section "Uninstall"
  ClearErrors
  Delete "$INSTDIR\firefox.exe"
  IfErrors locked
  !include "..\work\remove-files.nsh"
  ClearErrors
  ShellLink::GetShortCutTarget "$DESKTOP\RustFox.lnk"
  Pop $0
  StrCmp $0 "$INSTDIR\firefox.exe" 0 +2
    Delete "$DESKTOP\RustFox.lnk"
  Delete "$SMPROGRAMS\RustFox\RustFox.lnk"
  Delete "$SMPROGRAMS\RustFox\RustFox Private.lnk"
  ShellLink::GetShortCutTarget "$SMPROGRAMS\RustFox Private Browsing.lnk"
  Pop $0
  StrCmp $0 "$INSTDIR\private_browsing.exe" 0 +2
    Delete "$SMPROGRAMS\RustFox Private Browsing.lnk"
  RMDir "$SMPROGRAMS\RustFox"
  DeleteRegKey HKCU "${APPKEY}"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Goto done
  locked:
    MessageBox MB_ICONSTOP "Закройте RustFox и повторите удаление." /SD IDOK
    SetErrorLevel 1
    Abort
  done:
SectionEnd
