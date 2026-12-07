Add-Type -AssemblyName System.Drawing

$outDir = Join-Path (Split-Path -Parent $PSScriptRoot) "textures"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Save-Png($bmp, $name) {
    $path = Join-Path $outDir $name
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Host "[Tex] $name"
}

function Save-Jpg($bmp, $name, $quality=86) {
    $path = Join-Path $outDir $name
    $enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
    $ep = New-Object System.Drawing.Imaging.EncoderParameters(1)
    $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]$quality)
    $bmp.Save($path, $enc, $ep)
    $bmp.Dispose()
    Write-Host "[Tex] $name"
}

function Draw-StoneBrick($g, $w, $h, $baseR, $baseG, $baseB, $brickH=16, $brickW=54, $seed=42) {
    $rng = New-Object System.Random($seed)
    $g.Clear([System.Drawing.Color]::FromArgb($baseR, $baseG, $baseB))
    $mortar = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(48, 35, 30, 26), 1)
    for ($y = 0; $y -lt $h; $y += $brickH) {
        $rowIdx = [int]($y / $brickH)
        $off = if ($rowIdx % 2 -eq 0) { 0 } else { [int]($brickW / 2) }
        for ($x = -$brickW; $x -lt $w + $brickW; $x += $brickW) {
            $d = $rng.Next(-14, 15)
            $r = [Math]::Max(0, [Math]::Min(255, $baseR + $d))
            $gr = [Math]::Max(0, [Math]::Min(255, $baseG + $d))
            $b = [Math]::Max(0, [Math]::Min(255, $baseB + $d - 2))
            $br = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb($r, $gr, $b))
            $g.FillRectangle($br, $x + $off, $y, $brickW - 1, $brickH - 1)
            $br.Dispose()
        }
        $g.DrawLine($mortar, 0, $y, $w, $y)
    }
    $mortar.Dispose()
}

# 1. Solid Lingnan Warm Stone-Brick Masonry (for Library piers, C++ drum, Clock tower shafts, Gym piers)
$bmp = New-Object System.Drawing.Bitmap(512, 512)
$g = [System.Drawing.Graphics]::FromImage($bmp)
Draw-StoneBrick $g 512 512 178 168 156 14 48 101
$g.Dispose()
Save-Jpg $bmp "tex_stone_brick_solid.jpg" 88

# 2. Library Front Facade (matched to user photo 1: warm stone-brick + white border + golden '圖 書 館' + 12 dark recessed square windows)
$bmp = New-Object System.Drawing.Bitmap(1024, 680)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-StoneBrick $g 1024 680 184 173 159 14 46 202

# Subtle top cornice band
$brTop = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(214, 206, 195))
$g.FillRectangle($brTop, 0, 0, 1024, 18)
$brTop.Dispose()

# Recessed white horizontal & vertical frame lines around '圖 書 館' (matches photo 1!)
$penW = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(228, 224, 218), 4)
$g.DrawLine($penW, 24, 52, 1000, 52)
$penShadow = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(140, 72, 62, 52), 5)
$g.DrawLine($penShadow, 88, 222, 936, 222)
$penW.Dispose(); $penShadow.Dispose()

# Golden traditional calligraphy '圖  書  館'
$fontLib = New-Object System.Drawing.Font("KaiTi", 58, [System.Drawing.FontStyle]::Bold)
$sf = New-Object System.Drawing.StringFormat
$sf.Alignment = [System.Drawing.StringAlignment]::Center
$sf.LineAlignment = [System.Drawing.StringAlignment]::Center
$brSh = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(160, 48, 38, 24))
$brGold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 232, 192))
$g.DrawString("圖  書  館", $fontLib, $brSh, (New-Object System.Drawing.RectangleF(4, 94, 1024, 110)), $sf)
$g.DrawString("圖  書  館", $fontLib, $brGold, (New-Object System.Drawing.RectangleF(0, 90, 1024, 110)), $sf)
$fontLib.Dispose(); $brSh.Dispose(); $brGold.Dispose()

