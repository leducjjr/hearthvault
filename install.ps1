# SPDX-License-Identifier: MIT  (see LICENSE)
<#
  Installs, updates or removes Hearthvault for the current Windows user.

  Install or update (paste into PowerShell, no admin needed):
      irm https://raw.githubusercontent.com/leducjjr/hearthvault/main/install.ps1 | iex

  It installs Python if needed (with winget), checks for Ollama, downloads the program into a
  folder you choose and adds Start-menu and desktop shortcuts. Running it again updates the
  program. It never changes or deletes your chats (they are in the data folder).

  To remove it: run the same command and answer U at the first question.
#>

# 'Continue': in Windows PowerShell 5.1, a native program writing to stderr would otherwise stop the script.
$ErrorActionPreference = 'Continue'
$Repo    = 'leducjjr/hearthvault'
$Raw     = "https://raw.githubusercontent.com/$Repo/main"
$Files   = @('hearthvault.py', 'hearthvault.bat', 'logo.ico', 'LICENSE',
             'web/index.html', 'web/app.js', 'web/style.css', 'web/logo.svg',
             'README.md', 'CHANGELOG.md', 'docs/ROADMAP.md')   # the documents are read by Ask Hearthvault
$AppName = 'Hearthvault'
# Before 0.6.0 the program was called Local AI Chat. Its install is moved across (see Move-OldInstall).
$OldName  = 'Local AI Chat'
$OldFiles = @('local_ai_chat.py', 'local_ai_chat.bat', 'logo.ico', 'LICENSE',
              'web/index.html', 'web/app.js', 'web/style.css', 'web/logo.svg',
             'README.md', 'CHANGELOG.md', 'docs/ROADMAP.md')   # the documents are read by Ask Hearthvault

function Say($text, $color = 'Gray') { Write-Host $text -ForegroundColor $color }
function Step($text) { Write-Host ''; Write-Host "== $text" -ForegroundColor Cyan }
function Ask($question, $default = 'y') {
    $hint = if ($default -eq 'y') { '[Y/n]' } else { '[y/N]' }
    $a = Read-Host "$question $hint"
    if (-not $a) { $a = $default }
    return ($a.Trim().ToLower().StartsWith('y'))
}
function ShellFolder($name) {
    # Real locations of Documents, Desktop and Start Menu (they may be redirected to OneDrive).
    (Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders').$name
}

function PyArgs($p) { if ($p -like '*\py.exe') { return @('-3') } else { return @() } }   # the py launcher wants -3

function Find-Python {
    # Returns the path of a Python launcher or interpreter that is 3.10 or newer, or $null.
    # (3.10+ because private web search, SearXNG, needs it.)
    $candidates = @()
    foreach ($n in 'py', 'python') {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        if ($c) { $candidates += $c.Source }
    }
    $candidates += "$env:LOCALAPPDATA\Programs\Python\Launcher\py.exe", "$env:WINDIR\py.exe"
    foreach ($p in $candidates) {
        if (-not $p -or -not (Test-Path $p) -or $p -like '*WindowsApps*') { continue }   # skip the Store stub
        $v = & $p @(PyArgs $p) -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
        if ($v -match '^(\d+)\.(\d+)') {
            if ([int]$Matches[1] -gt 3 -or ([int]$Matches[1] -eq 3 -and [int]$Matches[2] -ge 10)) { return $p }
        }
    }
    return $null
}

function New-AppShortcut($path, $target, $workdir, $icon) {
    try {
        $shell = New-Object -ComObject WScript.Shell
        $lnk = $shell.CreateShortcut($path)
        $lnk.TargetPath = $target
        $lnk.WorkingDirectory = $workdir
        $lnk.WindowStyle = 7          # start the small console window minimized
        if ($icon) { $lnk.IconLocation = "$icon,0" }
        $lnk.Description = 'Private chat with your self-hosted AI'
        $lnk.Save()
        return $true
    } catch {
        return $false
    }
}

function Add-Shortcuts($folder) {
    $menu = Join-Path (ShellFolder 'Programs') $AppName
    $desk = ShellFolder 'Desktop'
    New-Item -ItemType Directory -Force -Path $menu | Out-Null
    $bat = Join-Path $folder 'hearthvault.bat'
    $ico = Join-Path $folder 'logo.ico'
    $ok = $true
    foreach ($where in $menu, $desk) {
        $ok = (New-AppShortcut (Join-Path $where "$AppName.lnk") $bat $folder $ico) -and $ok
    }
    if ($ok) {
        Say "Added '$AppName' to the Start menu and the desktop." Green
    } else {
        Say "Couldn't create shortcuts here. To start it, double-click hearthvault.bat in $folder." Yellow
    }
}

function Stop-RunningCopy {
    # Stops a running Hearthvault so the update takes effect. Returns 'stopped', 'none' or 'manual'.
    foreach ($port in 8765..8774) {
        try {
            $ping = Invoke-RestMethod -Uri "http://127.0.0.1:$port/api/ping" -TimeoutSec 2
        } catch { continue }
        if (@('hearthvault', 'local-ai-chat') -notcontains $ping.app) { continue }
        try {
            Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:$port/api/shutdown" -ContentType 'application/json' -Body '{}' -TimeoutSec 5 | Out-Null
            Start-Sleep -Seconds 2
            return 'stopped'
        } catch {
            return 'manual'     # an older version without the stop command
        }
    }
    return 'none'
}

function Find-OldInstall {
    # Where Local AI Chat (the old name) is installed, from its shortcut or the default folder; or $null.
    $places = @((Join-Path (Join-Path (ShellFolder 'Programs') $OldName) "$OldName.lnk"),
                (Join-Path (ShellFolder 'Desktop') "$OldName.lnk"))
    foreach ($lnk in $places) {
        if (-not (Test-Path $lnk)) { continue }
        try {
            $wd = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk).WorkingDirectory
            if ($wd -and (Test-Path (Join-Path $wd 'local_ai_chat.py'))) { return $wd }
        } catch { }
    }
    $default = Join-Path $env:LOCALAPPDATA "Programs\$OldName"
    if (Test-Path (Join-Path $default 'local_ai_chat.py')) { return $default }
    return $null
}

