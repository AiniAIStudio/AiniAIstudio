"""Phần mềm chuyển văn bản thành giọng nói (tiếng Việt và tiếng Anh).

Cài đặt:  pip install vieneu edge-tts
Chạy:     python doc_van_ban.py

- Giọng Việt và giọng nhân bản: VieNeu-TTS, chạy trên máy.
  Lần đầu cần mạng để tải mô hình.
- Giọng Anh: Microsoft Edge, luôn cần mạng.
"""
import asyncio
import os
import re
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

THU_MUC_GIONG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "giong_cua_toi")

# Giọng Việt có sẵn: (tên trong VieNeu, giới tính, miền)
GIONG_VIET = [
    ("Hải Đăng", "nam", "Bắc"), ("Thiện Minh", "nam", "Bắc"),
    ("Thiền Tâm Đức", "nam", "Bắc"), ("Minh Đức", "nam", "Bắc"),
    ("Phạm Tuyên", "nam", "Bắc"), ("Xuân Vĩnh", "nam", "Bắc"),
    ("Thanh Bình", "nam", "Bắc"), ("Quốc Tuấn", "nam", "Bắc"),
    ("Adam bựa", "nam", "Bắc"),
    ("Trúc Ly", "nữ", "Bắc"), ("Mai Anh", "nữ", "Bắc"),
    ("Ngọc Huyền", "nữ", "Bắc"), ("Ngọc Linh", "nữ", "Bắc"),
    ("Đoan Trang", "nữ", "Bắc"), ("Quỳnh Anh", "nữ", "Bắc"),
    ("Quang Sơn", "nam", "Trung"), ("Ngọc Trân", "nữ", "Trung"),
    ("Thái Sơn", "nam", "Nam"), ("Minh Triết", "nam", "Nam"),
    ("Đức Trí", "nam", "Nam"), ("Adam", "nam", "Nam"),
    ("Thùy Dung", "nữ", "Nam"), ("Thục Đoan", "nữ", "Nam"),
    ("Mỹ Duyên", "nữ", "Nam"), ("Kim Thanh", "nữ", "Nam"),
]

GIONG_ANH = {
    "Anh Mỹ - Jenny, nữ": "en-US-JennyNeural",
    "Anh Mỹ - Aria, nữ": "en-US-AriaNeural",
    "Anh Mỹ - Guy, nam": "en-US-GuyNeural",
    "Anh Mỹ - Christopher, nam": "en-US-ChristopherNeural",
    "Anh Mỹ - Ana, trẻ em": "en-US-AnaNeural",
    "Anh Anh - Sonia, nữ": "en-GB-SoniaNeural",
    "Anh Anh - Ryan, nam": "en-GB-RyanNeural",
    "Anh Úc - Natasha, nữ": "en-AU-NatashaNeural",
}

may_doc = None  # mô hình VieNeu, chỉ nạp một lần


def danh_sach_giong():
    """Tên hiển thị -> (loại, giá trị)."""
    ds = {}
    if os.path.isdir(THU_MUC_GIONG):
        for ten in sorted(os.listdir(THU_MUC_GIONG)):
            if ten.lower().endswith(".wav"):
                ds[f"Giọng của tôi - {ten[:-4]}"] = ("mau", os.path.join(THU_MUC_GIONG, ten))
    for mien in ("Bắc", "Trung", "Nam"):
        for ten, gioi, m in GIONG_VIET:
            if m == mien:
                ds[f"Việt {m} - {ten}, {gioi}"] = ("san", ten)
    for ten, ma in GIONG_ANH.items():
        ds[ten] = ("edge", ma)
    return ds


def tao_file(van_ban, loai, gia_tri, phan_tram, duong_dan):
    global may_doc
    if loai == "edge":
        import edge_tts

        giong = edge_tts.Communicate(van_ban, gia_tri, rate=f"{phan_tram:+d}%")
        asyncio.run(giong.save(duong_dan))
        return

    import soundfile as sf

    if may_doc is None:
        from vieneu import Vieneu

        may_doc = Vieneu()
    if loai == "mau":
        am_thanh = may_doc.infer(van_ban, ref_audio=gia_tri)
    else:
        am_thanh = may_doc.infer(van_ban, voice=gia_tri)
    if phan_tram:
        import librosa

        am_thanh = librosa.effects.time_stretch(am_thanh, rate=1 + phan_tram / 100)
    sf.write(duong_dan, am_thanh, may_doc.sample_rate)


def chay_nen(viec, khi_xong, thong_bao):
    """Chạy việc nặng ở luồng phụ để cửa sổ không bị treo."""
    khoa_nut(True)
    trang_thai.set(thong_bao)

    def chay():
        try:
            viec()
            cua_so.after(0, ket_thuc, khi_xong, None)
        except Exception as loi:
            cua_so.after(0, ket_thuc, khi_xong, f"{type(loi).__name__}: {loi}")

    threading.Thread(target=chay, daemon=True).start()


def ket_thuc(khi_xong, loi):
    khoa_nut(False)
    if loi:
        trang_thai.set("Có lỗi.")
        messagebox.showerror("Lỗi", loi)
    else:
        khi_xong()


