' Avvio Tracegen Editorial Studio — finestra VISIBILE, senza CMD.
' Preferisce venv locale (codice e dati aggiornati); altrimenti portable onedir.
Option Explicit
Dim sh, fso, root, pythonw, mainpy, portableExe
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)

portableExe = root & "\studio\out\portable\TracegenEditorial\TracegenEditorial.exe"
pythonw = root & "\.venv_tracegen\Scripts\pythonw.exe"
mainpy = root & "\studio\main.py"

If fso.FileExists(pythonw) And fso.FileExists(mainpy) Then
  sh.CurrentDirectory = root
  sh.Run """" & pythonw & """ """ & mainpy & """", 1, False
  WScript.Quit 0
End If

If fso.FileExists(portableExe) Then
  sh.CurrentDirectory = fso.GetParentFolderName(portableExe)
  sh.Run """" & portableExe & """", 1, False
  WScript.Quit 0
End If

MsgBox "Ambiente locale assente (.venv_tracegen) e portable non trovato." & vbCrLf & _
  "Esegui studio\packaging\build_portable.ps1 oppure crea la venv.", _
  16, "Tracegen"
WScript.Quit 1
