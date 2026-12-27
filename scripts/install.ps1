$ErrorActionPreference = "Stop"

# Windows PowerShell 1-click installer for 「奶糖12月27日版 v7.1.0」(naitang-kling v7.1.0 · Naitang Dec 27 Ultimate Edition · EP147/EP146)
# Installs into Antigravity, Gemini CLI, Claude Code CLI / Claude Desktop, GPT Codex CLI, Cursor, and ~/.agents/skills

$SkillSrc = Split-Path -Parent $PSScriptRoot
$SkillName = "naitang-kling"

if (-not (Test-Path (Join-Path $SkillSrc "SKILL.md"))) {
    Write-Error "SKILL.md not found in $SkillSrc"
    exit 1
}

$Targets = @(
    @{ Label = "Antigravity Desktop & CLI"; Dir = Join-Path $HOME ".gemini\config\skills\$SkillName" },
    @{ Label = "Gemini CLI"; Dir = Join-Path $HOME ".gemini\skills\$SkillName" },
    @{ Label = "Claude Code CLI & Claude Desktop"; Dir = Join-Path $HOME ".claude\skills\$SkillName" },
    @{ Label = "OpenAI GPT Codex CLI"; Dir = Join-Path $HOME ".codex\skills\$SkillName" },
    @{ Label = "Standard Agent Skills"; Dir = Join-Path $HOME ".agents\skills\$SkillName" },
    @{ Label = "Cursor Skills"; Dir = Join-Path $HOME ".cursor\skills\$SkillName" }
)

Write-Host "Installing 「奶糖12月27日版 v7.1.0」 ($SkillName v7.1.0 · EP147/EP146 Crown Standard)..." -ForegroundColor Cyan
foreach ($t in $Targets) {
    $parent = Split-Path -Parent $t.Dir
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
    if ((Resolve-Path $SkillSrc).Path -ne $t.Dir) {
        if (Test-Path $t.Dir) { Remove-Item -Recurse -Force $t.Dir }
        Copy-Item -Recurse -Force $SkillSrc $t.Dir
    }
    Write-Host "  [OK] $($t.Label) -> $($t.Dir)" -ForegroundColor Green
}

Write-Host "`nDone! For Claude Desktop App UI, upload naitang-dec27-ultimate-v7.1.0-claude-desktop.zip in Settings -> Capabilities -> Skills." -ForegroundColor Yellow
