param([switch]$Trust)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$certDir = Join-Path (Get-Location) '.certs'
New-Item -ItemType Directory -Force -Path $certDir | Out-Null
$addresses = @(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^(127|169\.254)' } | Select-Object -ExpandProperty IPAddress)
$sans = @('DNS=localhost', 'IPAddress=127.0.0.1') + @($addresses | ForEach-Object { "IPAddress=$_" })
$root = New-SelfSignedCertificate -Type Custom -Subject 'CN=Masshtab Local Development CA' -KeyAlgorithm RSA -KeyLength 2048 -HashAlgorithm SHA256 -KeyUsage CertSign,CRLSign,DigitalSignature -KeyExportPolicy NonExportable -CertStoreLocation 'Cert:\CurrentUser\My' -TextExtension @('2.5.29.19={critical}{text}ca=1&pathlength=0') -NotAfter (Get-Date).AddYears(2)
$leaf = New-SelfSignedCertificate -Type Custom -Subject 'CN=localhost' -Signer $root -KeyAlgorithm RSA -KeyLength 2048 -HashAlgorithm SHA256 -KeyExportPolicy Exportable -CertStoreLocation 'Cert:\CurrentUser\My' -TextExtension @("2.5.29.17={text}$($sans -join '&')", '2.5.29.37={text}1.3.6.1.5.5.7.3.1', '2.5.29.19={critical}{text}ca=0') -NotAfter (Get-Date).AddMonths(6)
$password = [guid]::NewGuid().ToString('N')
$password | Set-Content (Join-Path $certDir 'password.txt') -Encoding ascii
Export-PfxCertificate -Cert $leaf -FilePath (Join-Path $certDir 'costs-server.pfx') -Password (ConvertTo-SecureString $password -AsPlainText -Force) | Out-Null
Export-Certificate -Cert $root -FilePath (Join-Path $certDir 'costs-root-ca.cer') | Out-Null
if ($Trust) { Import-Certificate -FilePath (Join-Path $certDir 'costs-root-ca.cer') -CertStoreLocation 'Cert:\CurrentUser\Root' | Out-Null }
Write-Output 'HTTPS ready. Copy only costs-root-ca.cer to the phone.'
foreach ($ip in $addresses) { Write-Output "https://${ip}:3443/costs" }
