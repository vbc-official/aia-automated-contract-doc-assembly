#!/usr/bin/env python3
"""Python runner and input validator for aia-automated-contract-doc-assembly."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "468",
  "slug": "aia-automated-contract-doc-assembly",
  "title": "Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form",
  "description": "Xây dựng quy trình tự động tạo hợp đồng, phụ lục và báo giá chuẩn chỉnh từ dữ liệu form/CRM: kiểm tra tính hợp lệ đầu vào, đổi số tiền thành chữ tiếng Việt chuẩn xác, hỗ trợ bảng dòng hàng động, kiểm soát phiên bản mẫu và xuất PDF sẵn sàng ký số.",
  "category": "AI Agent, Tự động hóa & BI Dữ liệu",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Bộ mẫu tài liệu chuẩn (.docx / HTML)",
      "detail": "File Word hoặc HTML đã được Pháp chế duyệt, đánh dấu rõ các biến `{{ten_cong_ty}}`, bảng lặp `{{#items}}`."
    },
    {
      "field": "Nguồn dữ liệu đầu vào",
      "detail": "Google Form, Typeform, CRM Deal hoặc bảng Google Sheets."
    },
    {
      "field": "Quy tắc tính toán & Điều kiện hiển thị",
      "detail": "Công thức thuế VAT, chiết khấu, điều kiện hiện/ẩn điều khoản riêng (ví dụ thanh toán 1 lần vs trả góp)."
    },
    {
      "field": "Nơi lưu trữ & Kênh gửi",
      "detail": "Thư mục Google Drive theo tên khách hàng, link tải PDF hoặc đẩy qua nền tảng ký số."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Chuẩn hóa mẫu tài liệu và từ điển biến (Template Variables)",
      "actions": [
        "Rà soát mẫu Word/HTML, thay thế toàn bộ phần thông tin thay đổi bằng biến cú pháp thống nhất (ví dụ `{{buyer_tax_id}}`) và cấu trúc vòng lặp cho bảng sản phẩm/dịch vụ.",
        "Đặt số hiệu phiên bản mẫu (ví dụ `HD_DV_v2.4`) ở chân trang để dễ truy vết sau này."
      ]
    },
    {
      "stepTitle": "Kiểm tra hợp lệ dữ liệu đầu vào và tính toán bằng code",
      "actions": [
        "Kiểm tra đầy đủ trường bắt buộc (Tên pháp nhân, MST 10 hoặc 13 số, Người đại diện, Chức vụ, Tổng giá trị > 0); báo lỗi ngay nếu thiếu.",
        "Tính toàn bộ tiền trước thuế, tiền thuế VAT, tổng thanh toán và chạy hàm chuyển số thành chữ tiếng Việt bằng code thuần (tuyệt đối không dùng AI đoán chữ)."
      ]
    },
    {
      "stepTitle": "Trộn dữ liệu (Document Merge) và xử lý điều khoản điều kiện",
      "actions": [
        "Thực hiện trộn dữ liệu vào mẫu DOCX (qua docxtemplater / Google Docs API / Carbone) hoặc HTML-to-PDF.",
        "Áp dụng khối điều kiện để tự động ẩn/hiện các đoạn văn bản tùy theo gói dịch vụ hoặc phương thức thanh toán đã chọn."
      ]
    },
    {
      "stepTitle": "Hậu kiểm chống sót biến và xuất PDF chuẩn in ấn",
      "actions": [
        "Quét lại nội dung văn bản vừa trộn để đảm bảo không còn bất kỳ ký tự `{{` hay `}}` hoặc giá trị `undefined`/`null` nào sót lại.",
        "Chuyển đổi sang định dạng PDF khóa font (embed fonts) để không bị vỡ bảng hoặc nhảy trang khi mở trên thiết bị khác."
      ]
    },
    {
      "stepTitle": "Lưu trữ có cấu trúc và gửi thông báo duyệt/ký",
      "actions": [
        "Đặt tên file theo quy chuẩn `[YYYYMMDD]_[MaHD]_[TenKhachHang].pdf` và lưu vào đúng thư mục lưu trữ.",
        "Gửi file PDF bản nháp kèm bản tóm tắt thông số chính cho Sales/Pháp chế kiểm tra lần cuối trước khi gửi khách hàng."
      ]
    }
  ],
  "rules": [
    "Quy tắc Zero-Remaining-Template-Token: Regex `/\\{\\{|\\}\\}|undefined|null/i` trên tài liệu sau merge PHẢI trả về 0 kết quả khớp trước khi xuất PDF.",
    "Quy tắc Số thành chữ: Bắt buộc dùng thư viện thuật toán chuẩn tiếng Việt (ví dụ: 'Một trăm hai mươi lăm triệu đồng chẵn') để đảm bảo khớp tuyệt đối với con số.",
    "Tính bất biến điều khoản pháp lý: Các điều khoản phạt vi phạm, bất khả kháng, giải quyết tranh chấp phải giữ nguyên văn từ mẫu đã được Pháp chế duyệt."
  ],
  "pitfalls": [
    "Dùng LLM để viết lại cả hợp đồng từ đầu dẫn đến thiếu điều khoản bảo vệ công ty hoặc sai số tiền bằng chữ.",
    "Xuất file DOCX rồi gửi thẳng cho khách hàng làm lệch trang hoặc bị sửa nội dung ngoài ý muốn thay vì xuất PDF.",
    "Không kiểm tra dữ liệu đầu vào khiến hợp đồng xuất ra có chữ 'undefined' hoặc sót tên khách hàng của hợp đồng trước."
  ],
  "checklist": [
    "File mẫu DOCX/HTML đã gắn biến chuẩn hóa và khối điều kiện/vòng lặp bảng.",
    "Hàm kiểm tra hợp lệ đầu vào và chuyển đổi số tiền thành chữ tiếng Việt chuẩn.",
    "Luồng tự động trộn dữ liệu, quét sót biến `{{...}}` và xuất PDF khóa font.",
    "Quy ước đặt tên file và cấu trúc thư mục lưu trữ tự động."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
