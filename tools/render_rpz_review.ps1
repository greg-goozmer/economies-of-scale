param([string]$InputDocx,[string]$OutputPdf)
$ErrorActionPreference='Stop'
$word=$null;$doc=$null
try {
 $word=New-Object -ComObject Word.Application
 $word.Visible=$false;$word.DisplayAlerts=0
 $doc=$word.Documents.Open($InputDocx,$false,$false)
 foreach($index in @(-20,-21)) {
  try { $s=$doc.Styles.Item($index);$s.Font.Name='Times New Roman';$s.Font.Size=14;$s.Font.Color=0;$s.ParagraphFormat.LineSpacingRule=1;$s.ParagraphFormat.SpaceAfter=0 } catch {}
 }
 $doc.Fields.Update() | Out-Null
 foreach($toc in $doc.TablesOfContents) { $toc.Update() }
 $doc.Repaginate()
 foreach($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
 $doc.Save()
 $doc.ExportAsFixedFormat($OutputPdf,17)
 Write-Output $OutputPdf
} finally {
 if($null -ne $doc){$doc.Close(0)}
 if($null -ne $word){$word.Quit()}
}