# 12 recessed dark square windows above the entrance canopy (exact count from photo 1!)
$brWinFrame = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(215, 208, 198))
$brWinDark = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(34, 48, 60))
for ($i = 0; $i -lt 12; $i++) {
    $wx = [int](42 + $i * 80.5)
    $wy = 416
    $g.FillRectangle($brWinFrame, $wx - 3, $wy - 3, 36, 36)
    $g.FillRectangle($brWinDark, $wx, $wy, 30, 30)
}
$brWinFrame.Dispose(); $brWinDark.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_library_front.jpg" 90

# 3. Gymnasium Upper Frieze (matched to user photo 2: warm stone-brick + silver '体  育  馆' + 9 recessed square windows)
$bmp = New-Object System.Drawing.Bitmap(1024, 320)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-StoneBrick $g 1024 320 176 165 150 14 48 303

$fontGym = New-Object System.Drawing.Font("Microsoft YaHei", 40, [System.Drawing.FontStyle]::Bold)
$brSh = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(150, 42, 36, 30))
$brSilv = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 247, 250))
$g.DrawString("体  育  馆", $fontGym, $brSh, (New-Object System.Drawing.RectangleF(3, 56, 1024, 90)), $sf)
$g.DrawString("体  育  馆", $fontGym, $brSilv, (New-Object System.Drawing.RectangleF(0, 52, 1024, 90)), $sf)
$fontGym.Dispose(); $brSh.Dispose(); $brSilv.Dispose()

# 9 recessed square windows below '体 育 馆'
$brWF = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(208, 200, 188))
$brWD = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(30, 44, 56))
for ($i = 0; $i -lt 9; $i++) {
    $wx = [int](72 + $i * 105)
    $wy = 195
    $g.FillRectangle($brWF, $wx - 3, $wy - 3, 40, 40)
    $g.FillRectangle($brWD, $wx, $wy, 34, 34)
}
$brWF.Dispose(); $brWD.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_gym_front.jpg" 90

# 4. Grandstand Motto Wall (matched to user photo 3: dark charcoal stone + crisp white '精 勤 博 学   学 以 致 用')
$bmp = New-Object System.Drawing.Bitmap(1024, 220)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-StoneBrick $g 1024 220 68 72 78 16 56 404

$fontMot = New-Object System.Drawing.Font("KaiTi", 54, [System.Drawing.FontStyle]::Bold)
$brW = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 248, 252))
$brMS = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(140, 15, 18, 22))
$g.DrawString("精 勤 博 学    学 以 致 用", $fontMot, $brMS, (New-Object System.Drawing.RectangleF(3, 53, 1024, 120)), $sf)
$g.DrawString("精 勤 博 学    学 以 致 用", $fontMot, $brW, (New-Object System.Drawing.RectangleF(0, 50, 1024, 120)), $sf)
$fontMot.Dispose(); $brW.Dispose(); $brMS.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_grandstand_motto.jpg" 90

# 5. Southeast Gate Sign Wall (1:1 matched to nuit_arch_14.jpg: warm weathered grey-beige Lingnan stone-brick + metallic silver '广东东软学院')
$bmp = New-Object System.Drawing.Bitmap(1024, 256)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-StoneBrick $g 1024 256 156 148 136 16 54 505

$fontGate = New-Object System.Drawing.Font("KaiTi", 78, [System.Drawing.FontStyle]::Bold)
$brGS = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(175, 42, 38, 34))
$brGW = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(244, 246, 248))
$g.DrawString("广 东 东 软 学 院", $fontGate, $brGS, (New-Object System.Drawing.RectangleF(5, 64, 1024, 140)), $sf)
$g.DrawString("广 东 东 软 学 院", $fontGate, $brGW, (New-Object System.Drawing.RectangleF(0, 58, 1024, 140)), $sf)
$fontGate.Dispose(); $brGS.Dispose(); $brGW.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_gate_sign.jpg" 90

# 6. 5-Court Rainbow Basketball Complex (matched to z18 tile_18_213369_113742.jpg: 5 east-west courts stacked north-south)
$bmp = New-Object System.Drawing.Bitmap(512, 2048)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.Clear([System.Drawing.Color]::FromArgb(132, 198, 232))

