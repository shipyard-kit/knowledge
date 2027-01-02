---
title: "XConnect Troubleshooting Guide: Windows DNS Cache Cleanup and Resolution Fix"
description: Your PC defaults to ISP DNS servers (China Telecom / Unicom / Mobile), which often cache wrong or stale overseas domain IPs. Even after changing networks or enabling a proxy, Windows and your browser retain stale entries—so you need to replace the ISP DNS and flush old caches.
entity: xconnect
doc_type: guide
lang: en
status: published
tags:
  - xconnect
  - networking
  - operations
---

# XConnect Troubleshooting Guide: Windows DNS Cache Cleanup and Resolution Fix

## Why Do Overseas Domains Fail to Open?

Your PC defaults to **ISP DNS servers (China Telecom / Unicom / Mobile)**, which frequently cache incorrect or stale IP addresses for overseas domains. Even after switching networks or enabling a proxy, Windows and your browser still hold those stale answers, so you need to do two things: **replace the ISP DNS + flush old caches**.

> **Target configuration for this guide**:
> - **Primary DNS server**: `1.1.1.1` (Cloudflare)
> - **Secondary DNS server**: `8.8.8.8` (Google)

---

## Step 1: Change System DNS and Flush the System Cache (Choose One Option)

### Option 1: One-Click Batch Script (Easiest — Recommended for Beginners)

1. Right-click an empty spot on the desktop → **New** → **Text Document**.
2. Open it, paste the entire script below, and save:

```bat
@echo off
chcp 65001 >nul
title Windows DNS 一键修复工具 (1.1.1.1 / 8.8.8.8)

:: 检查管理员权限
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [提示] 请关闭本窗口，右键点击脚本选择【以管理员身份运行】！
    echo.
    pause
    exit /b 1
)

:menu
cls
echo ====================================================
echo   Windows DNS 修复工具（首选 1.1.1.1 / 备用 8.8.8.8）
echo ====================================================
echo.
echo   1. 一键修改 DNS 为 1.1.1.1 / 8.8.8.8 并清理缓存（推荐）
echo   2. 仅清理 Windows DNS 缓存
echo   3. 恢复默认（改回自动获取 DNS）并清理缓存
echo   0. 退出
echo.
set /p choice=请输入数字并按回车: 

if "%choice%"=="1" goto set_dns
if "%choice%"=="2" goto flush_only
if "%choice%"=="3" goto reset_dns
if "%choice%"=="0" exit /b 0
goto menu

:set_dns
echo.
echo 正在为当前已连接的网卡设置 DNS (1.1.1.1 / 8.8.8.8)...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$adapters = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.HardwareInterface -eq $true }; if (-not $adapters) { Write-Host '未检测到已连接的物理网卡，请检查网络。' -ForegroundColor Red; exit 1 }; foreach ($a in $adapters) { Write-Host ('正在配置: ' + $a.Name); Set-DnsClientServerAddress -InterfaceIndex $a.InterfaceIndex -ServerAddresses ('1.1.1.1','8.8.8.8') }"
echo.
echo 正在清理系统 DNS 缓存...
ipconfig /flushdns
echo.
echo [完成] 请继续执行「第二步：清理浏览器缓存」后重试网页！
pause
goto menu

:flush_only
echo.
echo 正在清理系统 DNS 缓存...
ipconfig /flushdns
echo.
echo [完成] 系统 DNS 缓存已清理。
pause
goto menu

:reset_dns
echo.
echo 正在恢复网卡为自动获取 DNS...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$adapters = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.HardwareInterface -eq $true }; foreach ($a in $adapters) { Write-Host ('正在恢复: ' + $a.Name); Set-DnsClientServerAddress -InterfaceIndex $a.InterfaceIndex -ResetServerAddresses }"
echo.
echo 正在清理系统 DNS 缓存...
ipconfig /flushdns
echo.
echo [完成] 已恢复自动获取 DNS。
pause
goto menu
```

*(Menu options in the script: `1` = set DNS to `1.1.1.1 / 8.8.8.8` and flush cache [recommended]; `2` = flush Windows DNS cache only; `3` = reset to automatic DHCP DNS and flush cache; `0` = exit.)*

