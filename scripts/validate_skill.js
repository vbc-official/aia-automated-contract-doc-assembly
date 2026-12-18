#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
