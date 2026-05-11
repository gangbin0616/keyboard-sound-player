param(
    [string]$Owner = "gangbin0616",
    [string]$Repo = "keyboard-sound-player",
    [string]$Visibility = "public"
)

$ErrorActionPreference = "Stop"

if ($Visibility -notin @("public", "private", "internal")) {
    throw "Visibility must be public, private, or internal."
}

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "GitHub CLI is not installed."
    Write-Host "Install it from: https://cli.github.com/"
    Write-Host "After installing, run: gh auth login"
    exit 1
}

gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host "GitHub CLI is installed, but you are not logged in."
    Write-Host "Run: gh auth login"
    exit 1
}

$remoteUrl = "https://github.com/$Owner/$Repo.git"
$repoFullName = "$Owner/$Repo"
$visibilityFlag = "--$Visibility"

git status --short

$existingRemote = git remote
if ($existingRemote -notcontains "origin") {
    git remote add origin $remoteUrl
} else {
    git remote set-url origin $remoteUrl
}

$repoExists = $true
try {
    gh repo view $repoFullName --json name *> $null
    if ($LASTEXITCODE -ne 0) {
        $repoExists = $false
    }
} catch {
    $repoExists = $false
}

if (-not $repoExists) {
    gh repo create $repoFullName --source . --remote origin $visibilityFlag
}

git push -u origin main

Write-Host "Published: https://github.com/$repoFullName"
