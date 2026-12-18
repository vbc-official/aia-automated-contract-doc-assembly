#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="468"
SKILL_SLUG="aia-automated-contract-doc-assembly"
REPO_URL="https://github.com/vbc-official/aia-automated-contract-doc-assembly.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Bộ mẫu tài liệu chuẩn (.docx / HTML)" "File Word hoặc HTML đã được Pháp chế duyệt, đánh dấu rõ các biến `{{ten_cong_ty}}`, bảng lặp `{{#items}}`."
  printf '  - %s: %s\n' "Nguồn dữ liệu đầu vào" "Google Form, Typeform, CRM Deal hoặc bảng Google Sheets."
  printf '  - %s: %s\n' "Quy tắc tính toán & Điều kiện hiển thị" "Công thức thuế VAT, chiết khấu, điều kiện hiện/ẩn điều khoản riêng (ví dụ thanh toán 1 lần vs trả góp)."
  printf '  - %s: %s\n' "Nơi lưu trữ & Kênh gửi" "Thư mục Google Drive theo tên khách hàng, link tải PDF hoặc đẩy qua nền tảng ký số."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] File mẫu DOCX/HTML đã gắn biến chuẩn hóa và khối điều kiện/vòng lặp bảng."
  printf '%s\n' "2. [ ] Hàm kiểm tra hợp lệ đầu vào và chuyển đổi số tiền thành chữ tiếng Việt chuẩn."
  printf '%s\n' "3. [ ] Luồng tự động trộn dữ liệu, quét sót biến `{{...}}` và xuất PDF khóa font."
  printf '%s\n' "4. [ ] Quy ước đặt tên file và cấu trúc thư mục lưu trữ tự động."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