# Rainbow geometric paint blocks & pastel arcs
$br1 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(148, 208, 238))
$br2 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(250, 224, 152))
$br3 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(244, 196, 174))
$br4 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(156, 214, 192))
$br5 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(108, 156, 218))
$g.FillRectangle($br1, 0, 0, 512, 420)
$g.FillRectangle($br3, 0, 420, 512, 400)
$g.FillRectangle($br2, 0, 820, 512, 410)
$g.FillRectangle($br1, 0, 1230, 512, 400)
$g.FillRectangle($br4, 0, 1630, 512, 418)
$g.FillEllipse($br5, -90, 260, 480, 480)
$g.FillEllipse($br3, 130, 740, 480, 480)
$g.FillEllipse($br5, -60, 1320, 440, 440)
$g.FillEllipse($br2, 170, 1080, 380, 380)
$br1.Dispose(); $br2.Dispose(); $br3.Dispose(); $br4.Dispose(); $br5.Dispose()

# Crisp white basketball court lines for 5 stacked east-west courts
$penLine = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(248, 250, 252), 5)
$cellH = 2048.0 / 5.0
for ($i = 0; $i -lt 5; $i++) {
    $y0 = $i * $cellH + 22
    $y1 = ($i + 1) * $cellH - 22
    $ch = $y1 - $y0
    $x0 = 36
    $x1 = 512 - 36
    $cw = $x1 - $x0
    $cx = ($x0 + $x1) / 2.0
    $cy = ($y0 + $y1) / 2.0

    # Outer boundary + half-court line + center circle
    $g.DrawRectangle($penLine, $x0, $y0, $cw, $ch)
    $g.DrawLine($penLine, $cx, $y0, $cx, $y1)
    $g.DrawEllipse($penLine, $cx - 40, $cy - 40, 80, 80)

    # Left & right keys (paint) + free-throw circles + 3-point arcs
    $keyW = 104; $keyH = 106
    $g.DrawRectangle($penLine, $x0, $cy - $keyH/2, $keyW, $keyH)
    $g.DrawEllipse($penLine, $x0 + $keyW - 36, $cy - 36, 72, 72)
    $g.DrawArc($penLine, $x0 - 115, $cy - 135, 270, 270, -76, 152)

    $g.DrawRectangle($penLine, $x1 - $keyW, $cy - $keyH/2, $keyW, $keyH)
    $g.DrawEllipse($penLine, $x1 - $keyW - 36, $cy - 36, 72, 72)
    $g.DrawArc($penLine, $x1 - 155, $cy - 135, 270, 270, 104, 152)
}
$penLine.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_rainbow_courts.jpg" 90

# 7. Football Pitch Striped Turf + White Markings (matched to user photos 2 & 3!)
$bmp = New-Object System.Drawing.Bitmap(1024, 1536)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$stripeCount = 16
$stripeH = 1536.0 / $stripeCount
$brDark = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(46, 118, 52))
$brLight = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(74, 154, 66))
for ($i = 0; $i -lt $stripeCount; $i++) {
    $br = if ($i % 2 -eq 0) { $brDark } else { $brLight }
    $g.FillRectangle($br, 0, [int]($i * $stripeH), 1024, [int]($stripeH + 2))
}
$brDark.Dispose(); $brLight.Dispose()

$penF = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(245, 248, 245), 6)
$m = 56
$pw = 1024 - 2*$m
$ph = 1536 - 2*$m
$g.DrawRectangle($penF, $m, $m, $pw, $ph)
$g.DrawLine($penF, $m, 768, 1024 - $m, 768)
$g.DrawEllipse($penF, 512 - 120, 768 - 120, 240, 240)
# Top penalty box + 6-yard box
$g.DrawRectangle($penF, 512 - 240, $m, 480, 210)
$g.DrawRectangle($penF, 512 - 110, $m, 220, 75)
# Bottom penalty box + 6-yard box
$g.DrawRectangle($penF, 512 - 240, 1536 - $m - 210, 480, 210)
$g.DrawRectangle($penF, 512 - 110, 1536 - $m - 75, 220, 75)
$penF.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_football_pitch.jpg" 88

