' 双击本文件启动《赵云与阿斗》本地服务：全程无任何窗口。
' 实际工作由同目录的 重启游戏.bat 完成，这里只是把它的窗口藏起来。
Option Explicit
Dim sh, fso, here, bat
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
here = fso.GetParentFolderName(WScript.ScriptFullName)
bat = here & "\重启游戏.bat"
If Not fso.FileExists(bat) Then
    MsgBox "没找到 重启游戏.bat。请把它和本文件放在同一个文件夹里。", 48, "赵云与阿斗 - 重启游戏"
    WScript.Quit 1
End If
sh.Run "cmd /c """ & bat & """ --silent", 0, False
