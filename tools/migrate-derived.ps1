<#
.SYNOPSIS
    Migra ou atualiza um repositorio derivado para consumir a ultima tag do knowledge-extractor.

.PARAMETER RepoPath
    Caminho absoluto ou relativo do repositorio derivado local.

.PARAMETER Tag
    Tag do learning-repository-template a ser consumida (ex: v1.3.0).
    Se omitida, detecta automaticamente a ultima tag semver do template.

.PARAMETER OpenPr
    Se informado, faz push da branch e abre PR no GitHub via gh CLI (sem merge).

.PARAMETER DryRun
    Apenas exibe as acoes planejadas sem alterar arquivos.

.EXAMPLE
    .\tools\migrate-derived.ps1 -RepoPath D:\0000-repositorios-dev\c1\m-leao-requisitos-videos-de-apoio -OpenPr
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$RepoPath,

    [string]$Tag = "",
    [switch]$OpenPr,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$TemplateRoot = (Resolve-Path "$PSScriptRoot/..").Path
$TargetRepo = (Resolve-Path $RepoPath).Path

if (-not (Test-Path (Join-Path $TargetRepo ".git"))) {
    throw "Diretorio nao e um repositorio Git: $TargetRepo"
}

if (-not $Tag) {
    $Tag = (git -c safe.directory=* -C $TemplateRoot tag --sort=-v:refname | Select-Object -First 1).Trim()
    if (-not $Tag) {
        throw "Nenhuma tag encontrada em $TemplateRoot. Informe -Tag explicitamente."
    }
}

$SlugTag = $Tag -replace "[^a-zA-Z0-9._-]", "-" -replace "\.", "-"
$BranchName = "chore/migrar-knowledge-extractor-$SlugTag"

Write-Host "Template : $TemplateRoot ($Tag)" -ForegroundColor Cyan
Write-Host "Derivado : $TargetRepo" -ForegroundColor Cyan
Write-Host "Branch   : $BranchName" -ForegroundColor Cyan

if ($DryRun) {
    Write-Host "[DRY-RUN] Nenhuma alteracao aplicada." -ForegroundColor Yellow
    exit 0
}

git -c safe.directory=* -C $TargetRepo checkout -b $BranchName
if ($LASTEXITCODE -ne 0) {
    git -c safe.directory=* -C $TargetRepo checkout $BranchName
}

git -c safe.directory=* -C $TargetRepo rm -rf --ignore-unmatch tools/knowledge-extractor/src tools/knowledge-extractor/tests .github/workflows/propagate.yml | Out-Null

$PyprojectPath = Join-Path $TargetRepo "tools\knowledge-extractor\pyproject.toml"
New-Item -ItemType Directory -Path (Split-Path $PyprojectPath -Parent) -Force | Out-Null
$PyprojectContent = @"
[project]
name = "knowledge-extractor-runner"
version = "0.1.0"
description = "Runner local do knowledge-extractor (consumidor do learning-repository-template@$Tag)."
requires-python = ">=3.14"
dependencies = [
    "knowledge-extractor",
]

[tool.uv]
package = false

[tool.uv.sources]
knowledge-extractor = { git = "https://github.com/LucianoTeixeiras/learning-repository-template.git", tag = "$Tag", subdirectory = "tools/knowledge-extractor" }
"@
Set-Content -Path $PyprojectPath -Value $PyprojectContent -Encoding UTF8
[System.IO.File]::WriteAllText((Join-Path $TargetRepo "tools\knowledge-extractor\.python-version"), "3.14`n", [System.Text.UTF8Encoding]::new($false))

New-Item -ItemType Directory -Path (Join-Path $TargetRepo ".github\workflows") -Force | Out-Null
Copy-Item (Join-Path $TemplateRoot "docs\templates\derived-ci.yml") (Join-Path $TargetRepo ".github\workflows\ci.yml") -Force
Copy-Item (Join-Path $TemplateRoot ".env.example") (Join-Path $TargetRepo ".env.example") -Force
Copy-Item (Join-Path $TemplateRoot "tools\run-pipeline.ps1") (Join-Path $TargetRepo "tools\run-pipeline.ps1") -Force

Push-Location $TargetRepo
try {
    uv lock --project tools/knowledge-extractor --upgrade-package knowledge-extractor
    uv sync --project tools/knowledge-extractor
    uv run --project tools/knowledge-extractor knowledge-extractor --help | Out-Null
    if (Test-Path "course.yaml") {
        uv run --project tools/knowledge-extractor python -c "import yaml, pathlib; yaml.safe_load(pathlib.Path('course.yaml').read_text(encoding='utf-8')); print('COURSE_YAML_OK')"
    }
} finally {
    Pop-Location
}

git -c safe.directory=* -C $TargetRepo add .env.example .github/workflows/ci.yml tools/run-pipeline.ps1 tools/knowledge-extractor/pyproject.toml tools/knowledge-extractor/.python-version tools/knowledge-extractor/uv.lock
git -c safe.directory=* -C $TargetRepo commit -m "chore(extractor): migrar para knowledge-extractor $Tag"

if ($OpenPr) {
    git -c safe.directory=* -C $TargetRepo push -u origin $BranchName
    gh pr create --repo (git -c safe.directory=* -C $TargetRepo remote get-url origin) --head $BranchName --title "chore(extractor): migrar para knowledge-extractor $Tag" --body "Atualizacao automatica via \`tools/migrate-derived.ps1\` para \`knowledge-extractor@$Tag\` (runner + \`derived-ci.yml\` + \`.env.example\` + \`run-pipeline.ps1\`)."
}
