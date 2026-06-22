Dim fso, dir, pythonw, script
Set fso = CreateObject("Scripting.FileSystemObject")
dir     = fso.GetParentFolderName(WScript.ScriptFullPath)
pythonw = dir & "\.venv\Scripts\pythonw.exe"
script  = dir & "\main.py"

If Not fso.FileExists(pythonw) Then
    MsgBox "Ambiente virtual nao encontrado." & vbCrLf & _
           "Execute instalar.bat primeiro.", vbCritical, "Biblioteca Betel"
    WScript.Quit
End If

' ShellExecute cria processo independente, igual ao Windows Explorer
' Fechar qualquer terminal nao afeta o app
Dim shell
Set shell = CreateObject("Shell.Application")
shell.ShellExecute pythonw, Chr(34) & script & Chr(34), dir, "open", 0
