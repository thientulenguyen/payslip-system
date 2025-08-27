import difflib

# Ánh xạ context_key → các alias có thể xuất hiện trong Excel
CONTEXT_MAP = {
    "msnv": ["MSNV", "Mã nhân viên"],
    "ho_ten": ["Họ và tên", "Ho va ten"],
    "chuc_vu": ["Chức vụ"],
    "bo_phan": ["Bộ phận"],
    "phong_ban": ["Phòng ban"],
    "gioi_tinh": ["Giới tính"],

    "ngay_vao_lam": ["Ngày vào làm"],
    "ton_phep": ["Tồn phép cuối tháng"],
    "muc_luong": ["Mức lương"],
    "muc_luong_theo_ngay_cong": ["Lương theo ngày công thực tế"],
    "ngay_cong_chuan": ["Chấm công - Công chuẩn"],
    "ngay_cong_huong_luong": ["Chấm công - Công hưởng lương"],
    "ngay_cong_tinh_com": ["Chấm công - Công PC cơm"],

    "luong_tang_ca": ["Tăng ca - Lương tăng ca"],
    "chuc_danh": ["Các khoản PC - Chức danh"],
    "cong_tac_phi": ["Các khoản PC - Công tác phí"],
    "chuyen_can": ["Các khoản PC - Chuyên cần"],
    "tong_phu_cap": [
        "Tăng ca - Lương tăng ca",
        "Các khoản PC - Chức danh",
        "Các khoản PC - Công tác phí",
        "Các khoản PC - Chuyên cần"
    ],

    "tong_thuong": ["Thưởng - Tổng thưởng"],
    "sinh_nhat": ["Thưởng - Sinh nhật"],
    "thuong_khac": ["Thưởng - Thưởng khác"],
    "tong_thu_nhap": ["Tổng thu nhập"],
    "thu_nhap_thuc_nhan": ["Lương thực nhận"],

    "bao_hiem": ["Bảo hiểm - Mức lương"],
    "muc_luong_co_ban": ["Bảo hiểm - Mức lương"],
    "so_nguoi_phu_thuoc": ["Bảo hiểm - Số người phụ thuộc"],
    "muc_giam_tru_gia_canh": ["Bảo hiểm - Mức giảm trừ gia cảnh"],

    "thu_nhap_tinh_thue": ["Thuế TNCN - Thu nhập tính thuế"],
    "thue_TNCN": ["Thuế TNCN - Thuế TNCN phải nộp"],
    "cong_tru_khac_tam_ung": ["Cộng / trừ khác Tạm ứng"],

    "pc_com": ["Các khoản thu nhập không chịu thuế - Cơm"],
    "gui_xe": ["Các khoản thu nhập không chịu thuế - Gửi xe"],
    "tong_pc_com_ca_xe": [
        "Các khoản thu nhập không chịu thuế - Cơm",
        "Các khoản thu nhập không chịu thuế - Gửi xe"
    ],

    "so_TK": ["Ngân hàng - SỐ TÀI KHOẢN"],
    "ngan_hang": [
        "Ngân hàng - NGÂN HÀNG NGOÀI HỆ THỐNG",  # ưu tiên 1
        "Ngân hàng - NGÂN HÀNG"                  # ưu tiên 2
    ],

    "email": [
        "Mail - EMAIL CTY",
        "Mail - EMAIL CTY.1",
        "Mail - EMAIL CTY.2",
        "Mail - EMAIL CTY.3",
        "Mail - EMAIL CTY.4",
        "Mail - EMAIL CTY.5"
    ]
}

def normalize(text: str) -> str:
    """Chuẩn hóa tên cột để so sánh gần đúng"""
    return str(text).strip().lower().replace("  ", " ").replace("_", " ")

def build_column_map(columns):
    """
    Tạo ánh xạ alias → tên cột thực tế (fuzzy matching).
    Cho phép tên cột sai nhẹ, dư khoảng trắng.
    """
    normalized_columns = {normalize(col): col for col in columns}
    col_map = {}

    for key, aliases in CONTEXT_MAP.items():
        for alias in aliases:
            norm_alias = normalize(alias)
            close_matches = difflib.get_close_matches(norm_alias, normalized_columns.keys(), n=1, cutoff=0.85)
            if close_matches:
                matched_col = normalized_columns[close_matches[0]]
                col_map[alias] = matched_col
                break

    return col_map

def extract_variable(context_key, row, col_map, default=""):
    """
    Trích xuất giá trị từ dòng dữ liệu theo context_key, ưu tiên alias có giá trị thực tế.
    """
    for alias in CONTEXT_MAP.get(context_key, []):
        actual_col = col_map.get(alias)
        if actual_col and actual_col in row:
            value = row.get(actual_col)
            if value not in [None, "", "nan"]:
                return value
    return default