def tao_am_thanh(nghe_thu):
    van_ban = o_van_ban.get("1.0", "end").strip()
    if not van_ban:
        messagebox.showwarning("Thiếu nội dung", "Bạn chưa nhập văn bản.")
        return
    loai, gia_tri = cac_giong[chon_giong.get()]
    duoi = ".mp3" if loai == "edge" else ".wav"

    if nghe_thu:
        fd, duong_dan = tempfile.mkstemp(suffix=duoi)
        os.close(fd)
    else:
        kieu = [("File MP3", "*.mp3")]
        if loai != "edge":
            kieu.append(("File WAV", "*.wav"))
        duong_dan = filedialog.asksaveasfilename(defaultextension=".mp3", filetypes=kieu)
        if not duong_dan:
            return

    def xong():
        if nghe_thu:
            trang_thai.set("Đang mở trình phát...")
            os.startfile(duong_dan)
        else:
            trang_thai.set(f"Đã lưu: {duong_dan}")

    phan_tram = int(thanh_toc_do.get())
    chay_nen(
        lambda: tao_file(van_ban, loai, gia_tri, phan_tram, duong_dan),
        xong,
        "Đang tạo giọng đọc... (lần đầu phải tải mô hình nên sẽ lâu)",
    )


def them_giong():
    nguon = filedialog.askopenfilename(
        title="Chọn file giọng mẫu", filetypes=[("Âm thanh", "*.mp3 *.wav *.flac")]
    )
    if not nguon:
        return
    ten = simpledialog.askstring("Tên giọng", "Đặt tên cho giọng này:")
    ten = re.sub(r'[\\/:*?"<>|]', "", ten or "").strip()
    if not ten:
        return
    if not messagebox.askyesno(
        "Xác nhận", "Đây là giọng của bạn, hoặc người nói đã đồng ý cho nhân bản?"
    ):
        return
    dich = os.path.join(THU_MUC_GIONG, ten + ".wav")
    if os.path.exists(dich) and not messagebox.askyesno("Trùng tên", "Ghi đè giọng cũ?"):
        return
    try:
        import soundfile as sf

        am_thanh, tan_so = sf.read(nguon)
        os.makedirs(THU_MUC_GIONG, exist_ok=True)
        sf.write(dich, am_thanh[: tan_so * 8], tan_so)  # chỉ cần 8 giây đầu
    except Exception as loi:
        messagebox.showerror("Không đọc được file", str(loi))
        return
    cap_nhat_giong(f"Giọng của tôi - {ten}")
    trang_thai.set(f"Đã thêm giọng {ten}.")


def cap_nhat_giong(chon=None):
    global cac_giong
    cac_giong = danh_sach_giong()
    chon_giong.config(values=list(cac_giong))
    chon_giong.set(chon or "Việt Bắc - Hải Đăng, nam")


def khoa_nut(khoa):
    for nut in (nut_nghe, nut_luu, nut_them):
        nut.config(state="disabled" if khoa else "normal")


def mo_van_ban():
    duong_dan = filedialog.askopenfilename(filetypes=[("File văn bản", "*.txt")])
    if not duong_dan:
        return
    try:
        with open(duong_dan, encoding="utf-8-sig") as f:
            noi_dung = f.read()
    except (OSError, UnicodeDecodeError) as loi:
        messagebox.showerror("Không mở được file", str(loi))
        return
    o_van_ban.delete("1.0", "end")
    o_van_ban.insert("1.0", noi_dung)


def nut_bam(khung, chu, lenh):
    nut = ttk.Button(khung, text=chu, command=lenh)
    nut.pack(side="left", padx=5)
    return nut


if __name__ == "__main__":
    cua_so = tk.Tk()
    cua_so.title("Chuyển văn bản thành giọng nói")
    cua_so.geometry("760x500")

    o_van_ban = tk.Text(cua_so, wrap="word", font=("Segoe UI", 12), height=12)
    o_van_ban.pack(fill="both", expand=True, padx=10, pady=10)

    khung = ttk.Frame(cua_so)
    khung.pack(fill="x", padx=10)
    ttk.Label(khung, text="Giọng:").pack(side="left")
    chon_giong = ttk.Combobox(khung, state="readonly", width=34, height=20)
    chon_giong.pack(side="left", padx=5)
    ttk.Label(khung, text="Tốc độ:").pack(side="left", padx=(15, 0))
    thanh_toc_do = tk.Scale(khung, from_=-30, to=50, orient="horizontal", length=200)
    thanh_toc_do.pack(side="left", padx=5)

    khung_nut = ttk.Frame(cua_so)
    khung_nut.pack(pady=8)
    nut_bam(khung_nut, "Mở file .txt", mo_van_ban)
    nut_them = nut_bam(khung_nut, "Thêm giọng", them_giong)
    nut_nghe = nut_bam(khung_nut, "Nghe thử", lambda: tao_am_thanh(True))
    nut_luu = nut_bam(khung_nut, "Lưu file", lambda: tao_am_thanh(False))

    trang_thai = tk.StringVar(value="Sẵn sàng.")
    ttk.Label(cua_so, textvariable=trang_thai).pack(anchor="w", padx=10, pady=(0, 8))

    cap_nhat_giong()
    cua_so.mainloop()