# 8. Architectural Facade Textures (1024x1024) for Blender + Web 100% Parity
function Make-FacadeTex($name, $wallRgb, $trimRgb, $winRgb, $cols, $rows, $style) {
    $w = 1024; $h = 1024
    $bmp = New-Object System.Drawing.Bitmap($w, $h)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    Draw-StoneBrick $g $w $h $wallRgb[0] $wallRgb[1] $wallRgb[2] 16 52 ($cols * 17 + $rows)

    $cw = $w / $cols; $rh = $h / $rows
    $brTrim = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb($trimRgb[0], $trimRgb[1], $trimRgb[2]))
    $brFrame = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(242, 244, 246))
    $brGlass1 = New-Object System.Drawing.Color
    $cTop = [System.Drawing.Color]::FromArgb($winRgb[0], $winRgb[1], $winRgb[2])
    $cBot = [System.Drawing.Color]::FromArgb([Math]::Max(0, $winRgb[0]-22), [Math]::Max(0, $winRgb[1]-22), [Math]::Max(0, $winRgb[2]-18))
    $penMul = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(180, 232, 240, 246), 2)

    for ($r = 0; $r -lt $rows; $r++) {
        $y = $r * $rh
        # White horizontal floor cornice band
        $g.FillRectangle($brTrim, 0, [int]$y, $w, 16)
        for ($c = 0; $c -lt $cols; $c++) {
            $x = $c * $cw
            $px = [int]($x + $cw * 0.14)
            $py = [int]($y + $rh * 0.20)
            $ww = [int]($cw * 0.72)
            $wh = [int]($rh * 0.64)
            $g.FillRectangle($brFrame, $px - 3, $py - 3, $ww + 6, $wh + 6)
            $lg = New-Object System.Drawing.Drawing2D.LinearGradientBrush((New-Object System.Drawing.Rectangle($px, $py, $ww, $wh)), $cTop, $cBot, 90)
            $g.FillRectangle($lg, $px, $py, $ww, $wh)
            $lg.Dispose()
            $g.DrawLine($penMul, $px + $ww/2, $py, $px + $ww/2, $py + $wh)
            $g.DrawLine($penMul, $px, $py + $wh*0.62, $px + $ww, $py + $wh*0.62)
            if ($style -eq "dorm") {
                # Balcony rail bar
                $g.FillRectangle($brTrim, $px - 2, [int]($py + $wh * 0.68), $ww + 4, 6)
            }
        }
    }
    $brTrim.Dispose(); $brFrame.Dispose(); $penMul.Dispose()
    $g.Dispose()
    Save-Jpg $bmp $name 86
}

