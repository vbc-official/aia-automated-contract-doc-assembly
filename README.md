# Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form

> **Nhóm chuyên môn:** AI Agent, Tự động hóa & BI Dữ liệu | **Kho độc lập:** `vbc-official/aia-automated-contract-doc-assembly` | **Giấy phép:** MIT

Xây dựng quy trình tự động tạo hợp đồng, phụ lục và báo giá chuẩn chỉnh từ dữ liệu form/CRM: kiểm tra tính hợp lệ đầu vào, đổi số tiền thành chữ tiếng Việt chuẩn xác, hỗ trợ bảng dòng hàng động, kiểm soát phiên bản mẫu và xuất PDF sẵn sàng ký số.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Nhân viên Sales/Pháp chế mất 30-45 phút mỗi hợp đồng để copy-paste tên công ty, MST, địa chỉ, bảng giá vào file Word, rất dễ sai sót sót tên khách hàng cũ.
- Cần xuất nhanh báo giá hoặc hợp đồng PDF chuyên nghiệp ngay sau khi khách hàng điền form hoặc chuyển trạng thái Deal trên CRM.
- Doanh nghiệp có nhiều mẫu hợp đồng khác nhau (dịch vụ, mua bán, NDA) cần quản lý tập trung một bản mẫu chuẩn duy nhất.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `aia-automated-contract-doc-assembly` để thực hiện: Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Tự động điền mẫu hợp đồng, báo giá và xuất PDF từ dữ liệu form."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Nguyên tắc toàn vẹn văn bản pháp lý: chỉ điền giá trị vào các biến giữ chỗ đã phê duyệt, không dùng LLM viết lại tự do các điều khoản pháp lý cố định.
- Chuẩn trình bày văn bản và chứng từ tại Việt Nam: số tiền bằng số phân cách hàng nghìn đúng chuẩn, số tiền bằng chữ tiếng Việt chính xác 100% và đồng bộ ngày/tháng/năm.
- Quy trình kiểm soát trước khi gửi (Pre-send Verification): không xuất file nếu thiếu trường bắt buộc hoặc lỗi render biến `{{...}}`.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Bộ mẫu tài liệu chuẩn (.docx / HTML)** | File Word hoặc HTML đã được Pháp chế duyệt, đánh dấu rõ các biến `{{ten_cong_ty}}`, bảng lặp `{{#items}}`. |
| **Nguồn dữ liệu đầu vào** | Google Form, Typeform, CRM Deal hoặc bảng Google Sheets. |
| **Quy tắc tính toán & Điều kiện hiển thị** | Công thức thuế VAT, chiết khấu, điều kiện hiện/ẩn điều khoản riêng (ví dụ thanh toán 1 lần vs trả góp). |
| **Nơi lưu trữ & Kênh gửi** | Thư mục Google Drive theo tên khách hàng, link tải PDF hoặc đẩy qua nền tảng ký số. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Bộ mẫu tài liệu chuẩn (.docx / HTML)": "<File Word hoặc HTML đã được Pháp chế duyệt, đánh>",
  "Nguồn dữ liệu đầu vào": "<Google Form, Typeform, CRM Deal hoặc bảng Google>",
  "Quy tắc tính toán & Điều kiện hiển thị": "<Công thức thuế VAT, chiết khấu, điều kiện hiện/ẩ>",
  "Nơi lưu trữ & Kênh gửi": "<Thư mục Google Drive theo tên khách hàng, link t>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Chuẩn hóa mẫu tài liệu và từ điển biến (Template Variables)
  - Rà soát mẫu Word/HTML, thay thế toàn bộ phần thông tin thay đổi bằng biến cú pháp thống nhất (ví dụ `{{buyer_tax_id}}`) và cấu trúc vòng lặp cho bảng sản phẩm/dịch vụ.
  - Đặt số hiệu phiên bản mẫu (ví dụ `HD_DV_v2.4`) ở chân trang để dễ truy vết sau này.

