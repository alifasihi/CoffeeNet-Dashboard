Unicode True
Name "CoffeeNet Pro"
OutFile "Installer\CoffeeNet_Setup.exe"
InstallDir "$PROGRAMFILES\CoffeeNet Pro"
InstallDirRegKey HKLM "Software\CoffeeNet Pro" ""
RequestExecutionLevel admin
SetCompressor /SOLID lzma

!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "LogicLib.nsh"

!define MUI_ABORTWARNING
!define MUI_ICON "${NSISDIR}\Contrib\Graphics\Icons\modern-install.ico"
!define MUI_UNICON "${NSISDIR}\Contrib\Graphics\Icons\modern-uninstall.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\CoffeeNet.exe"
!define MUI_FINISHPAGE_RUN_TEXT "اجرای CoffeeNet Pro"

!define PRODUCT_NAME "CoffeeNet Pro"
!define PRODUCT_VERSION "2.0.0"
!define PRODUCT_PUBLISHER "CoffeeNet Team"
!define PRODUCT_WEB_SITE "https://coffeenet.com"

; صفحات نصب
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; صفحات حذف
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

; زبان‌ها
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "Farsi"

; تنظیمات نسخه
VIProductVersion "2.0.0.0"
VIAddVersionKey "ProductName" "CoffeeNet Pro"
VIAddVersionKey "FileVersion" "2.0.0.0"
VIAddVersionKey "ProductVersion" "2.0.0.0"
VIAddVersionKey "FileDescription" "سیستم مدیریت حرفه‌ای کافی‌نت و خدمات کامپیوتری"
VIAddVersionKey "LegalCopyright" "CoffeeNet Team"
VIAddVersionKey "CompanyName" "CoffeeNet Team"

; ============================================
; بخش نصب
; ============================================
Section "نصب CoffeeNet Pro" SecMain
    SetOutPath "$INSTDIR"

    ; کپی فایل اجرایی - استفاده از مسیر dist
    File "dist\CoffeeNet.exe"

    ; ایجاد پوشه داده
    CreateDirectory "$APPDATA\CoffeeNet Pro"
    CreateDirectory "$APPDATA\CoffeeNet Pro\Data"
    CreateDirectory "$APPDATA\CoffeeNet Pro\Logs"
    CreateDirectory "$APPDATA\CoffeeNet Pro\Backups"
    CreateDirectory "$APPDATA\CoffeeNet Pro\Reports"

    ; ایجاد فایل تنظیمات
    FileOpen $0 "$APPDATA\CoffeeNet Pro\config.ini" w
    FileWrite $0 "[Database]$\r$\n"
    FileWrite $0 "Path=$APPDATA\CoffeeNet Pro\Data\coffee_net_pro.db$\r$\n"
    FileWrite $0 "[Settings]$\r$\n"
    FileWrite $0 "Theme=dark$\r$\n"
    FileWrite $0 "Language=fa$\r$\n"
    FileWrite $0 "AutoBackup=true$\r$\n"
    FileWrite $0 "BackupInterval=30$\r$\n"
    FileClose $0

    ; ثبت در رجیستری
    WriteRegStr HKLM "Software\CoffeeNet Pro" "" $INSTDIR
    WriteRegStr HKLM "Software\CoffeeNet Pro" "Install_Dir" $INSTDIR
    WriteRegStr HKLM "Software\CoffeeNet Pro" "Data_Dir" "$APPDATA\CoffeeNet Pro"
    WriteRegStr HKLM "Software\CoffeeNet Pro" "Version" "${PRODUCT_VERSION}"

    ; ایجاد آنیستالر
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "DisplayName" "CoffeeNet Pro"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "UninstallString" '"$INSTDIR\Uninstall.exe"'
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "DisplayIcon" "$INSTDIR\CoffeeNet.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "Publisher" "${PRODUCT_PUBLISHER}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "URLInfoAbout" "${PRODUCT_WEB_SITE}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "DisplayVersion" "${PRODUCT_VERSION}"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "NoRepair" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "EstimatedSize" 50000

    ; ایجاد میانبر منوی استارت
    CreateDirectory "$SMPROGRAMS\CoffeeNet Pro"
    CreateShortcut "$SMPROGRAMS\CoffeeNet Pro\CoffeeNet Pro.lnk" "$INSTDIR\CoffeeNet.exe" "" "$INSTDIR\CoffeeNet.exe" 0
    CreateShortcut "$SMPROGRAMS\CoffeeNet Pro\Uninstall.lnk" "$INSTDIR\Uninstall.exe" "" "$INSTDIR\Uninstall.exe" 0

    ; ایجاد میانبر دسکتاپ
    CreateShortcut "$DESKTOP\CoffeeNet Pro.lnk" "$INSTDIR\CoffeeNet.exe" "" "$INSTDIR\CoffeeNet.exe" 0

    ; ایجاد میانبر در Quick Launch
    CreateShortcut "$QUICKLAUNCH\CoffeeNet Pro.lnk" "$INSTDIR\CoffeeNet.exe" "" "$INSTDIR\CoffeeNet.exe" 0

SectionEnd

; ============================================
; بخش حذف
; ============================================
Section "Uninstall"
    ; حذف فایل‌های برنامه
    RMDir /r "$INSTDIR"

    ; حذف میانبرها
    Delete "$DESKTOP\CoffeeNet Pro.lnk"
    Delete "$QUICKLAUNCH\CoffeeNet Pro.lnk"
    RMDir /r "$SMPROGRAMS\CoffeeNet Pro"

    ; حذف داده‌ها (با تأیید کاربر)
    MessageBox MB_YESNO|MB_ICONQUESTION "آیا می‌خواهید داده‌های برنامه (مشتریان، تراکنش‌ها و...) را نیز حذف کنید؟" IDNO NoDeleteData
        RMDir /r "$APPDATA\CoffeeNet Pro"
        Goto DoneDelete
    NoDeleteData:
        MessageBox MB_OK|MB_ICONINFORMATION "داده‌های برنامه در $APPDATA\CoffeeNet Pro حفظ شدند."
    DoneDelete:

    ; حذف کلیدهای رجیستری
    DeleteRegKey HKLM "Software\CoffeeNet Pro"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro"

SectionEnd

; ============================================
; توابع
; ============================================

!insertmacro MUI_RESERVEFILE_LANGDLL

Function .onInit
    !insertmacro MUI_LANGDLL_DISPLAY

    ; بررسی وجود نسخه قبلی
    ReadRegStr $0 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CoffeeNet Pro" "DisplayVersion"
    ${If} $0 != ""
        MessageBox MB_YESNO|MB_ICONQUESTION "نسخه قبلی CoffeeNet Pro (نسخه $0) روی سیستم شما نصب شده است.$\n$\nآیا می‌خواهید آن را حذف و نسخه جدید را نصب کنید؟" IDYES DoUninstall
        Abort
    ${EndIf}
    Goto Done
DoUninstall:
    ExecWait '"$INSTDIR\Uninstall.exe" /S _?=$INSTDIR'
Done:
FunctionEnd

Function .onInstSuccess
    MessageBox MB_OK|MB_ICONINFORMATION "نصب با موفقیت انجام شد!$\n$\nCoffeeNet Pro در منوی استارت و دسکتاپ شما قرار گرفت.$\n$\nبرای شروع برنامه، روی آیکون کلیک کنید."
FunctionEnd

Function un.onInit
    !insertmacro MUI_UNGETLANGUAGE
FunctionEnd
