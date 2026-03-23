; GHOST IMPERIUM v1.0 Installer
; NSIS Script

!include "MUI2.nsh"
!include "FileFunc.nsh"

; Основная информация
Name "GHOST IMPERIUM v1.0"
OutFile "GHOST_IMPERIUM_Installer.exe"
InstallDir "$PROGRAMFILES\GHOST IMPERIUM"
InstallDirRegKey HKLM "Software\GHOST IMPERIUM" ""
RequestExecutionLevel admin

; Настройки
!define MUI_ABORTWARNING
!define MUI_ICON "gui\icon.ico"
!define MUI_UNICON "gui\icon.ico"
!define MUI_WELCOMEPAGE_TITLE "Добро пожаловать в GHOST IMPERIUM v1.0"
!define MUI_WELCOMEPAGE_TEXT "Этот мастер установит GHOST IMPERIUM v1.0 на ваш компьютер.$\r$\n$\r$\nЭто профессиональная система для арбитража ставок.$\r$\n$\r$\n$_CLICK"

; Страницы
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; Язык
!insertmacro MUI_LANGUAGE "Russian"

; Секция установки
Section "GHOST IMPERIUM (обязательно)" Sec01
    SetOutPath "$INSTDIR"
    
    ; Копирование файлов
    File /r "backend\*.*"
    File /r "gui\*.*"
    File /r "data\*.*"
    File "desktop_app.py"
    File "run_full_system.py"
    File "requirements.txt"
    File "README.md"
    File "LICENSE.txt"
    
    ; Создание ярлыков
    CreateDirectory "$SMPROGRAMS\GHOST IMPERIUM"
    CreateShortCut "$SMPROGRAMS\GHOST IMPERIUM\GHOST IMPERIUM.lnk" "$INSTDIR\python.exe" "$INSTDIR\desktop_app.py" "$INSTDIR\gui\icon.ico"
    CreateShortCut "$SMPROGRAMS\GHOST IMPERIUM\Запустить систему.lnk" "$INSTDIR\python.exe" "$INSTDIR\run_full_system.py" "$INSTDIR\gui\icon.ico"
    CreateShortCut "$DESKTOP\GHOST IMPERIUM.lnk" "$INSTDIR\python.exe" "$INSTDIR\desktop_app.py" "$INSTDIR\gui\icon.ico"
    
    ; Добавление в реестр
    WriteRegStr HKLM "Software\GHOST IMPERIUM" "" $INSTDIR
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST IMPERIUM" "DisplayName" "GHOST IMPERIUM v1.0"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST IMPERIUM" "UninstallString" "$INSTDIR\uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST IMPERIUM" "DisplayIcon" "$INSTDIR\gui\icon.ico"
    
    ; Запись информации об uninstall
    WriteUninstaller "$INSTDIR\uninstall.exe"
    
    ; Установка Python (если не установлен)
    MessageBox MB_YESNO "Python уже установлен?${_LINE_BREAK}Нажмите 'Да' если Python установлен, или 'Нет' для установки." IDYES SkipPython
        ; Здесь можно добавить установку Python
        ; File "python-3.10.exe"
        ; ExecWait '"$INSTDIR\python-3.10.exe" /quiet'
    SkipPython:
    
    ; Установка зависимостей
    MessageBox MB_YESNO "Установить зависимости?${_LINE_BREAK}Требуется подключение к интернету." IDYES InstallDeps
        Goto DoneDeps
    InstallDeps:
        DetailPrint "Установка зависимостей..."
        ExecWait '"$INSTDIR\python.exe" -m pip install -r "$INSTDIR\requirements.txt"'
    DoneDeps:
    
SectionEnd

; Секция ярлыков
Section "Создать ярлык на рабочем столе" SecDesktop
    CreateShortCut "$DESKTOP\GHOST IMPERIUM.lnk" "$INSTDIR\python.exe" "$INSTDIR\desktop_app.py" "$INSTDIR\gui\icon.ico"
SectionEnd

; Секция автозапуска
Section "Добавить в автозагрузку" SecStartup
    CreateShortCut "$SMSTARTUP\GHOST IMPERIUM.lnk" "$INSTDIR\python.exe" "$INSTDIR\desktop_app.py" "$INSTDIR\gui\icon.ico"
SectionEnd

; Uninstall
Section "Uninstall"
    ; Удаление файлов
    RMDir /r "$INSTDIR"
    
    ; Удаление ярлыков
    Delete "$SMPROGRAMS\GHOST IMPERIUM\GHOST IMPERIUM.lnk"
    Delete "$SMPROGRAMS\GHOST IMPERIUM\Запустить систему.lnk"
    Delete "$DESKTOP\GHOST IMPERIUM.lnk"
    Delete "$SMSTARTUP\GHOST IMPERIUM.lnk"
    RMDir "$SMPROGRAMS\GHOST IMPERIUM"
    
    ; Удаление из реестра
    DeleteRegKey HKLM "Software\GHOST IMPERIUM"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\GHOST IMPERIUM"
SectionEnd

; Функции
Function .onInit
    ; Проверка прав администратора
    UserInfo::GetAccountType
    pop $0
    StrCmp $0 "admin" +2
        MessageBox MB_ICONSTOP "Требуются права администратора!"
        Abort
FunctionEnd

Function .onInstSuccess
    MessageBox MB_ICONINFORMATION "Установка завершена!$\r$\n$\r$\nЗапустить GHOST IMPERIUM?" IDNO NoLaunch
        Exec '"$INSTDIR\python.exe" "$INSTDIR\desktop_app.py"'
    NoLaunch:
FunctionEnd