### Bước 2: Kiểm tra hợp lệ dữ liệu đầu vào và tính toán bằng code
  - Kiểm tra đầy đủ trường bắt buộc (Tên pháp nhân, MST 10 hoặc 13 số, Người đại diện, Chức vụ, Tổng giá trị > 0); báo lỗi ngay nếu thiếu.
  - Tính toàn bộ tiền trước thuế, tiền thuế VAT, tổng thanh toán và chạy hàm chuyển số thành chữ tiếng Việt bằng code thuần (tuyệt đối không dùng AI đoán chữ).

### Bước 3: Trộn dữ liệu (Document Merge) và xử lý điều khoản điều kiện
  - Thực hiện trộn dữ liệu vào mẫu DOCX (qua docxtemplater / Google Docs API / Carbone) hoặc HTML-to-PDF.
  - Áp dụng khối điều kiện để tự động ẩn/hiện các đoạn văn bản tùy theo gói dịch vụ hoặc phương thức thanh toán đã chọn.

### Bước 4: Hậu kiểm chống sót biến và xuất PDF chuẩn in ấn
  - Quét lại nội dung văn bản vừa trộn để đảm bảo không còn bất kỳ ký tự `{{` hay `}}` hoặc giá trị `undefined`/`null` nào sót lại.
  - Chuyển đổi sang định dạng PDF khóa font (embed fonts) để không bị vỡ bảng hoặc nhảy trang khi mở trên thiết bị khác.

### Bước 5: Lưu trữ có cấu trúc và gửi thông báo duyệt/ký
  - Đặt tên file theo quy chuẩn `[YYYYMMDD]_[MaHD]_[TenKhachHang].pdf` và lưu vào đúng thư mục lưu trữ.
  - Gửi file PDF bản nháp kèm bản tóm tắt thông số chính cho Sales/Pháp chế kiểm tra lần cuối trước khi gửi khách hàng.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Quy tắc Zero-Remaining-Template-Token: Regex `/\{\{|\}\}|undefined|null/i` trên tài liệu sau merge PHẢI trả về 0 kết quả khớp trước khi xuất PDF.
- Quy tắc Số thành chữ: Bắt buộc dùng thư viện thuật toán chuẩn tiếng Việt (ví dụ: 'Một trăm hai mươi lăm triệu đồng chẵn') để đảm bảo khớp tuyệt đối với con số.
- Tính bất biến điều khoản pháp lý: Các điều khoản phạt vi phạm, bất khả kháng, giải quyết tranh chấp phải giữ nguyên văn từ mẫu đã được Pháp chế duyệt.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Dùng LLM để viết lại cả hợp đồng từ đầu dẫn đến thiếu điều khoản bảo vệ công ty hoặc sai số tiền bằng chữ.
- [!] Xuất file DOCX rồi gửi thẳng cho khách hàng làm lệch trang hoặc bị sửa nội dung ngoài ý muốn thay vì xuất PDF.
- [!] Không kiểm tra dữ liệu đầu vào khiến hợp đồng xuất ra có chữ 'undefined' hoặc sót tên khách hàng của hợp đồng trước.

### Checklist đầu ra bắt buộc
- [ ] File mẫu DOCX/HTML đã gắn biến chuẩn hóa và khối điều kiện/vòng lặp bảng.
- [ ] Hàm kiểm tra hợp lệ đầu vào và chuyển đổi số tiền thành chữ tiếng Việt chuẩn.
- [ ] Luồng tự động trộn dữ liệu, quét sót biến `{{...}}` và xuất PDF khóa font.
- [ ] Quy ước đặt tên file và cấu trúc thư mục lưu trữ tự động.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/aia-automated-contract-doc-assembly.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\aia-automated-contract-doc-assembly` (Windows) hoặc `~/.gemini/config/plugins/aia-automated-contract-doc-assembly` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/aia-automated-contract-doc-assembly/` vào `.agents/skills/aia-automated-contract-doc-assembly` hoặc `.claude/skills/aia-automated-contract-doc-assembly`.

### Cấu trúc tệp trong Repository
```text
aia-automated-contract-doc-assembly/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/aia-automated-contract-doc-assembly/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