# 8b. Upgraded Real Neusoft Town & J1-J4 Dorm Facade (1:1 matched to official bing_town_dorm_1.jpg: stone-brick piers + pure white balconies + dark vertical louvered AC grilles!)
$bmp = New-Object System.Drawing.Bitmap(1024, 1024)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.Clear([System.Drawing.Color]::FromArgb(242, 244, 246))
$cols = 4; $rows = 5; $cw = 1024 / $cols; $rh = 1024 / $rows
$brStone = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(172, 166, 154))
$brDarkLouv = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(62, 70, 78))
$brRecess = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(195, 202, 208))
$brWin = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(52, 72, 86))
$penLouv = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(110, 120, 130), 2)
$penRail = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(72, 80, 88), 3)
for ($c = 0; $c -lt $cols; $c++) {
    $x = $c * $cw
    # Vertical warm stone-brick structural pier on left of each bay
    $g.FillRectangle($brStone, [int]$x, 0, 38, 1024)
    # Dark charcoal vertical louvered AC grille strip in center of bay
    $gx = [int]($x + $cw * 0.44)
    $g.FillRectangle($brDarkLouv, $gx, 0, 34, 1024)
    for ($ly = 6; $ly -lt 1024; $ly += 10) { $g.DrawLine($penLouv, $gx + 3, $ly, $gx + 31, $ly) }
}
for ($r = 0; $r -lt $rows; $r++) {
    $y = $r * $rh
    # Stone-brick horizontal belt across top floor band
    if ($r -eq 0) { $g.FillRectangle($brStone, 0, [int]$y, 1024, 34) }
    for ($c = 0; $c -lt $cols; $c++) {
        $x = $c * $cw
        # Left & right white recessed balconies flanking the dark AC louver
        $b1x = [int]($x + 42); $b1w = [int]($cw * 0.44 - 46)
        $b2x = [int]($x + $cw * 0.44 + 38); $b2w = [int]($cw * 0.56 - 42)
        foreach ($bx in @(@($b1x, $b1w), @($b2x, $b2w))) {
            $g.FillRectangle($brRecess, $bx[0], [int]($y + 24), $bx[1], [int]($rh - 42))
            $g.FillRectangle($brWin, $bx[0] + 10, [int]($y + 34), $bx[1] - 20, [int]($rh - 96))
            # Balcony railing
            $ry = [int]($y + $rh - 62)
            $g.DrawRectangle($penRail, $bx[0] + 2, $ry, $bx[1] - 4, 40)
            for ($rx = $bx[0] + 10; $rx -lt $bx[0] + $bx[1] - 6; $rx += 10) { $g.DrawLine($penRail, $rx, $ry, $rx, $ry + 40) }
        }
    }
}
$brStone.Dispose(); $brDarkLouv.Dispose(); $brRecess.Dispose(); $brWin.Dispose(); $penLouv.Dispose(); $penRail.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_facade_dorm_stone.jpg" 88

# 8c. Real Administration Building Cream-Stucco + Green-Tinted Glass Facade (1:1 matched to bing_admin_2.jpg!)
$bmp = New-Object System.Drawing.Bitmap(1024, 512)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(232, 228, 212))
$penBlue = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(92, 138, 178), 4)
$brGlass = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(52, 118, 92))
$brFrame = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(242, 240, 232))
$penMul = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(215, 224, 218), 3)
for ($r = 0; $r -lt 2; $r++) {
    $y = $r * 256
    $g.DrawLine($penBlue, 0, $y + 18, 1024, $y + 18)
    $g.DrawLine($penBlue, 0, $y + 28, 1024, $y + 28)
    for ($c = 0; $c -lt 4; $c++) {
        $wx = [int]($c * 256 + 26); $wy = [int]($y + 48); $ww = 204; $wh = 176
        $g.FillRectangle($brFrame, $wx - 4, $wy - 4, $ww + 8, $wh + 8)
        $g.FillRectangle($brGlass, $wx, $wy, $ww, $wh)
        $g.DrawLine($penMul, $wx + $ww/3, $wy, $wx + $ww/3, $wy + $wh)
        $g.DrawLine($penMul, $wx + 2*$ww/3, $wy, $wx + 2*$ww/3, $wy + $wh)
        $g.DrawLine($penMul, $wx, $wy + $wh*0.65, $wx + $ww, $wy + $wh*0.65)
    }
}
$penBlue.Dispose(); $brGlass.Dispose(); $brFrame.Dispose(); $penMul.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_facade_admin_cream.jpg" 88

# 8d. Real Foshan Metro Line 3 Nanhai University Town Station Header Sign (1:1 matched to bing_metro_1.jpg!)
$bmp = New-Object System.Drawing.Bitmap(1024, 160)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([System.Drawing.Color]::FromArgb(36, 40, 46))
$brRed = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(186, 28, 52))
$brBlue = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(26, 98, 178))
$brW = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(245, 248, 252))
$g.FillRectangle($brRed, 0, 0, 1024, 10)
$g.FillRectangle($brRed, 0, 150, 1024, 10)
$g.FillRectangle($brBlue, 610, 44, 118, 72)
$fM = New-Object System.Drawing.Font("Microsoft YaHei", 36, [System.Drawing.FontStyle]::Bold)
$fS = New-Object System.Drawing.Font("Microsoft YaHei", 20, [System.Drawing.FontStyle]::Bold)
$sfL = New-Object System.Drawing.StringFormat; $sfL.Alignment = [System.Drawing.StringAlignment]::Near; $sfL.LineAlignment = [System.Drawing.StringAlignment]::Center
$g.DrawString("佛山地铁", $fS, $brRed, (New-Object System.Drawing.RectangleF(32, 34, 150, 92)), $sfL)
$g.DrawString("南海大学城站  F3 37", $fM, $brW, (New-Object System.Drawing.RectangleF(180, 30, 440, 100)), $sfL)
$g.DrawString("3号线", $fS, $brW, (New-Object System.Drawing.RectangleF(626, 44, 100, 72)), $sfL)
$g.DrawString("入口 Entrance", $fM, $brW, (New-Object System.Drawing.RectangleF(748, 30, 260, 100)), $sfL)
$fM.Dispose(); $fS.Dispose(); $brRed.Dispose(); $brBlue.Dispose(); $brW.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_metro_header.jpg" 90

