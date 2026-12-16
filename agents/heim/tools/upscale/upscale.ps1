# Upscales images with Real-ESRGAN (ncnn, Vulkan: runs on Intel, AMD and NVIDIA graphics),
# then scales the result to the target size with Lanczos. See tool.md beside this file.
#
#   powershell -File upscale.ps1 -In <folder or image> -Out <folder> [-Width 3840] [-Height 2160] [-Model realesrgan-x4plus]
#
# Safe to retry: an image whose output already exists is skipped.
param(
  [Parameter(Mandatory = $true)][string]$In,
  [Parameter(Mandatory = $true)][string]$Out,
  [int]$Width = 3840,
  [int]$Height = 2160,
  [string]$Model = "realesrgan-x4plus",
  [string]$Exe = "$env:USERPROFILE\.venvs\realesrgan\realesrgan-ncnn-vulkan.exe"
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Exe)) { Write-Error "Real-ESRGAN not found at $Exe. See tool.md, Setup."; exit 2 }
if (-not (Test-Path $In)) { Write-Error "Source not found: $In"; exit 2 }
New-Item -ItemType Directory -Force $Out | Out-Null

$files = if ((Get-Item $In).PSIsContainer) {
  Get-ChildItem $In -File | Where-Object { $_.Extension -match '^\.(png|jpe?g|webp)$' } | Sort-Object Name
} else { @(Get-Item $In) }

$i = 0
foreach ($f in $files) {
  $i++
  $dest = Join-Path $Out ($f.BaseName + ".png")
  if (Test-Path $dest) { Write-Output "[$i/$($files.Count)] $($f.Name): already done"; continue }
  $tmp = Join-Path $Out ($f.BaseName + ".x4.part.png")
  $sw = [Diagnostics.Stopwatch]::StartNew()
  # Real-ESRGAN writes its progress to stderr; Windows PowerShell 5.1 turns that into errors, so run it outside PowerShell's error handling
  $p = Start-Process -FilePath $Exe -ArgumentList @("-i", "`"$($f.FullName)`"", "-o", "`"$tmp`"", "-n", $Model, "-s", "4") -NoNewWindow -Wait -PassThru -RedirectStandardError (Join-Path $Out "realesrgan.log")
  if (-not (Test-Path $tmp)) { Write-Output "[$i/$($files.Count)] $($f.Name): Real-ESRGAN failed"; continue }
  $part = Join-Path $Out ($f.BaseName + ".part.png")
  ffmpeg -hide_banner -loglevel error -y -i $tmp -vf "scale=${Width}:${Height}:flags=lanczos" $part
  Remove-Item $tmp
  Move-Item $part $dest
  Write-Output ("[{0}/{1}] {2}: {3:N0} s" -f $i, $files.Count, $f.Name, $sw.Elapsed.TotalSeconds)
}
Write-Output "Done: $Out"
