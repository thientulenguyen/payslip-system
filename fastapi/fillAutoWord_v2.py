import pandas as pd
from context_mapper import extract_variable, build_column_map
from testHeader_v2 import read_clean_excel
from utils import (
    format_number_float_with_parentheses,
    clean_bank_number,
    safe_get_sum,
    format_integer,
    format_number,
    is_blank,
)

def extract_payslip_variables_from_stream(file_path: str) -> list:
    df_Bl = read_clean_excel(file_path, sheet_name="Bang luong", header_rows=[3, 4])
    col_map = build_column_map(df_Bl.columns)

    results = []

    for ma_nv in df_Bl["MSNV"].unique():
        try:
            if pd.isna(ma_nv) or str(ma_nv).strip() == "":
                continue
            row_nv_list = df_Bl[df_Bl["MSNV"] == ma_nv]
            if row_nv_list.empty:
                continue
            row_nv = df_Bl[df_Bl["MSNV"] == ma_nv].iloc[0]

            # Tạo context linh hoạt dựa trên ánh xạ context key → cột thực tế
            context = {
                "msnv": extract_variable("msnv", row_nv, col_map),
                "ho_ten": extract_variable("ho_ten", row_nv, col_map),
                "chuc_vu": extract_variable("chuc_vu", row_nv, col_map),
                "bo_phan": extract_variable("bo_phan", row_nv, col_map),
                "phong_ban": extract_variable("phong_ban", row_nv, col_map),
                "gioi_tinh": extract_variable("gioi_tinh", row_nv, col_map),
                "ngay_vao_lam": format_number(extract_variable("ngay_vao_lam", row_nv, col_map)),
                "ngay_cong_chuan": format_number_float_with_parentheses(extract_variable("ngay_cong_chuan", row_nv, col_map)),
                "ngay_cong_huong_luong": format_number_float_with_parentheses(extract_variable("ngay_cong_huong_luong", row_nv, col_map)),
                "ngay_cong_tinh_com": format_number_float_with_parentheses(extract_variable("ngay_cong_tinh_com", row_nv, col_map)),
                "ton_phep": format_number_float_with_parentheses(extract_variable("ton_phep", row_nv, col_map)),
                "so_TK": clean_bank_number(extract_variable("so_TK", row_nv, col_map)),
                "ngan_hang": extract_variable("ngan_hang", row_nv, col_map),
                "tong_thu_nhap": format_number(extract_variable("tong_thu_nhap", row_nv, col_map, 0)),
                "muc_luong": format_number(extract_variable("muc_luong", row_nv, col_map, 0)),
                "muc_luong_theo_ngay_cong": format_number(extract_variable("muc_luong_theo_ngay_cong", row_nv, col_map, 0)),
                "tong_phu_cap": format_number(safe_get_sum(
                    extract_variable("luong_tang_ca", row_nv, col_map, 0),
                    extract_variable("chuc_danh", row_nv, col_map, 0),
                    extract_variable("cong_tac_phi", row_nv, col_map, 0),
                    extract_variable("chuyen_can", row_nv, col_map, 0),
                    extract_variable("pc_com", row_nv, col_map, 0),
                    extract_variable("gui_xe", row_nv, col_map, 0)
                )),
                "luong_tang_ca": format_number(extract_variable("luong_tang_ca", row_nv, col_map, 0)),
                "chuc_danh": format_number(extract_variable("chuc_danh", row_nv, col_map, 0)),
                "cong_tac_phi": format_number(extract_variable("cong_tac_phi", row_nv, col_map, 0)),
                "chuyen_can": format_number(extract_variable("chuyen_can", row_nv, col_map, 0)),
                "pc_com": format_number(extract_variable("pc_com", row_nv, col_map, 0)),
                "gui_xe": format_number(extract_variable("gui_xe", row_nv, col_map, 0)),
                "tong_thuong": format_number(extract_variable("tong_thuong", row_nv, col_map, 0)),
                "sinh_nhat": format_number(extract_variable("sinh_nhat", row_nv, col_map, 0)),
                "thuong_khac": format_number(extract_variable("thuong_khac", row_nv, col_map, 0)),
                "bao_hiem": format_number(
                    extract_variable("bao_hiem", row_nv, col_map, 0) * 0.105
                ),
                "muc_luong_co_ban": format_number(extract_variable("muc_luong_co_ban", row_nv, col_map, 0)),
                "thue_TNCN": format_number(extract_variable("thue_TNCN", row_nv, col_map, 0)),
                "so_nguoi_phu_thuoc": format_integer(extract_variable("so_nguoi_phu_thuoc", row_nv, col_map, 0)),
                "muc_giam_tru_gia_canh": format_number(extract_variable("muc_giam_tru_gia_canh", row_nv, col_map, 0)),
                "thu_nhap_tinh_thue": format_number(extract_variable("thu_nhap_tinh_thue", row_nv, col_map, 0)),
                "cong_tru_khac_tam_ung": format_number(-extract_variable("cong_tru_khac_tam_ung", row_nv, col_map, 0)),
                "thu_nhap_thuc_nhan": format_number(extract_variable("thu_nhap_thuc_nhan", row_nv, col_map, 0)),
            }

            if is_blank(context["ho_ten"]) or is_blank(context["gioi_tinh"]):
                continue

            filename = f"Payslip_{context['msnv']}.html"
            email = extract_variable("email", row_nv, col_map)
            email_str = str(email).strip()

            if not email_str or '@' not in email_str:
                results.append({
                    "status": "failed",
                    "reason": "Missing or invalid email",
                    "filename": filename,
                    "variables": context
                })
            else:
                results.append({
                    "status": "success",
                    "email": email_str,
                    "filename": filename,
                    "variables": context
                })

        except Exception as e:
            print(f"❌ Lỗi xử lý nhân viên {ma_nv}: {e}")

    return results
