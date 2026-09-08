[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$SourceDraft,

    [Parameter(Mandatory = $true)]
    [string]$DraftName,

    [string]$DraftRoot = "$env:LOCALAPPDATA\JianyingPro\User Data\Projects\com.lveditor.draft",

    [switch]$RequireBgm,

    [double]$ExpectedBgmDb = [double]::NaN,

    [switch]$ValidateOnly
)

$ErrorActionPreference = "Stop"

if ($DraftName -match '[\\/]') {
    throw "DraftName must be a folder name, not a path."
}

$sourceFull = [IO.Path]::GetFullPath($SourceDraft)
$rootFull = [IO.Path]::GetFullPath($DraftRoot)
$destination = [IO.Path]::GetFullPath((Join-Path $rootFull $DraftName))
$rootPrefix = $rootFull.TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar

if (-not $destination.StartsWith($rootPrefix, [StringComparison]::OrdinalIgnoreCase)) {
    throw "Resolved destination is outside DraftRoot."
}
if (-not (Test-Path -LiteralPath $sourceFull -PathType Container)) {
    throw "SourceDraft does not exist: $sourceFull"
}
if (Test-Path -LiteralPath $destination) {
    throw "Destination already exists; refusing to overwrite: $destination"
}

$contentPath = Join-Path $sourceFull "draft_content.json"
$metaPath = Join-Path $sourceFull "draft_meta_info.json"
foreach ($required in @($contentPath, $metaPath)) {
    if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
        throw "Missing required file: $required"
    }
}

$contentRaw = Get-Content -LiteralPath $contentPath -Raw -Encoding UTF8
if ($contentRaw -notmatch '^\s*\{') {
    throw "Source draft_content.json is not plaintext JSON."
}
$content = $contentRaw | ConvertFrom-Json -Depth 100
$meta = Get-Content -LiteralPath $metaPath -Raw -Encoding UTF8 | ConvertFrom-Json -Depth 100

$audioTracks = @($content.tracks | Where-Object { $_.type -eq "audio" })
$bgmTracks = @($audioTracks | Where-Object { $_.name -like "BGM*" })
if ($RequireBgm -and $bgmTracks.Count -eq 0) {
    throw "RequireBgm was set, but no audio track named BGM* exists."
}

if (-not [double]::IsNaN($ExpectedBgmDb)) {
    if ($bgmTracks.Count -eq 0) {
        throw "ExpectedBgmDb was provided, but no BGM track exists."
    }
    $expectedLinear = [Math]::Pow(10.0, $ExpectedBgmDb / 20.0)
    foreach ($segment in @($bgmTracks.segments)) {
        if ([Math]::Abs([double]$segment.volume - $expectedLinear) -gt 0.000001) {
            throw "BGM volume mismatch. Expected $expectedLinear, found $($segment.volume)."
        }
    }
}

foreach ($material in @($content.materials.audios) + @($content.materials.videos)) {
    if ($material.path -and -not (Test-Path -LiteralPath $material.path -PathType Leaf)) {
        throw "Missing media material: $($material.path)"
    }
}

if ($ValidateOnly) {
    Write-Output "validated=$sourceFull"
    Write-Output "tracks=$(@($content.tracks).Count)"
    Write-Output "bgm_tracks=$($bgmTracks.Count)"
    return
}

if (Get-Process -Name "JianyingPro" -ErrorAction SilentlyContinue) {
    throw "Close Jianying and all JianyingPro background processes before installing a draft."
}

New-Item -ItemType Directory -Path $rootFull -Force | Out-Null
$tempName = ".codex-install-$([guid]::NewGuid().ToString('N'))"
$tempPath = Join-Path $rootFull $tempName

try {
    Copy-Item -LiteralPath $sourceFull -Destination $tempPath -Recurse

    $nowUs = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() * 1000
    $content.id = [guid]::NewGuid().ToString().ToUpperInvariant()
    $content.create_time = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
    $meta.draft_id = [guid]::NewGuid().ToString().ToUpperInvariant()
    $meta.draft_name = $DraftName
    $meta.draft_fold_path = $destination.Replace('\', '/')
    $meta.draft_root_path = $rootFull.Replace('\', '/')
    $meta.tm_draft_create = $nowUs
    $meta.tm_draft_modified = $nowUs

    $utf8NoBom = [Text.UTF8Encoding]::new($false)
    [IO.File]::WriteAllText(
        (Join-Path $tempPath "draft_content.json"),
        ($content | ConvertTo-Json -Depth 100),
        $utf8NoBom
    )
    [IO.File]::WriteAllText(
        (Join-Path $tempPath "draft_meta_info.json"),
        ($meta | ConvertTo-Json -Depth 100 -Compress),
        $utf8NoBom
    )

    foreach ($forbidden in @("Timelines", ".backup", ".locked", "template-2.tmp", "draft_content.json.bak")) {
        if (Test-Path -LiteralPath (Join-Path $tempPath $forbidden)) {
            throw "Fresh draft contains migrated/encrypted artifact: $forbidden"
        }
    }

    Move-Item -LiteralPath $tempPath -Destination $destination
    Write-Output "installed=$destination"
    Write-Output "draft_id=$($meta.draft_id)"
    Write-Output "content_id=$($content.id)"
    Write-Output "tracks=$(@($content.tracks).Count)"
    Write-Output "bgm_tracks=$($bgmTracks.Count)"
}
catch {
    $tempFull = [IO.Path]::GetFullPath($tempPath)
    if ($tempFull.StartsWith($rootPrefix, [StringComparison]::OrdinalIgnoreCase) -and
        (Test-Path -LiteralPath $tempFull)) {
        Remove-Item -LiteralPath $tempFull -Recurse -Force
    }
    throw
}
