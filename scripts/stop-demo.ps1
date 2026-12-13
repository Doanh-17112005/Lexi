$ErrorActionPreference = "SilentlyContinue"
$ports = @(8000, 8001, 5173, 5174)
foreach ($port in $ports) {
    $listeners = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($listeners) {
        foreach ($procId in ($listeners | Select-Object -ExpandProperty OwningProcess -Unique)) {
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
            Write-Host "[Stopped] Port $port PID $procId"
        }
    }
}
$pidFile = Join-Path (Join-Path (Resolve-Path (Join-Path $PSScriptRoot "..")).Path ".pids") "demo.json"
if (Test-Path $pidFile) {
    Remove-Item -LiteralPath $pidFile -Force -ErrorAction SilentlyContinue
}
Write-Host "=== LexiLingo demo web/API processes stopped (Docker data preserved) ===" -ForegroundColor Green