# 8e. Real Neusoft Town 1-25 Dorm Facade (1:1 matched to nuit_aerial_04.jpg & 05.jpg: clean light-grey/off-white stucco + white balconies!)
$bmp = New-Object System.Drawing.Bitmap(1024, 1024)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(228, 228, 226))
$brBelt = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(242, 242, 240))
$brRec = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(164, 172, 178))
$brWin = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(62, 78, 92))
$penR = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(236, 238, 240), 4)
for ($r = 0; $r -lt 6; $r++) {
    $y = [int]($r * 170.6)
    $g.FillRectangle($brBelt, 0, $y, 1024, 26)
    for ($c = 0; $c -lt 6; $c++) {
        $x = [int]($c * 170.6)
        $g.FillRectangle($brRec, $x + 14, $y + 32, 142, 118)
        $g.FillRectangle($brWin, $x + 26, $y + 42, 118, 72)
        $g.DrawRectangle($penR, $x + 18, $y + 106, 134, 40)
    }
}
$brBelt.Dispose(); $brRec.Dispose(); $brWin.Dispose(); $penR.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_facade_town_light.jpg" 88

# 8f. Real A/B Building White Stucco + Slate-Blue Accent Bands + Green Glass (1:1 matched to user Photo 795_2.png!)
$bmp = New-Object System.Drawing.Bitmap(1024, 1024)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(240, 242, 238))
$brBlue = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(68, 104, 138))
$brLav = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(182, 178, 200))
$brGlass = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(62, 128, 122))
$brW = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(246, 248, 248))
# Signature slate-blue top & bottom horizontal architectural bands (795_2.png!)
$g.FillRectangle($brBlue, 0, 0, 1024, 72)
$g.FillRectangle($brLav, 0, 72, 1024, 24)
$g.FillRectangle($brBlue, 0, 820, 1024, 204)
for ($r = 0; $r -lt 3; $r++) {
    $y = 120 + $r * 230
    $g.FillRectangle($brLav, 0, $y, 1024, 14)
    for ($c = 0; $c -lt 6; $c++) {
        $wx = [int]($c * 170.6 + 18); $wy = $y + 34; $ww = 134; $wh = 148
        $g.FillRectangle($brW, $wx - 3, $wy - 3, $ww + 6, $wh + 6)
        $g.FillRectangle($brGlass, $wx, $wy, $ww, $wh)
    }
}
$brBlue.Dispose(); $brLav.Dispose(); $brGlass.Dispose(); $brW.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_facade_ab_cream.jpg" 88

