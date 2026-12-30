<#
.SYNOPSIS
  Safe background Git + Git LFS auto-sync watcher for AxelS27/alam-lain.
.DESCRIPTION
  Polls origin/main every IntervalSeconds (default: 60s) and automatically syncs
  new commits + Git LFS objects into the local repo without ever discarding
  uncommitted local work.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts/auto_sync_watch.ps1
  powershell -ExecutionPolicy Bypass -File scripts/auto_sync_watch.ps1 -Once
#>
param(
    [int]$IntervalSeconds = 60,
    [switch]$Once
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RepoRoot

function Invoke-SafeSync {
    $ts = Get-Date -Format "HH:mm:ss"
    try {
        git fetch origin main --quiet 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[$ts] [autosync] Network/fetch skipped (will retry)."
            return
        }

        $behindRaw = git rev-list --count HEAD..origin/main 2>$null
        if ($LASTEXITCODE -ne 0) { return }
        $behind = [int]$behindRaw
        if ($behind -le 0) { return }

        $branch = (git branch --show-current).Trim()
        $dirty = @(git status --porcelain)
        $stashed = $false

        if ($dirty.Count -gt 0) {
            Write-Host "[$ts] [autosync] Local changes detected; stashing safely before pulling $behind update(s)..."
            git stash push -u -m "autosync-wip-$ts" --quiet
            if ($LASTEXITCODE -ne 0) {
                Write-Host "[$ts] [autosync] Could not stash safely; skipping this cycle."
                return
            }
            $stashed = $true
        }

        if ($branch -eq "main") {
            git pull --ff-only origin main --quiet
        } else {
            git merge origin/main --no-edit --quiet
        }

        if ($LASTEXITCODE -ne 0) {
            git merge --abort 2>$null
            Write-Host "[$ts] [autosync] Merge conflict avoided; aborted cleanly. Restoring local state."
            if ($stashed) { git stash pop --quiet 2>$null }
            return
        }

        git lfs pull 2>$null
        Write-Host "[$ts] [autosync] Synced $behind new commit(s) from origin/main onto '$branch'."

        if ($stashed) {
            git stash pop --quiet
            if ($LASTEXITCODE -ne 0) {
                Write-Host "[$ts] [autosync] Stash pop needs manual check; your files are safe in 'git stash list'."
            }
        }
    } catch {
        Write-Host "[$ts] [autosync] Skipped due to error: $($_.Exception.Message)"
    }
}

Write-Host "[autosync] Watching '$RepoRoot' against origin/main every ${IntervalSeconds}s (Ctrl+C to stop)..."
if ($Once) {
    Invoke-SafeSync
    exit 0
}

while ($true) {
    Invoke-SafeSync
    Start-Sleep -Seconds $IntervalSeconds
}
