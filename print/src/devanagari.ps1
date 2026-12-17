# Renders a Devanagari line to a transparent PNG with Windows text shaping (Pillow here has no raqm).
# Usage: powershell -File devanagari.ps1 <out.png> <font-px> <hex-colour>   (text is read from devanagari.txt next to this script)
param([string]$Out, [int]$Size = 64, [string]$Hex = 'F0B89F')
Add-Type -AssemblyName System.Drawing
$text = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'devanagari.txt'), [Text.Encoding]::UTF8).Trim()
$font = New-Object System.Drawing.Font('Nirmala UI', $Size, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$bmp = New-Object System.Drawing.Bitmap(3000, [int]($Size * 2.5))   # cropped to the ink afterwards in Python
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAlias
$g.Clear([System.Drawing.Color]::Transparent)
$c = [System.Drawing.ColorTranslator]::FromHtml('#' + $Hex)
$g.DrawString($text, $font, (New-Object System.Drawing.SolidBrush($c)), [single]10, [single]10)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