3. Rename `New Text Document.txt` to **`DNS-Fix.bat`** (click **Yes** when Windows warns about changing the file extension).
4. **Right-click `DNS-Fix.bat`** → select **Run as administrator** → enter **`1`** and press Enter, then wait for completion.

---

### Option 2: Manual Setup (Without Running a Script)

#### 1. Change system DNS

- **Windows 11 (recommended — also enables encrypted DNS against tampering)**
  1. Press **`Win + I`** to open **Settings** → **Network & internet**.
  2. For Wi-Fi go to **WLAN → Hardware properties**; for wired go to **Ethernet**.
  3. Next to **DNS server assignment**, click **Edit** → switch to **Manual** → turn on **IPv4**:
     - **Preferred DNS**: `1.1.1.1` → set **DNS over HTTPS** below to **On (automatic template)**
     - **Alternate DNS**: `8.8.8.8` → set **DNS over HTTPS** below to **On (automatic template)**
  4. Click **Save**.

- **Windows 10 (or classic Control Panel method)**
  1. Press **`Win + R`**, type **`ncpa.cpl`**, and press Enter.
  2. Right-click your active adapter (**Wi-Fi** or **Ethernet**) → **Properties**.
  3. Double-click **Internet Protocol Version 4 (TCP/IPv4)**.
  4. Select **Use the following DNS server addresses**:
     - **Preferred DNS server**: `1.1.1.1`
     - **Alternate DNS server**: `8.8.8.8`
  5. Click **OK** twice to save and close.

#### 2. Flush the Windows system DNS cache
1. Press **`Win + R`**, type **`cmd`**, and press Enter.
2. Run:
   ```bat
   ipconfig /flushdns
   ```
3. Once you see **`Successfully flushed the DNS Resolver Cache`**, close the window.

---

## Step 2: Clear Browser Cache and Enable Secure DNS (Crucial — Most Commonly Missed)

Chrome and Edge maintain **separate internal DNS caches**, so flushing the OS cache alone is often insufficient:

1. **Clear the browser's built-in DNS cache**
   - **Chrome**: Navigate to `chrome://net-internals/#dns` → click **`Clear host cache`**.
   - **Edge**: Navigate to `edge://net-internals/#dns` → click **`Clear host cache`**.
   - *(Optional)* On the same page, click **Sockets** in the left menu → **`Flush socket pools`**.
2. **Enable encrypted DNS (DoH) in your browser** (prevents ISPs from intercepting plaintext DNS queries)
   - **Chrome**: Settings → Privacy and security → Security → turn on **Use secure DNS** → select **Cloudflare (1.1.1.1)**.
   - **Edge**: Settings → Privacy, search, and services → Security → turn on **Use secure DNS to specify how to lookup the network address for websites** → select **Cloudflare (1.1.1.1)**.
3. **Fully close and reopen your browser** (verify no background process remains in the system tray).

---

## Step 3: Verify the Fix

1. Press **`Win + R`**, type **`cmd`**, press Enter, and run (using `github.com` as an example):
   ```bat
   nslookup github.com
   ```
2. If the top server line shows **`one.one.one.one`** (`1.1.1.1`) and IP addresses are returned below, system DNS is active.
3. Open an **Incognito / InPrivate** window and revisit the overseas site that previously failed to load.

---

## Common Troubleshooting (If Still Failing)

- **Check for IPv6 interference**: Some ISPs push carrier DNS over IPv6. Press **`Win + R`**, run **`ncpa.cpl`** → right-click the active adapter → **Properties** → temporarily uncheck **Internet Protocol Version 6 (TCP/IPv6)** → click **OK** → rerun `ipconfig /flushdns`.
- **Check VPN / proxy cache**: If using a VPN or proxy client, **disconnect and reconnect once** to refresh its internal DNS / TUN cache.
- **Restore default network settings**: Run `DNS-Fix.bat` above and choose **`3`**, or revert IPv4 properties in `ncpa.cpl` back to "Obtain DNS server address automatically".
