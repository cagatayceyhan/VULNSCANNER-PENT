@echo off
setlocal
title Ev Agim
:liste
cls
echo EV AGIM  -  Bilgisayarin gordugu IPv4 cihazlari
echo.
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; try { $n=0; $a=arp.exe -a; $ok=$LASTEXITCODE -eq 0; $rows=@(foreach($i in [Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces()){if($i.OperationalStatus -eq 'Up' -and $i.GetPhysicalAddress().GetAddressBytes().Length -eq 6){foreach($u in $i.GetIPProperties().UnicastAddresses){if($u.Address.AddressFamily -eq 'InterNetwork' -and $u.Address.IPAddressToString -notlike '169.254.*'){[pscustomobject]@{IP=$u.Address.IPAddressToString;MAC=([BitConverter]::ToString($i.GetPhysicalAddress().GetAddressBytes()).Replace('-',':')) ;Cihaz='Bu bilgisayar'}}}}}); foreach($line in $a){if($line -match '^\s*((?:\d{1,3}\.){3}\d{1,3})\s+((?:[a-f0-9]{2}-){5}[a-f0-9]{2})\s'){ $ip=$Matches[1]; $m=$Matches[2].ToUpper().Replace('-',':'); if(([Convert]::ToInt32($m.Substring(0,2),16) -band 1) -ne 0){continue}; $label=switch($m){'C4:47:4E:2A:87:1C' {'ON0070343030179 (Intel)'} '56:52:8D:6C:D8:B3' {'Aranan yerel MAC'} default {'Bilinmiyor'}}; $rows+=[pscustomobject]@{IP=$ip;MAC=$m;Cihaz=$label}; $n++ }}; $rows | Format-Table -AutoSize; if(!$ok){Write-Host 'Windows ARP listesini okuyamadi. Modem listesini kontrol et.' -ForegroundColor Yellow}elseif(!$n){Write-Host 'Onbellekte baska cihaz kaydi yok.'} } catch {Write-Host $_.Exception.Message}"
echo Bu liste eski kayitlar icerebilir ve tum cihazlari gostermeyebilir.
choice /c YK /n /m "[Y] Yenile    [K] Kapat  "
if errorlevel 2 exit /b
goto liste

