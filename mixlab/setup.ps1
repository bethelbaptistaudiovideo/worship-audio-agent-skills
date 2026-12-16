# Run from a trusted checkout after git submodule update --init and uv sync.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$python = (Resolve-Path -LiteralPath (Join-Path $root 'external\Sounding.Board\.venv\Scripts\python.exe')).Path
$adapter = (Resolve-Path -LiteralPath (Join-Path $root 'mixlab\superrack.py')).Path
$null = Resolve-Path -LiteralPath (Join-Path $root 'external\waves-superrack-mcp\scripts\superrack_mcp_server.py')
$configDir = Join-Path $root '.codex'
$config = Join-Path $configDir 'config.toml'
$skills = Join-Path $root 'skills'
$agents = Join-Path $root '.agents'
$link = Join-Path $agents 'skills'
$block = @"
[mcp_servers.superrack]
command = $(ConvertTo-Json -InputObject $python -Compress)
args = [$(ConvertTo-Json -InputObject $adapter -Compress)]
"@
if (Test-Path -LiteralPath $config) {
    $current = [IO.File]::ReadAllText($config)
    if ($current -match '(?m)^\s*\[mcp_servers\.superrack\]' -and !$current.Contains($block)) {
        throw "Existing local SuperRack settings in $config need review. No changes made."
    }
} else {
    $current = ''
}
if (Test-Path -LiteralPath $link) {
    $entry = Get-Item -LiteralPath $link
    if ($entry.LinkType -ne 'Junction' -or $entry.Target -ne $skills) {
        throw "Existing skills directory at $link needs review. No changes made."
    }
} else {
    $null = New-Item -ItemType Directory -Path $agents -Force
    $null = New-Item -ItemType Junction -Path $link -Target $skills
}
if (!$current.Contains($block)) {
    $null = New-Item -ItemType Directory -Path $configDir -Force
    [IO.File]::AppendAllText($config, [Environment]::NewLine + $block + [Environment]::NewLine, [Text.UTF8Encoding]::new($false))
}
Write-Output "Project skills linked to $skills"
Write-Output "Project SuperRack MCP configured in $config"
