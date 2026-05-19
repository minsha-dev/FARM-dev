# ============================================================
#  F.A.R.M.  -  File-Analyzing & Roadmap Maker
#  STEP 1    :  File Scan & JSON Output
#  Version   :  5.0 (PowerShell)
#
#  [Target Extensions]
#    .docx / .xlsx / .pdf / .txt
#
#  [Safety]
#    - Read-only. No modification, move, or deletion of originals.
#    - Auto-backup if output file already exists.
#    - Script itself and output JSON are excluded from scan.
# ============================================================

chcp 65001 | Out-Null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding  = [System.Text.Encoding]::UTF8

# ── Settings
$ROOT_DIR        = $PSScriptRoot
$OUTPUT_NAME     = "FARM_scan_result.json"
$OUTPUT_FILE     = Join-Path $ROOT_DIR $OUTPUT_NAME
$SELF_NAME       = Split-Path $MyInvocation.MyCommand.Path -Leaf
$BACKUP_PREFIX   = "FARM_scan_result_backup"
$SCAN_DT         = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$TARGET_EXT      = @(".docx", ".xlsx", ".pdf", ".txt")

Write-Host ""
Write-Host "  ================================================"
Write-Host "    F.A.R.M.  Step 1  -  File Scan"
Write-Host "  ================================================"
Write-Host "   Root Path  : $ROOT_DIR"
Write-Host "   Output     : $OUTPUT_FILE"
Write-Host "   Started At : $SCAN_DT"
Write-Host "   Target Ext : $($TARGET_EXT -join ', ')"
Write-Host "  ------------------------------------------------"
Write-Host ""

# ── Backup existing output file
if (Test-Path $OUTPUT_FILE) {
    $TS          = Get-Date -Format "yyyyMMdd_HHmmss"
    $BACKUP_FILE = Join-Path $ROOT_DIR ($BACKUP_PREFIX + "_" + $TS + ".json")
    Copy-Item $OUTPUT_FILE $BACKUP_FILE
    Write-Host "  [BACKUP] Existing output backed up."
    Write-Host "           > $BACKUP_FILE"
    Write-Host ""
}

# ── Scan files
Write-Host "  [SCAN] Starting recursive file scan..."
Write-Host ""

$counter   = 0
$skipped   = 0
$jsonItems = [System.Collections.Generic.List[string]]::new()
$allFiles  = Get-ChildItem -Path $ROOT_DIR -Recurse -File -ErrorAction SilentlyContinue

foreach ($file in $allFiles) {

    # Exclude output / script / backup files
    if ($file.Name -eq $OUTPUT_NAME)                   { continue }
    if ($file.Name -eq $SELF_NAME)                     { continue }
    if ($file.Name -like ($BACKUP_PREFIX + "*"))       { continue }

    # Filter by target extension
    if ($TARGET_EXT -notcontains $file.Extension.ToLower()) {
        $skipped++
        continue
    }

    $counter++

    $relDir = $file.DirectoryName.Replace($ROOT_DIR, "").TrimStart("\").Replace("\", "/")
    if ($relDir -ne "") { $relDir = $relDir + "/" }

    $fullPath   = $file.FullName.Replace("\", "/")
    $modifiedDT = $file.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
    $fileSize   = $file.Length
    $fileExt    = $file.Extension.ToLower()

    # Escape JSON special characters
    $safeName     = $file.Name.Replace('\', '\\').Replace('"', '\"')
    $safeBase     = $file.BaseName.Replace('\', '\\').Replace('"', '\"')
    $safeRelDir   = $relDir.Replace('\', '\\').Replace('"', '\"')
    $safeFullPath = $fullPath.Replace('\', '\\').Replace('"', '\"')
    $safeExt      = $fileExt.Replace('\', '\\').Replace('"', '\"')

    $lines  = "    {" + "`n"
    $lines += "      " + '"id": '                 + $counter      + "," + "`n"
    $lines += "      " + '"file_name": "'         + $safeName     + '",' + "`n"
    $lines += "      " + '"name_only": "'         + $safeBase     + '",' + "`n"
    $lines += "      " + '"extension": "'         + $safeExt      + '",' + "`n"
    $lines += "      " + '"relative_dir": "'      + $safeRelDir   + '",' + "`n"
    $lines += "      " + '"full_path": "'         + $safeFullPath + '",' + "`n"
    $lines += "      " + '"size_bytes": '         + $fileSize     + "," + "`n"
    $lines += "      " + '"modified_datetime": "' + $modifiedDT   + '"'  + "`n"
    $lines += "    }"

    $jsonItems.Add($lines)

    if ($counter % 50 -eq 0) {
        Write-Host "  [SCAN] $counter files scanned so far..."
    }
}

# ── Build JSON
$ROOT_DIR_FWD = $ROOT_DIR.Replace("\", "/")
$filesJoined  = [string]::Join("," + "`n", $jsonItems)

$sb = [System.Text.StringBuilder]::new()
[void]$sb.AppendLine("{")
[void]$sb.AppendLine('  "scan_info": {')
[void]$sb.AppendLine('    "scan_datetime": "' + $SCAN_DT + '",')
[void]$sb.AppendLine('    "root_path": "' + $ROOT_DIR_FWD + '",')
[void]$sb.AppendLine('    "target_extensions": [".docx", ".xlsx", ".pdf", ".txt"],')
[void]$sb.AppendLine('    "encoding": "UTF-8"')
[void]$sb.AppendLine("  },")
[void]$sb.AppendLine('  "files": [')
[void]$sb.AppendLine($filesJoined)
[void]$sb.AppendLine("  ],")
[void]$sb.AppendLine('  "total_count": ' + $counter + ',')
[void]$sb.AppendLine('  "skipped_count": ' + $skipped)
[void]$sb.Append("}")

$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
[System.IO.File]::WriteAllText($OUTPUT_FILE, $sb.ToString(), $utf8NoBom)

# ── Done
Write-Host ""
Write-Host "  ================================================"
Write-Host "    Scan Complete!"
Write-Host "  ================================================"
Write-Host "   Scanned : $counter files"
Write-Host "   Skipped : $skipped files (extension not matched)"
Write-Host "   Output  : $OUTPUT_FILE"
Write-Host ""
Write-Host "  * No original files were modified."
Write-Host "  ================================================"
Write-Host ""
Read-Host "  Press Enter to exit"
