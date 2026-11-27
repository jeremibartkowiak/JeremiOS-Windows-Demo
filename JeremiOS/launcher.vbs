' W10JeremiOS Launcher - VBScript Version (No Console)

On Error Resume Next

' Check if Python is installed
Function IsPythonInstalled()
    Set wshShell = CreateObject("WScript.Shell")

    ' Try python command
    Set pythonCheck = wshShell.Exec("python --version")
    If pythonCheck.Status = 0 Then
        IsPythonInstalled = "python"
        Exit Function
    End If

    ' Try python3 command
    Set pythonCheck = wshShell.Exec("python3 --version")
    If pythonCheck.Status = 0 Then
        IsPythonInstalled = "python3"
        Exit Function
    End If

    IsPythonInstalled = ""
End Function

' Check if main file exists
Function IsMainFileExists()
    Set fso = CreateObject("Scripting.FileSystemObject")
    IsMainFileExists = fso.FileExists("W10JeremiOS.py")
End Function

' Main execution
Sub Main()
    ' Check Python
    pythonCmd = IsPythonInstalled()
    If pythonCmd = "" Then
        MsgBox "ERROR: Python is not installed or not in PATH!" & vbCrLf & _
               "Please install Python from https://python.org", vbCritical, "JeremiOS Launcher"
        Exit Sub
    End If

    ' Check main file
    If Not IsMainFileExists() Then
        MsgBox "ERROR: W10JeremiOS.py not found!" & vbCrLf & _
               "Make sure this launcher is in the same directory as W10JeremiOS.py", vbCritical, "JeremiOS Launcher"
        Exit Sub
    End If

    ' Launch the application
    Set wshShell = CreateObject("WScript.Shell")
    result = wshShell.Run(pythonCmd & " W10JeremiOS.py", 1, True)

    If result <> 0 Then
        MsgBox "JeremiOS exited with error code: " & result, vbExclamation, "JeremiOS Launcher"
    Else
        MsgBox "JeremiOS has been closed successfully.", vbInformation, "JeremiOS Launcher"
    End If
End Sub

' Run the launcher
Main