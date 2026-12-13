' مشغّل بدون أي نافذة: بيبدأ الـbat مخفي تماماً.
' باسام شاف نافذة سودا تفتح وتقفل قبل اللعبة، وده مش مقبول في لعبة بالصوت.
Option Explicit
Dim sh, args, target
Set sh = CreateObject("WScript.Shell")
If WScript.Arguments.Count = 0 Then
  WScript.Quit 0
End If
target = WScript.Arguments(0)
sh.Run "cmd /c """ & target & """ hidden", 0, False
