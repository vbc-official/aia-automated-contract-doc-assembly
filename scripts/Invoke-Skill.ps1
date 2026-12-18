<#
.SYNOPSIS
PowerShell runner for standalone skill repository aia-automated-contract-doc-assembly.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aia-automated-contract-doc-assembly'
)

$ErrorActionPreference = 'Stop'
$SkillId = '468'
$SkillSlug = 'aia-automated-contract-doc-assembly'
$RepoUrl = 'https://github.com/vbc-official/aia-automated-contract-doc-assembly.git'

$RequiredInputs = @(
    @{ Field = 'Bộ mẫu tài liệu chuẩn (.docx / HTML)'; Detail = 'File Word hoặc HTML đã được Pháp chế duyệt, đánh dấu rõ các biến `{{ten_cong_ty}}`, bảng lặp `{{#items}}`.' },
    @{ Field = 'Nguồn dữ liệu đầu vào'; Detail = 'Google Form, Typeform, CRM Deal hoặc bảng Google Sheets.' },
    @{ Field = 'Quy tắc tính toán & Điều kiện hiển thị'; Detail = 'Công thức thuế VAT, chiết khấu, điều kiện hiện/ẩn điều khoản riêng (ví dụ thanh toán 1 lần vs trả góp).' },
    @{ Field = 'Nơi lưu trữ & Kênh gửi'; Detail = 'Thư mục Google Drive theo tên khách hàng, link tải PDF hoặc đẩy qua nền tảng ký số.' }
)
$Checklist = @(
    'File mẫu DOCX/HTML đã gắn biến chuẩn hóa và khối điều kiện/vòng lặp bảng.',
    'Hàm kiểm tra hợp lệ đầu vào và chuyển đổi số tiền thành chữ tiếng Việt chuẩn.',
    'Luồng tự động trộn dữ liệu, quét sót biến `{{...}}` và xuất PDF khóa font.',
    'Quy ước đặt tên file và cấu trúc thư mục lưu trữ tự động.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form'
            Category = 'AI Agent, Tự động hóa & BI Dữ liệu'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
