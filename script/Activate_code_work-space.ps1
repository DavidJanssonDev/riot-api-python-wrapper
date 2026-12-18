
$ErrorActionPreference = "Stop"

# --------------------------------------------------
# 1. Locate repository and workspace
# --------------------------------------------------

$RepositoryRoot = (Get-Location).Path
$WorkspaceName = Split-Path $RepositoryRoot -Leaf
$WorkspaceFile = Join-Path $RepositoryRoot "$WorkspaceName.code-workspace"

if (-not (Test-Path $WorkspaceFile)) {
    throw "Workspace not found: $WorkspaceFile"
}

if (-not (Get-Command code -ErrorAction SilentlyContinue)) {
    throw "VS Code CLI was not found in PATH."
}

# --------------------------------------------------
# 2. Windows API
# --------------------------------------------------

if (-not ([System.Management.Automation.PSTypeName]'VSCodeWindowManager').Type) {

    Add-Type @'
using System;
using System.Collections.Generic;
using System.Text;
using System.Runtime.InteropServices;

public static class VSCodeWindowManager
{
    private delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);

    [StructLayout(LayoutKind.Sequential)]
    public struct RECT
    {
        public int Left;
        public int Top;
        public int Right;
        public int Bottom;
    }

    [DllImport("user32.dll")]
    private static extern bool EnumWindows(
        EnumWindowsProc callback,
        IntPtr lParam
    );

    [DllImport("user32.dll")]
    private static extern uint GetWindowThreadProcessId(
        IntPtr hWnd,
        out uint processId
    );

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern int GetWindowText(
        IntPtr hWnd,
        StringBuilder text,
        int maxLength
    );

    [DllImport("user32.dll")]
    private static extern bool IsWindowVisible(IntPtr hWnd);

    [DllImport("user32.dll")]
    private static extern bool ShowWindow(IntPtr hWnd, int command);

    [DllImport("user32.dll")]
    private static extern bool PostMessage(
        IntPtr hWnd,
        uint message,
        IntPtr wParam,
        IntPtr lParam
    );

    [DllImport("user32.dll")]
    private static extern bool GetWindowRect(
        IntPtr hWnd,
        out RECT rect
    );

    [DllImport("user32.dll")]
    private static extern bool MoveWindow(
        IntPtr hWnd,
        int x,
        int y,
        int width,
        int height,
        bool repaint
    );

    [DllImport("user32.dll")]
    private static extern bool IsZoomed(IntPtr hWnd);

    public class WindowInfo
    {
        public IntPtr Handle { get; set; }
        public uint ProcessId { get; set; }
        public string Title { get; set; }
    }

    public static List<WindowInfo> GetWindows()
    {
        var windows = new List<WindowInfo>();

        EnumWindows(delegate(IntPtr hWnd, IntPtr lParam)
        {
            if (!IsWindowVisible(hWnd))
                return true;

            uint processId;
            GetWindowThreadProcessId(hWnd, out processId);

            var title = new StringBuilder(512);
            GetWindowText(hWnd, title, title.Capacity);

            if (title.Length > 0)
            {
                windows.Add(new WindowInfo
                {
                    Handle = hWnd,
                    ProcessId = processId,
                    Title = title.ToString()
                });
            }

            return true;
        }, IntPtr.Zero);

        return windows;
    }

    public static RECT GetBounds(IntPtr hWnd)
    {
        RECT rect;
        GetWindowRect(hWnd, out rect);
        return rect;
    }

    public static bool IsMaximized(IntPtr hWnd)
    {
        return IsZoomed(hWnd);
    }

    public static void CopyPlacement(IntPtr source, IntPtr target)
    {
        if (IsMaximized(source))
        {
            ShowWindow(target, 3);
            return;
        }

        RECT rect = GetBounds(source);

        // Restore target before applying dimensions.
        ShowWindow(target, 9);

        MoveWindow(
            target,
            rect.Left,
            rect.Top,
            rect.Right - rect.Left,
            rect.Bottom - rect.Top,
            true
        );
    }

    public static void Close(IntPtr hWnd)
    {
        PostMessage(hWnd, 0x0010, IntPtr.Zero, IntPtr.Zero);
    }
}
'@
}

# --------------------------------------------------
# 3. Identify original VS Code process
# --------------------------------------------------

Write-Host "Identifying original VS Code window..." -ForegroundColor Cyan

$CurrentProcessId = $PID
$OriginalCodeProcessId = $null

while ($CurrentProcessId -gt 0) {

    $Process = Get-CimInstance Win32_Process `
        -Filter "ProcessId = $CurrentProcessId"

    if (-not $Process) {
        break
    }

    if (
        $Process.Name -eq "Code.exe" -and
        $Process.CommandLine -notmatch "--type="
    ) {
        $OriginalCodeProcessId = [uint32]$Process.ProcessId
        break
    }

    $CurrentProcessId = [int]$Process.ParentProcessId
}

if (-not $OriginalCodeProcessId) {
    throw "Could not identify the original VS Code process."
}

$OriginalWindows = @(
    [VSCodeWindowManager]::GetWindows() |
        Where-Object {
            $_.ProcessId -eq $OriginalCodeProcessId
        }
)

if ($OriginalWindows.Count -ne 1) {
    throw "Expected one original VS Code window, found $($OriginalWindows.Count). Cannot safely continue."
}

$OriginalWindow = $OriginalWindows[0]

Write-Host "Original window: $($OriginalWindow.Title)" -ForegroundColor Green

# --------------------------------------------------
# 4. Open workspace in new window
# --------------------------------------------------

Write-Host "Opening workspace..." -ForegroundColor Cyan

& code --new-window "$WorkspaceFile"

if ($LASTEXITCODE -ne 0) {
    throw "Failed to open workspace."
}

# --------------------------------------------------
# 5. Find new workspace window
# --------------------------------------------------

Write-Host "Waiting for workspace window..." -ForegroundColor Cyan

$NewWindow = $null
$Timeout = (Get-Date).AddSeconds(30)

while ((Get-Date) -lt $Timeout) {

    $NewWindow = @(
        [VSCodeWindowManager]::GetWindows() |
            Where-Object {
                $_.Handle -ne $OriginalWindow.Handle -and
                $_.Title -like "*$WorkspaceName*"
            }
    ) | Select-Object -First 1

    if ($NewWindow) {
        break
    }

    Start-Sleep -Milliseconds 500
}

if (-not $NewWindow) {
    throw "Could not find the new workspace window. Original window remains open."
}

Write-Host "Found workspace window: $($NewWindow.Title)" -ForegroundColor Green

# --------------------------------------------------
# 6. Copy original window placement
# --------------------------------------------------

Write-Host "Copying original window placement..." -ForegroundColor Cyan

[VSCodeWindowManager]::CopyPlacement(
    $OriginalWindow.Handle,
    $NewWindow.Handle
)

Start-Sleep -Milliseconds 500

# --------------------------------------------------
# 7. Close original window
# --------------------------------------------------

Write-Host "Closing original VS Code window..." -ForegroundColor Cyan

[VSCodeWindowManager]::Close($OriginalWindow.Handle)

Write-Host ""
Write-Host "Workspace activated successfully!" -ForegroundColor Green
