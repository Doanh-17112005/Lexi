param(
    [ValidateSet("demo", "live")]
    [string]$DbMode = "demo",
    [switch]$SkipSeed,
    [switch]$FailOnPortConflict,
    [switch]$Wait
)

$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$backendDir = Join-Path $repoRoot "backend-service"
$aiDir = Join-Path $repoRoot "ai-service"
$adminDir = Join-Path $repoRoot "admin-service"
$flutterDir = Join-Path $repoRoot "flutter-app"

$logDir = Join-Path $repoRoot ".tmp\demo_logs"
$pidDir = Join-Path $repoRoot ".pids"
New-Item -ItemType Directory -Force -Path $logDir, $pidDir | Out-Null

$ports = @(8000, 8001, 5173, 5174)

Write-Host "=== LexiLingo One-Command Demo Launcher ($DbMode mode) ===" -ForegroundColor Cyan

# 1. Check Docker infrastructure
$requiredContainers = @("lexilingo-postgres", "lexilingo-redis", "lexilingo-mongodb")
foreach ($c in $requiredContainers) {
    $status = docker inspect -f "{{.State.Health.Status}}" $c 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[Docker] Starting $c..." -ForegroundColor Yellow
        docker start $c | Out-Null
        Start-Sleep -Seconds 3
        $status = docker inspect -f "{{.State.Health.Status}}" $c 2>$null
    }
    if ($status -ne "healthy" -and $status -ne "running") {
        throw "Container '$c' is not healthy (status: '$status'). Start Docker Desktop first."
    }
    Write-Host "[OK] Docker container $c ($status)" -ForegroundColor Green
}

