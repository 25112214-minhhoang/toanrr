# Dàn ý báo cáo Đề tài 30 — ZipLab

1. **Giới thiệu**
   - Lý do chọn bài toán nén dữ liệu không mất mát.
   - Bảng đối chiếu các yêu cầu F1–F4, T1–T4, N1–N2, M6 (Lean 4) và phần mở rộng Mã số học.

2. **Cơ sở lý thuyết (Chương 5 — Toán rời rạc)**
   - Entropy Shannon $H(X) = -\sum p_i \log_2 p_i$.
   - Mã tiền tố, bất đẳng thức Kraft $\sum 2^{-\ell_i} \le 1$.
   - Thuật toán Huffman tĩnh, bổ đề trao đổi và cận $H \le L < H + 1$.
   - Mã Huffman chính tắc (Canonical Huffman).
   - Huffman thích nghi FGK và tính chất anh em (sibling property).
   - LZ77 cửa sổ trượt 32 KB dùng bảng băm 3 byte.
   - Mã số học nguyên 30-bit (vượt giới hạn 1 bit/ký tự khi phân phối lệch).

3. **Chứng minh bằng Lean 4**
   - Mô tả cây `CayMa`, hàm `chieuCao` và `tongKraft`.
   - Hai định lý đã kiểm tra không lỗi trong `lean/ZipLabProofs.lean`:
     - `kraft_cay_nhi_phan`
     - `bo_de_trao_doi_huffman`
   - Kết quả chạy tự động trên GitHub Actions (`verify-lean4`, Lean 4 v4.37.1, không `sorry`).

4. **Thiết kế chương trình**
   - Chia 3 phần: lõi thuật toán (`src/ziplab/core/`), đóng gói `.zlab` & CLI (`format.py`, `cli.py`), và giao diện web (`ziplab.html` / `index.html`).
   - Cấu trúc header `.zlab` (16 byte + tên file UTF-8) và gói thư mục `ZDIR\x01` (có chặn đường dẫn `../`).

5. **Kiểm thử và kết quả đo**
   - 12 bài unit test (`tests/test_ziplab.py`), gồm kiểm tra không import thư viện nén ngoài trong `core/`, bắt lỗi lật bit CRC-32, kiểm tra bất biến FGK, đóng gói thư mục và so sánh Mã số học với Huffman.
   - Số liệu và biểu đồ trên 5 file mẫu (`benchmarks/results.md`, `benchmarks/tradeoff_chart.svg`), đối chiếu trực tiếp với `gzip` và `xz`.

6. **Kết luận & hướng làm tiếp**
   - Tổng kết ưu/nhược điểm từng thuật toán theo loại dữ liệu.
   - Hướng mở rộng nếu có thêm thời gian: BWT + MTF, rANS, hoặc tối ưu tốc độ FGK bằng Cython/Rust.
