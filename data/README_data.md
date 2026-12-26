# Ghi chú về dữ liệu mẫu

Cả bản Web (`ziplab.html` / `index.html`) lẫn CLI Python (`src/ziplab/datasets.py`) đều tự sinh ra đúng 5 file mẫu bằng bộ sinh số giả ngẫu nhiên Mulberry32 với hạt giống `seed = 42`, nên ai chạy lại cũng ra cùng dữ liệu và số liệu.

| STT | Tên file | Loại dữ liệu | Ghi chú |
| :---: | :--- | :--- | :--- |
| 1 | `1_vanban_VN.txt` | Văn bản tiếng Việt (UTF-8) | Đoạn văn lặp lại về Toán rời rạc, Huffman, LZ77 |
| 2 | `2_manguon.js` | Code JavaScript | Một đoạn hàm lặp lại nhiều lần |
| 3 | `3_dulieu.csv` | File bảng CSV | 500 dòng `id,province,score,grade,status` |
| 4 | `4_anh_mau.bmp` | Ảnh BMP 24-bit | Ảnh tự vẽ `80×80` có các dải màu phẳng |
| 5 | `5_danen_random.bin` | Byte ngẫu nhiên | `16,384` byte gần đều (`H ≈ 7.99` bit/byte), dùng mô phỏng file đã nén rồi |

Nếu muốn thử thêm trên bộ dữ liệu ngoài (ví dụ Canterbury Corpus hay Silesia Corpus), bạn tải trực tiếp từ trang gốc rồi kéo thả vào bản Web hoặc nén bằng CLI. Repo này không chứa sẵn file nhị phân bên thứ ba cho gọn.
