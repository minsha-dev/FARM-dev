# ============================================================
#  F.A.R.M.  -  File-Analyzing & Roadmap Maker
#  분석 시작 런처  (Step 2 → 3 → 4 자동 실행)
#
#  [사용 방법]
#    1. Step 1(FARM_Step1_Scanner.ps1)을 실행하여
#       FARM_scan_result.json 을 생성하세요.
#    2. 이 스크립트를 실행하면 나머지가 자동으로 완료됩니다.
#
#  [환경 변수]
#    ANTHROPIC_API_KEY 가 설정되어 있어야 합니다.
#    예) $env:ANTHROPIC_API_KEY = "sk-ant-..."
# ============================================================

chcp 65001 | Out-Null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$SCRIPT_DIR  = Split-Path -Parent $MyInvocation.MyCommand.Path
$SCAN_FILE   = Join-Path $SCRIPT_DIR "FARM_scan_result.json"
$DB_FILE     = Join-Path $SCRIPT_DIR "FARM_database.db"
$RESULT_FILE = Join-Path $SCRIPT_DIR "FARM_result.json"
$DASH_FILE   = Join-Path $SCRIPT_DIR "FARM_dashboard.html"

$STEP2_MAIN  = Join-Path $SCRIPT_DIR "step2\main.py"
$STEP3_MAIN  = Join-Path $SCRIPT_DIR "step3\main.py"
$STEP4_MAIN  = Join-Path $SCRIPT_DIR "step4\generate_dashboard.py"

function Write-Header {
    Write-Host ""
    Write-Host "  ================================================"
    Write-Host "    F.A.R.M.  -  분석 시작"
    Write-Host "  ================================================"
    Write-Host ""
}

function Write-Step([string]$num, [string]$msg) {
    Write-Host "  [$num] $msg"
}

function Exit-WithError([string]$msg) {
    Write-Host ""
    Write-Host "  [오류] $msg" -ForegroundColor Red
    Write-Host ""
    Read-Host "  엔터를 눌러 종료"
    exit 1
}

Write-Header

# ── 1. FARM_scan_result.json 확인
Write-Step "확인 1/3" "스캔 결과 파일 확인..."
if (-not (Test-Path $SCAN_FILE)) {
    Exit-WithError "FARM_scan_result.json 파일이 없습니다.`n         Step 1 (FARM_Step1_Scanner.ps1) 을 먼저 실행해주세요."
}
Write-Host "          → FARM_scan_result.json 확인 완료"

# ── 2. Python 설치 확인
Write-Step "확인 2/3" "Python 설치 확인..."
try {
    $pyVer = python --version 2>&1
    Write-Host "          → $pyVer"
} catch {
    Exit-WithError "Python이 설치되어 있지 않습니다.`n         https://www.python.org 에서 설치 후 다시 실행해주세요."
}

# ── 3. API 키 확인
Write-Step "확인 3/3" "API 키 확인..."
if (-not $env:ANTHROPIC_API_KEY) {
    Write-Host ""
    Write-Host "  [안내] ANTHROPIC_API_KEY 환경변수가 설정되어 있지 않습니다." -ForegroundColor Yellow
    Write-Host "         아래 명령어로 설정 후 이 스크립트를 다시 실행하세요:"
    Write-Host '         $env:ANTHROPIC_API_KEY = "sk-ant-여기에키입력"' -ForegroundColor Cyan
    Write-Host ""
    Read-Host "  엔터를 눌러 종료"
    exit 1
}
Write-Host "          → API 키 확인 완료"

Write-Host ""
Write-Host "  ------------------------------------------------"
Write-Host "  분석을 시작합니다. 잠시 기다려주세요..."
Write-Host "  ------------------------------------------------"
Write-Host ""

# ── Step 2: 파일명 분석 & DB 구축
Write-Host "  [Step 2] 파일명 LLM 분석 중..." -ForegroundColor Cyan
python $STEP2_MAIN --input $SCAN_FILE --db $DB_FILE
if ($LASTEXITCODE -ne 0) {
    Exit-WithError "Step 2 (파일명 분석) 실패. 위 오류 내용을 확인해주세요."
}

# ── Step 3: 패턴 분석 & 추천
Write-Host "  [Step 3] 연간 패턴 분석 중..." -ForegroundColor Cyan
python $STEP3_MAIN --db $DB_FILE --output $RESULT_FILE
if ($LASTEXITCODE -ne 0) {
    Exit-WithError "Step 3 (패턴 분석) 실패. 위 오류 내용을 확인해주세요."
}

# ── Step 4: 대시보드 HTML 생성
Write-Host "  [Step 4] 대시보드 생성 중..." -ForegroundColor Cyan
python $STEP4_MAIN --result $RESULT_FILE --output $DASH_FILE
if ($LASTEXITCODE -ne 0) {
    Exit-WithError "Step 4 (대시보드 생성) 실패. 위 오류 내용을 확인해주세요."
}

# ── 완료 & 브라우저 열기
Write-Host ""
Write-Host "  ================================================" -ForegroundColor Green
Write-Host "    분석 완료!" -ForegroundColor Green
Write-Host "  ================================================" -ForegroundColor Green
Write-Host "   대시보드 파일: $DASH_FILE"
Write-Host ""
Write-Host "  브라우저에서 대시보드를 엽니다..."
Start-Process $DASH_FILE

Write-Host ""
Read-Host "  엔터를 눌러 종료"