# 2. Check / clear port conflicts
foreach ($port in $ports) {
    $listeners = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($listeners) {
        $procIds = $listeners | Select-Object -ExpandProperty OwningProcess -Unique
        if ($FailOnPortConflict) {
            throw "Port $port is already in use by PID(s): $($procIds -join ', ')"
        }
        foreach ($procId in $procIds) {
            Write-Host "[Port $port] Stopping existing PID $procId..." -ForegroundColor Yellow
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Milliseconds 600
    }
}

# 3. Resolve Backend DATABASE_URL (never mutates .env files)
$backendPython = Join-Path $backendDir "venv\Scripts\python.exe"
$aiPython = Join-Path $aiDir ".venv\Scripts\python.exe"
if (-not (Test-Path $backendPython)) { throw "Missing backend venv: $backendPython" }
if (-not (Test-Path $aiPython)) { throw "Missing AI venv: $aiPython" }

$envFile = Join-Path $backendDir ".env"
$baseDbUrl = ""
foreach ($line in Get-Content -LiteralPath $envFile -Encoding utf8) {
    if ($line -match '^\s*DATABASE_URL\s*=\s*(.+)$') {
        $baseDbUrl = $matches[1].Trim().Trim('"').Trim("'")
        break
    }
}
if (-not $baseDbUrl) { throw "DATABASE_URL missing from $envFile" }

if ($DbMode -eq "demo") {
    $targetDbUrl = $baseDbUrl -replace '/lexilingo(\?.*)?$', '/lexilingo_demo$1'
    if (-not $SkipSeed) {
        Write-Host "[DB] Preparing isolated 'lexilingo_demo' database..." -ForegroundColor Cyan
        Push-Location $backendDir
        try {
            & $backendPython -m scripts.setup_demo_db --database lexilingo_demo --apply
            if ($LASTEXITCODE -ne 0) { throw "setup_demo_db failed with code $LASTEXITCODE" }
        } finally {
            Pop-Location
        }
    }
} else {
    $targetDbUrl = $baseDbUrl
    Write-Host "[DB] Using existing live database from .env (no automatic migration/seed)" -ForegroundColor Yellow
}

# 4. Launch services cleanly in background
$kuzuDemoDir = Join-Path $repoRoot ".tmp\kuzu_demo"
New-Item -ItemType Directory -Force -Path $kuzuDemoDir | Out-Null

function Start-ServiceProcess {
    param(
        [string]$Name,
        [string]$FilePath,
        [string[]]$Arguments,
        [string]$WorkingDirectory,
        [hashtable]$ExtraEnv
    )
    $outLog = Join-Path $logDir "$Name.out.log"
    $errLog = Join-Path $logDir "$Name.err.log"
    $savedEnv = @{}
    if ($ExtraEnv) {
        foreach ($k in $ExtraEnv.Keys) {
            $savedEnv[$k] = [Environment]::GetEnvironmentVariable($k, "Process")
            [Environment]::SetEnvironmentVariable($k, [string]$ExtraEnv[$k], "Process")
        }
    }
    try {
        $proc = Start-Process -FilePath $FilePath -ArgumentList $Arguments `
            -WorkingDirectory $WorkingDirectory `
            -RedirectStandardOutput $outLog -RedirectStandardError $errLog `
            -WindowStyle Hidden -PassThru
    } finally {
        if ($ExtraEnv) {
            foreach ($k in $ExtraEnv.Keys) {
                [Environment]::SetEnvironmentVariable($k, $savedEnv[$k], "Process")
            }
        }
    }
    Write-Host "[Start] $Name (PID $($proc.Id))" -ForegroundColor Cyan
    return $proc.Id
}

$pids = @{}
$pids["backend"] = Start-ServiceProcess -Name "backend" -FilePath $backendPython `
    -Arguments @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000") `
    -WorkingDirectory $backendDir -ExtraEnv @{ "DATABASE_URL" = $targetDbUrl }

$pids["ai_service"] = Start-ServiceProcess -Name "ai_service" -FilePath $aiPython `
    -Arguments @("-m", "uvicorn", "api.main:app", "--host", "127.0.0.1", "--port", "8001", "--workers", "1") `
    -WorkingDirectory $aiDir -ExtraEnv @{ "KUZU_DB_PATH" = (Join-Path $kuzuDemoDir "db") }

$adminDist = Join-Path $adminDir "dist\index.html"
if (Test-Path $adminDist) {
    $pids["admin"] = Start-ServiceProcess -Name "admin" -FilePath "pnpm.cmd" `
        -Arguments @("exec", "vite", "preview", "--host", "127.0.0.1", "--port", "5173", "--strictPort") `
        -WorkingDirectory $adminDir -ExtraEnv @{}
} else {
    $pids["admin"] = Start-ServiceProcess -Name "admin" -FilePath "pnpm.cmd" `
        -Arguments @("exec", "vite", "--host", "127.0.0.1", "--port", "5173", "--strictPort") `
        -WorkingDirectory $adminDir -ExtraEnv @{}
}

$serveScript = Join-Path $flutterDir "tool\serve_web_nocache.py"
$pids["learner_web"] = Start-ServiceProcess -Name "learner_web" -FilePath $backendPython `
    -Arguments @($serveScript) -WorkingDirectory $flutterDir -ExtraEnv @{}

$pids | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $pidDir "demo.json") -Encoding utf8

# 5. Wait for all health endpoints
function Wait-HttpOk([string]$Url, [string]$Label, [int]$TimeoutSec = 90) {
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        try {
            $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
            if ($resp.StatusCode -ge 200 -and $resp.StatusCode -lt 300) {
                Write-Host "[HEALTHY] $Label -> $Url (HTTP $($resp.StatusCode))" -ForegroundColor Green
                return
            }
        } catch {}
        Start-Sleep -Seconds 2
    }
    throw "$Label did not become healthy within ${TimeoutSec}s at $Url. Check logs under $logDir"
}

Wait-HttpOk "http://127.0.0.1:8000/health" "Backend API" 60
Wait-HttpOk "http://127.0.0.1:8001/health" "AI Service" 90
Wait-HttpOk "http://127.0.0.1:5173/" "Admin Web" 45
Wait-HttpOk "http://127.0.0.1:5174/" "Learner Web" 30

Write-Host ""
Write-Host "=== LexiLingo Demo Ready ===" -ForegroundColor Green
Write-Host "  Learner Web : http://127.0.0.1:5174"
Write-Host "  Admin Web   : http://127.0.0.1:5173"
Write-Host "  Backend API : http://127.0.0.1:8000/docs"
Write-Host "  AI Service  : http://127.0.0.1:8001/health"
if ($DbMode -eq "demo") {
    Write-Host "  Demo DB     : lexilingo_demo (live 'lexilingo' untouched)"
    Write-Host "  Learner     : demo.learner@lexilingo.dev / DemoLearner2026!"
    Write-Host "  Super Admin : demo.admin@lexilingo.dev / DemoAdmin2026!"
}

if ($Wait) {
    Write-Host "[Wait] Holding foreground lock for services (Ctrl+C or stop-demo.ps1 to stop)..." -ForegroundColor Yellow
    try {
        while ($true) {
            Start-Sleep -Seconds 5
            $alive = $false
            foreach ($k in $pids.Keys) {
                $p = Get-Process -Id $pids[$k] -ErrorAction SilentlyContinue
                if ($p -and -not $p.HasExited) { $alive = $true }
            }
            if (-not $alive) { break }
        }
    } finally {
        & (Join-Path $PSScriptRoot "stop-demo.ps1")
    }
}
