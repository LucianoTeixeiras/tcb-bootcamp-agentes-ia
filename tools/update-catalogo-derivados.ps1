param(
    [string[]]$BaseDirs = @("D:\0000-agents2ai.com-learning", "D:\0000-agents2ai.com-mba"),
    [string[]]$ExtraRepos = @("D:\0000-repositorios-dev\c1\m-leao-requisitos-videos-de-apoio"),
    [string[]]$ExcludeNames = @("learning-repository-template", "arquivados", "mba-unipds-engenharia-ia-aplicada-repos", "mba-fullcycle-repos")
)

$ErrorActionPreference = "Stop"

$TemplateRoot = Split-Path $PSScriptRoot -Parent
$CatalogPath = Join-Path $TemplateRoot "docs\catalogo-derivados.md"

$Dirs = @()
foreach ($bd in $BaseDirs) {
    if (Test-Path $bd) {
        $GitDirs = Get-ChildItem -Path $bd -Directory -Force -Recurse -Depth 2 -Filter ".git" -ErrorAction SilentlyContinue
        $Dirs += ($GitDirs | ForEach-Object { $_.Parent } | Where-Object { $ExcludeNames -notcontains $_.Name -and $_.FullName -notmatch "\\(arquivados|mba-unipds-engenharia-ia-aplicada-repos|mba-fullcycle-repos)\\" })
    }
}
foreach ($extra in $ExtraRepos) {
    if (Test-Path $extra) {
        $Dirs += Get-Item $extra
    }
}
$Dirs = $Dirs | Sort-Object FullName -Unique

$GitRows = @()
$Migrados = 0
$Pendentes = 0
$SemExtractor = 0

foreach ($d in $Dirs) {
    $p = $d.FullName
    $displayName = $d.Name
    foreach ($bd in $BaseDirs) {
        if ($p.StartsWith($bd, [System.StringComparison]::OrdinalIgnoreCase)) {
            $rel = $p.Substring($bd.Length).TrimStart('\', '/') -replace '\\', '/'
            $rootTag = Split-Path $bd -Leaf
            $displayName = "$rootTag/$rel"
            break
        }
    }

    $pyproj = Join-Path $p "tools\knowledge-extractor\pyproject.toml"
    $status = "⚪ Sem Extractor"
    if (Test-Path $pyproj) {
        $raw = Get-Content $pyproj -Raw -Encoding UTF8
        if ($raw -match "knowledge-extractor\.git" -or $raw -match "learning-repository-template\.git") {
            $status = "✅ Migrado"
            $Migrados++
        } else {
            $status = "⏳ Pendente"
            $Pendentes++
        }
    } else {
        $SemExtractor++
    }

    $ErrorActionPreference = "Continue"
    $branch = (git -c safe.directory=* -C $p rev-parse --abbrev-ref HEAD 2>$null)
    if (-not $branch -or $LASTEXITCODE -ne 0) { $branch = "—" }
    $date = (git -c safe.directory=* -C $p log -1 --format="%cs" 2>$null)
    if (-not $date -or $LASTEXITCODE -ne 0) { $date = "—" }
    $ErrorActionPreference = "Stop"

    $tipo = if ($p -match "0000-agents2ai\.com-mba") { "Acadêmico" } else { "Treinamento" }
    $GitRows += [PSCustomObject]@{
        Name   = $displayName
        Tipo   = $tipo
        Status = $status
        Branch = $branch
        Date   = $date
        Order  = if ($status -eq "✅ Migrado") { 0 } elseif ($status -eq "⏳ Pendente") { 1 } else { 2 }
    }
}

$TotalElegiveis = $Migrados + $Pendentes
$Pct = if ($TotalElegiveis -gt 0) { [math]::Round(($Migrados / $TotalElegiveis) * 100, 1) } else { 0 }
$Hoje = Get-Date -Format "yyyy-MM-dd"

$Lines = @(
    "# Catálogo de Repositórios Derivados",
    "",
    "Status de conciliação/migração dos repositórios derivados para o \`knowledge-extractor\` (\`learning-repository-template\` + \`derived-ci.yml\`).",
    "",
    "> **Última atualização:** $Hoje  ",
    "> **Progresso:** **$Migrados / $TotalElegiveis migrados ($Pct%)** · $Pendentes pendentes · $SemExtractor sem extractor",
    "",
    "## Repositórios Git ($($GitRows.Count))",
    "",
    "| Status | Tipo | Repositório | Branch Local | Última Atualização |",
    "| :--- | :--- | :--- | :--- | :--- |"
)

foreach ($row in ($GitRows | Sort-Object Order, Name)) {
    $Lines += "| $($row.Status) | $($row.Tipo) | ``$($row.Name)`` | ``$($row.Branch)`` | $($row.Date) |"
}

$Lines += @(
    "",
    "## Como atualizar este catálogo",
    "",
    '```powershell',
    'powershell -ExecutionPolicy Bypass -File .\tools\update-catalogo-derivados.ps1',
    '```',
    "",
    "## Como migrar um repositório pendente",
    "",
    '```powershell',
    "powershell -ExecutionPolicy Bypass -File .\tools\migrate-derived.ps1 -RepoPath '<CAMINHO_DO_REPO>' -OpenPr",
    '```'
)

Set-Content -Path $CatalogPath -Value ($Lines -join "`n") -Encoding UTF8
Write-Host "Catalogo atualizado: $Migrados/$TotalElegiveis migrados ($Pct%) -> $CatalogPath"
