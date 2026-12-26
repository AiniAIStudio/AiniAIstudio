"""Bản web của phần mềm đọc văn bản, dùng chung trong một mạng wifi.

Để file này cùng thư mục với doc_van_ban.py rồi chạy:  py -3.12 web_doc.py
Giọng tự thêm hiện cho mọi người, trừ tên nào ghi trong an_giong.txt.
"""
import glob
import importlib.util
import os
import secrets
import socket
import tempfile

import gradio as gr

# Nạp phần mềm chính, kể cả khi tên file là "doc_van_ban (1).py"
thu_muc = os.path.dirname(os.path.abspath(__file__))
cac_file = glob.glob(os.path.join(glob.escape(thu_muc), "doc_van_ban*.py"))
if not cac_file:
    raise SystemExit("Không thấy doc_van_ban.py trong cùng thư mục.")
spec = importlib.util.spec_from_file_location("loi", max(cac_file, key=os.path.getmtime))
loi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loi)

MAC_DINH = "Việt Bắc - Hải Đăng, nam"


def la_may_chu(request):
    return request.client.host in ("127.0.0.1", "::1")


def doc_danh_sach_an():
    """Tên giọng tự thêm mà chị muốn ẩn với bạn (file an_giong.txt, mỗi dòng một tên)."""
    duong_dan = os.path.join(thu_muc, "an_giong.txt")
    if not os.path.exists(duong_dan):
        return set()
    with open(duong_dan, encoding="utf-8-sig") as f:
        return {d.strip() for d in f if d.strip()}


def giong_duoc_dung(request):
    ds = loi.danh_sach_giong()
    if not la_may_chu(request):
        an = doc_danh_sach_an()
        ds = {
            ten: g for ten, g in ds.items()
            if g[0] != "mau" or ten[len("Giọng của tôi - "):] not in an
        }
    return ds


def nap_giong(request: gr.Request):
    return gr.update(choices=list(giong_duoc_dung(request)), value=MAC_DINH)


def doc(van_ban, ten_giong, toc_do, request: gr.Request):
    van_ban = (van_ban or "").strip()
    if not van_ban:
        raise gr.Error("Chưa nhập văn bản.")
    ds = giong_duoc_dung(request)
    if ten_giong not in ds:
        raise gr.Error("Giọng này không dùng được.")
    kieu, gia_tri = ds[ten_giong]
    fd, duong_dan = tempfile.mkstemp(suffix=".mp3")
    os.close(fd)
    try:
        loi.tao_file(van_ban, kieu, gia_tri, int(toc_do), duong_dan)
    except Exception as e:
        raise gr.Error(f"{type(e).__name__}: {e}")
    return duong_dan


with gr.Blocks(title="Chuyển văn bản thành giọng nói") as trang:
    gr.Markdown("# Chuyển văn bản thành giọng nói")
    o_van_ban = gr.Textbox(label="Văn bản", lines=10, max_length=5000)
    with gr.Row():
        chon_giong = gr.Dropdown(
            label="Giọng", choices=[MAC_DINH], value=MAC_DINH, interactive=True
        )
        toc_do = gr.Slider(-30, 50, value=0, step=5, label="Tốc độ")
    nut = gr.Button("Tạo giọng đọc", variant="primary")
    ket_qua = gr.Audio(label="Kết quả", type="filepath")
    nut.click(doc, [o_van_ban, chon_giong, toc_do], ket_qua)
    trang.load(nap_giong, None, chon_giong)


def dia_chi_mang():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    # Có file mat_khau.txt thì dùng mật khẩu trong đó (cố định), không thì tạo mới mỗi lần
    file_mk = os.path.join(thu_muc, "mat_khau.txt")
    mat_khau = ""
    if os.path.exists(file_mk):
        with open(file_mk, encoding="utf-8-sig") as f:
            mat_khau = f.read().strip()
    if not mat_khau:
        mat_khau = str(secrets.randbelow(900000) + 100000)
    print("=" * 50)
    print(f"Bạn của chị mở:  http://{dia_chi_mang()}:7860")
    print(f"Tên đăng nhập:   ban")
    print(f"Mật khẩu:        {mat_khau}")
    print("=" * 50)
    trang.queue().launch(
        server_name="0.0.0.0",
        server_port=7860,
        auth=("ban", mat_khau),
        inbrowser=True,
    )