# 8g. Real Canteen 1 ('东软学一食堂') Front Facade (1:1 matched to user Photo 801_2.png: terracotta red-brick + white vertical roof louvers + ribbon windows + bronze entrance!)
$bmp = New-Object System.Drawing.Bitmap(1024, 768)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-StoneBrick $g 1024 768 184 98 68 14 48 808
$brConc = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(214, 218, 222))
$g.FillRectangle($brConc, 0, 0, 62, 768)
$g.FillRectangle($brConc, 962, 0, 62, 768)
# White top overhanging fascia + vertical white louver colonnade (801_2.png!)
$brDarkRec = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(52, 58, 64))
$g.FillRectangle($brConc, 0, 0, 1024, 52)
$g.FillRectangle($brDarkRec, 62, 52, 900, 96)
for ($lx = 86; $lx -lt 950; $lx += 48) { $g.FillRectangle($brConc, $lx, 52, 16, 96) }
# Red-white rooftop sign text '东软学一食堂'
$fC1 = New-Object System.Drawing.Font("Microsoft YaHei", 32, [System.Drawing.FontStyle]::Bold)
$brRedSign = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(196, 38, 48))
$g.DrawString("东 软 学 一 食 堂", $fC1, $brRedSign, (New-Object System.Drawing.RectangleF(0, 4, 1024, 46)), $sf)
# Ribbon clerestory windows + right dining window
$brWinF = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(66, 76, 86))
$brWinG = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(88, 134, 164))
$g.FillRectangle($brWinF, 68, 210, 480, 34); $g.FillRectangle($brWinG, 74, 215, 468, 24)
$g.FillRectangle($brWinF, 68, 360, 480, 34); $g.FillRectangle($brWinG, 74, 365, 468, 24)
$g.FillRectangle($brWinF, 640, 210, 260, 135); $g.FillRectangle($brWinG, 648, 218, 244, 119)
# Lower-left bronze entrance + right open concrete stair bay
$brBrz = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(158, 108, 64))
$g.FillRectangle($brBrz, 68, 505, 490, 263)
$g.FillRectangle($brWinG, 118, 560, 380, 188)
$brBay = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(142, 148, 154))
$g.FillRectangle($brBay, 620, 370, 310, 398)
$brConc.Dispose(); $brDarkRec.Dispose(); $fC1.Dispose(); $brRedSign.Dispose(); $brWinF.Dispose(); $brWinG.Dispose(); $brBrz.Dispose(); $brBay.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_canteen1_front.jpg" 90

# 8i. Authentic Teaching Building Portico Signs (1:1 matched to user Photos 790_2, 791_2, 793_2, 794_2, 800_2!)
function Make-StoneSignTex($name, $txt, $bgR, $bgG, $bgB, $txtR, $txtG, $txtB, $fontSize=64) {
    $bmp = New-Object System.Drawing.Bitmap(512, 192)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    Draw-StoneBrick $g 512 192 $bgR $bgG $bgB 14 44 ($fontSize * 7)
    $f = New-Object System.Drawing.Font("Microsoft YaHei", $fontSize, [System.Drawing.FontStyle]::Bold)
    $brS = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(150, 30, 30, 30))
    $brT = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb($txtR, $txtG, $txtB))
    $g.DrawString($txt, $f, $brS, (New-Object System.Drawing.RectangleF(3, 35, 512, 128)), $sf)
    $g.DrawString($txt, $f, $brT, (New-Object System.Drawing.RectangleF(0, 32, 512, 128)), $sf)
    $f.Dispose(); $brS.Dispose(); $brT.Dispose()
    $g.Dispose()
    Save-Jpg $bmp $name 90
}
Make-StoneSignTex "tex_sign_go.jpg"       "Go"       176 168 156 248 250 252 72
Make-StoneSignTex "tex_sign_html.jpg"     "HTML"     176 168 156 248 250 252 64
Make-StoneSignTex "tex_sign_delphi.jpg"   "DELPHI"   176 168 156 248 250 252 54
Make-StoneSignTex "tex_sign_canteen4.jpg" "学 四 饭 堂" 176 168 156 248 250 252 48

# 18MALL Blue Rooftop Signage Band (matched to user Photo 800_2.png!)
$bmp = New-Object System.Drawing.Bitmap(1024, 160)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
$g.Clear([System.Drawing.Color]::FromArgb(242, 240, 232))
$f18 = New-Object System.Drawing.Font("Microsoft YaHei", 44, [System.Drawing.FontStyle]::Bold)
$br18 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(28, 86, 164))
$g.DrawString("国家级众创空间  创业 18 MALL", $f18, $br18, (New-Object System.Drawing.RectangleF(0, 24, 1024, 112)), $sf)
$f18.Dispose(); $br18.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_sign_18mall.jpg" 90

