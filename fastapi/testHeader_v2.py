import pandas as pd

def clean_column(col):
    """
    Làm sạch và gộp tên cột từ nhiều dòng tiêu đề (multi-header).
    Ví dụ: ('Chấm công', 'Công chuẩn') → 'Chấm công - Công chuẩn'
    """
    a, b = col
    a = str(a).replace("\n", " ").strip() if pd.notna(a) else ""
    b = str(b).replace("\n", " ").strip() if pd.notna(b) else ""

    if not a and not b:
        return None
    if not b or b.lower().startswith("unnamed"):
        return a
    if not a or a.lower().startswith("unnamed"):
        return b
    return f"{a} - {b}"

def read_clean_excel(file_path: str, sheet_name="Bang luong", header_rows=[3, 4]) -> pd.DataFrame:
    """
    Đọc bảng lương có header nhiều dòng và xử lý cột rõ ràng.
    """
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_rows)
        df.columns = [clean_column(col) for col in df.columns]
        df = df.loc[:, df.columns.notnull()]  # Bỏ cột None
        return df
    except Exception as e:
        print(f"❌ Lỗi đọc sheet '{sheet_name}' từ file '{file_path}': {e}")
        return pd.DataFrame()

# --- TEST ---
if __name__ == "__main__":
    file_path = "data/Bảng lương T07.2025.xlsx"

    df_Bl = read_clean_excel(file_path)

    print("✅ Các cột sau khi xử lý:")
    print("--------- Bang luong ---------")
    for i, col in enumerate(df_Bl.columns):
        print(f"{i:02d} - {col}")