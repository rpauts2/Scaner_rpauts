
!include "MUI2.nsh"

Name "GHOST IMPERIUM PRO"
OutFile "GHOST_IMPERIUM_PRO_Installer.exe"
InstallDir "$PROGRAMFILES\GHOST_IMPERIUM"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "Russian"

Section "Install"
    SetOutPath "$INSTDIR"
    
    # Копируем файлы
    File /r "dist\GHOST_IMPERIUM_PRO\*.*"
    
    # Создаем ярлыки
    CreateDirectory "$SMPROGRAMS\GHOST IMPERIUM"
    CreateShortCut "$SMPROGRAMS\GHOST IMPERIUM\GHOST IMPERIUM PRO.lnk" "$INSTDIR\GHOST_IMPERIUM_PRO.exe"
    CreateShortCut "$DESKTOP\GHOST IMPERIUM PRO.lnk" "$INSTDIR\GHOST_IMPERIUM_PRO.exe"
    
    # Записываем в реестр
    WriteRegStr HKLM "Software\GHOST_IMPERIUM" "Install_Dir" "$INSTDIR"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST_IMPERIUM" "DisplayName" "GHOST IMPERIUM PRO"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST_IMPERIUM" "UninstallString" '"$INSTDIR\uninstall.exe"'
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST_IMPERIUM" "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST_IMPERIUM" "NoRepair" 1
    
    # Создаем uninstaller
    WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd

Section "Uninstall"
    # Удаляем файлы
    RMDir /r "$INSTDIR"
    
    # Удаляем ярлыки
    RMDir /r "$SMPROGRAMS\GHOST IMPERIUM"
    Delete "$DESKTOP\GHOST IMPERIUM PRO.lnk"
    
    # Удаляем из реестра
    DeleteRegKey HKLM "Software\GHOST_IMPERIUM"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST_IMPERIUM"
SectionEnd