# 8j. Photorealistic Main Campus Stone-Brick Pilaster + Dark Charcoal Spandrel Facade (1:1 matched to Photos 790_2, 791_2, 793_2!)
$bmp = New-Object System.Drawing.Bitmap(1024, 1024)
$g = [System.Drawing.Graphics]::FromImage($bmp)
Draw-StoneBrick $g 1024 1024 176 168 154 14 48 909
$cols = 6; $rows = 4; $cw = 1024 / $cols; $rh = 1024 / $rows
$brSpandrel = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(74, 82, 88))
$brGlass = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(52, 86, 106))
$brFrame = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(44, 52, 58))
$brWhite = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(242, 244, 246))
$penMul = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(165, 200, 215, 224), 2)
$g.FillRectangle($brWhite, 0, 0, 1024, 22)
for ($c = 0; $c -lt $cols; $c++) {
    $x = [int]($c * $cw)
    # Dark charcoal-grey vertical spandrel bay flanked by warm stone-brick pilasters (790_2.png & 793_2.png!)
    $bx = $x + 26; $bw = [int]($cw - 52)
    $g.FillRectangle($brSpandrel, $bx, 28, $bw, 996)
    for ($r = 0; $r -lt $rows; $r++) {
        $wy = [int](36 + $r * $rh + 28)
        $wh = [int]($rh * 0.56)
        $g.FillRectangle($brFrame, $bx + 2, $wy - 3, $bw - 4, $wh + 6)
        $g.FillRectangle($brGlass, $bx + 6, $wy, $bw - 12, $wh)
        $g.DrawLine($penMul, $bx + $bw/2, $wy, $bx + $bw/2, $wy + $wh)
        $g.DrawLine($penMul, $bx + 6, $wy + $wh*0.65, $bx + $bw - 6, $wy + $wh*0.65)
    }
}
$brSpandrel.Dispose(); $brGlass.Dispose(); $brFrame.Dispose(); $brWhite.Dispose(); $penMul.Dispose()
$g.Dispose()
Save-Jpg $bmp "tex_facade_library_stone.jpg" 88
Make-FacadeTex "tex_facade_modern_grey.jpg"   @(206,208,210) @(246,248,250) @(62,114,154) 7 6 "modern"
Make-FacadeTex "tex_facade_warm_grey.jpg"     @(186,178,166) @(242,240,236) @(66,116,152) 6 5 "stone"
Make-FacadeTex "tex_facade_red_wing.jpg"      @(168,122,102) @(242,238,232) @(64,112,148) 6 5 "stone"

# 9. Roof Tile & Standing-Seam Textures (512x512)
function Make-RoofTex($name, $baseRgb, $seamRgb, $step=24) {
    $bmp = New-Object System.Drawing.Bitmap(512, 512)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::FromArgb($baseRgb[0], $baseRgb[1], $baseRgb[2]))
    $pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb($seamRgb[0], $seamRgb[1], $seamRgb[2]), 2)
    for ($x = 0; $x -lt 512; $x += $step) { $g.DrawLine($pen, $x, 0, $x, 512) }
    $pen2 = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(45, 255, 255, 255), 1)
    for ($y = 0; $y -lt 512; $y += ($step * 2)) { $g.DrawLine($pen2, 0, $y, 512, $y) }
    $pen.Dispose(); $pen2.Dispose()
    $g.Dispose()
    Save-Jpg $bmp $name 85
}

Make-RoofTex "tex_roof_charcoal.jpg"   @(74, 80, 88)    @(52, 58, 66)    20
Make-RoofTex "tex_roof_blue_slate.jpg" @(66, 86, 108)   @(46, 62, 82)    20
Make-RoofTex "tex_roof_real_red.jpg"   @(152, 74, 62)   @(118, 52, 42)   22
Make-RoofTex "tex_roof_concrete.jpg"   @(178, 176, 172) @(156, 154, 150) 48
Make-RoofTex "tex_roof_beige.jpg"      @(196, 188, 176) @(172, 164, 152) 44

Write-Host "All campus PBR & signage textures generated in $outDir"