function Remove-OldShortcuts {
    $menu = Join-Path (ShellFolder 'Programs') $OldName
    if (Test-Path $menu) { Remove-Item -Recurse -Force $menu }
    $lnk = Join-Path (ShellFolder 'Desktop') "$OldName.lnk"
    if (Test-Path $lnk) { Remove-Item -Force $lnk }
}

function Move-OldInstall($old, $new) {
    # Moves the chats (data folder) from the Local AI Chat folder to the Hearthvault folder and removes
    # the old program files and shortcuts. Returns $false if the chats could not be moved.
    Step "Moving your chats from $OldName"
    $oldData = Join-Path $old 'data'
    $newData = Join-Path $new 'data'
    $same = ((Resolve-Path $old).Path.TrimEnd('\') -eq (Resolve-Path $new).Path.TrimEnd('\'))
    if (-not $same -and (Test-Path $oldData)) {
        if (Test-Path $newData) {
            Say "Both $oldData and $newData exist, so nothing was moved. Your old chats are still in $oldData." Yellow
        } else {
            try {
                Move-Item -Path $oldData -Destination $newData -ErrorAction Stop
                Say "Moved your chats and settings to $newData" Green
            } catch {
                Say "Couldn't move $oldData ($($_.Exception.Message))." Red
                Say "Close the $OldName window (minimized on the taskbar) and run this installer again." Red
                return $false
            }
        }
    }
    foreach ($f in $OldFiles) {
        $p = Join-Path $old ($f -replace '/', '\')
        if (-not $same -or $f -like 'local_ai_chat*') { if (Test-Path $p) { Remove-Item -Force $p } }
    }
    $web = Join-Path $old 'web'
    if (-not $same -and (Test-Path $web) -and -not (Get-ChildItem $web)) { Remove-Item -Force $web }
    if (-not $same -and -not (Get-ChildItem $old)) { Remove-Item -Force $old }
    Remove-OldShortcuts
    Say "Removed the old $OldName program files and shortcuts." Green
    return $true
}

function Remove-App {
    Step "Removing $AppName"
    $folder = Read-Host 'Folder it was installed in (press Enter for the default)'
    if (-not $folder) { $folder = Join-Path $env:LOCALAPPDATA "Programs\$AppName" }
    Say "This removes the program files and shortcuts. Your chats in $folder\data are KEPT." Yellow
    if (-not (Ask 'Continue?' 'n')) { return }
    Stop-RunningCopy | Out-Null
    Remove-OldShortcuts
    $menu = Join-Path (ShellFolder 'Programs') $AppName
    if (Test-Path $menu) { Remove-Item -Recurse -Force $menu }
    $lnk = Join-Path (ShellFolder 'Desktop') "$AppName.lnk"
    if (Test-Path $lnk) { Remove-Item -Force $lnk }
    foreach ($f in $Files) {
        $p = Join-Path $folder ($f -replace '/', '\')
        if (Test-Path $p) { Remove-Item -Force $p }
    }
    foreach ($sub in 'web', 'docs') {
        $dir = Join-Path $folder $sub
        if ((Test-Path $dir) -and -not (Get-ChildItem $dir)) { Remove-Item -Force $dir }
    }
    Say "Removed. Your chats are still in $folder\data. Python and Ollama were left installed." Green
}

# ------------------------------------------------------------------------------------------- start
Say ''
Say "$AppName installer" White
Say 'A private chat page for the AI models running on your own computer (Ollama and others).'
$choice = Read-Host 'Install or update (I), or uninstall (U)? [I/u]'
if ($choice -and $choice.Trim().ToLower().StartsWith('u')) { Remove-App; return }

# ---- 1. Python
Step 'Python'
$py = Find-Python
if ($py) {
    Say "Found Python: $py" Green
} else {
    Say 'Python 3.10 or newer is needed. It will be installed for your user only, with winget.'
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Say 'winget is not available. Install Python from https://www.python.org/downloads/windows/ (tick "Add python.exe to PATH"), then run this installer again.' Red
        return
    }
    if (-not (Ask 'Install Python now?')) { return }
    winget install --id Python.Python.3.13 -e --scope user --silent --accept-package-agreements --accept-source-agreements
    $py = Find-Python
    if (-not $py) {
        Say 'Python was installed but this window cannot see it yet. Close PowerShell, open a new one, and run the installer again.' Yellow
        return
    }
    Say "Python ready: $py" Green
}

# ---- 2. Ollama (optional: any OpenAI-compatible backend works)
Step 'Ollama'
if (Get-Command ollama -ErrorAction SilentlyContinue) {
    Say 'Ollama is installed.' Green
} else {
    Say 'Ollama runs AI models on this PC. Hearthvault also works with LM Studio, llama.cpp and others.'
    if (Ask 'Install Ollama now (from ollama.com)?' 'n') {
        Invoke-RestMethod https://ollama.com/install.ps1 | Invoke-Expression
    } else {
        Say 'Skipped. You can add any backend later in Settings.'
    }
}

# ---- 3. Program files
Step 'Program files'
$default = Join-Path $env:LOCALAPPDATA "Programs\$AppName"
# Not in Documents on purpose: Documents is often synced by OneDrive, and a chat database that two
# PCs open at once through OneDrive can be damaged. Each PC keeps its own chats.
$folder = Read-Host "Install folder (press Enter for $default)"
if (-not $folder) { $folder = $default }
New-Item -ItemType Directory -Force -Path (Join-Path $folder 'web') | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $folder 'docs') | Out-Null
$running = Stop-RunningCopy
if ($running -eq 'stopped') { Say 'Stopped the running copy so it can be updated.' }
$old = Find-OldInstall
if ($old) {
    if ($running -eq 'manual') {
        Say "$OldName is still running. Close its window (minimized on the taskbar) and run this installer again." Red
        return
    }
    if (-not (Move-OldInstall $old $folder)) { return }
}
$failed = $false
foreach ($f in $Files) {
    $dest = Join-Path $folder ($f -replace '/', '\')
    try {
        Invoke-WebRequest -UseBasicParsing -Uri "$Raw/$f" -OutFile $dest
    } catch {
        Say "Couldn't download $f ($($_.Exception.Message))" Red
        $failed = $true
    }
}
if ($failed) { Say 'Some files did not download. Check the internet connection and run the installer again.' Red; return }
Say "Installed in $folder" Green

# ---- 4. Shortcuts
Step 'Shortcuts'
Add-Shortcuts $folder

# ---- 5. Done
Step 'Done'
Say "Start it from the '$AppName' shortcut. It opens in your browser at http://127.0.0.1:8765" Green
Say 'A small window stays open (minimized) while it runs; close it to stop Hearthvault.'
Say "Your chats are saved in $folder\data and never leave this PC unless you pick an internet backend."
if ($running -eq 'manual') {
    Say 'An older Hearthvault is still running. Close its window (minimized on the taskbar), then start it again from the shortcut.' Yellow
} elseif ($running -eq 'stopped') {
    Say 'Starting the updated Hearthvault...' Green
    Start-Process -FilePath (Join-Path $folder 'hearthvault.bat') -WorkingDirectory $folder -WindowStyle Minimized
} elseif (Ask 'Start Hearthvault now?') {
    Start-Process -FilePath (Join-Path $folder 'hearthvault.bat') -WorkingDirectory $folder -WindowStyle Minimized
}
