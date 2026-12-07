$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pythonw) { $pythonw = (Get-Command python.exe -ErrorAction SilentlyContinue).Source }
if (-not $pythonw) {
    Write-Host "Python не найден. Установите Python и повторите запуск." -ForegroundColor Red
    exit 1
}
$desktop = [Environment]::GetFolderPath('Desktop')
$linkPath = Join-Path $desktop 'Подземелье сокровищ.lnk'
$wsh = New-Object -ComObject WScript.Shell
$link = $wsh.CreateShortcut($linkPath)
$link.TargetPath = $pythonw
$link.Arguments = '"' + (Join-Path $project 'main.py') + '"'
$link.WorkingDirectory = $project
$link.IconLocation = (Join-Path $project 'dungeon_icon.ico') + ',0'
$link.Description = 'Запуск игры Подземелье сокровищ'
$link.Save()
Write-Host "Ярлык создан на рабочем столе: $linkPath" -ForegroundColor Green
