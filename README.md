# Dự báo nhiệt độ trung bình ngày tại TP.HCM

Dùng dữ liệu lịch sử để dự báo nhiệt độ trung bình ngày tại một điểm gần trung tâm TP.HCM trong bảy ngày sau mốc quan sát. Bản đầu dùng dữ liệu ERA5-Land từ 01/01/2016 đến 30/11/2026 để có thể chạy lại cùng một thí nghiệm. Xem tọa độ, múi giờ và truy vấn tải ở [nguồn dữ liệu](data/SOURCE.md).

## Kết quả bản đầu

Qua 26 mốc chọn mô hình trong 2024–2025, Persistence đạt MAE thấp nhất.

| Phương pháp | MAE (°C) | RMSE (°C) |
|---|---:|---:|
| Persistence | 0,710 | 0,879 |
| SARIMA | 0,744 | 0,922 |
| ARIMA | 0,793 | 0,993 |
| Climatology | 0,990 | 1,217 |

Trên 24 mốc kiểm tra năm 2026, MAE của Persistence là 0,707 °C và của Climatology là 0,796 °C. Ở riêng ngày thứ bảy, Climatology có sai số thấp hơn. Kết quả cho thấy lựa chọn theo MAE gộp bảy ngày và lựa chọn riêng cho một khoảng dự báo có thể khác nhau.

Dự báo từ mốc 30/11/2026 là **27,3 °C mỗi ngày từ 01 đến 07/12/2026**. Giá trị giữ nguyên theo quy tắc Persistence. Kiểm định Ljung–Box cho SARIMA ở độ trễ 7, 14 và 21 đều có p-value dưới 0,001, cho thấy phần dư vẫn còn tự tương quan.

![Bảy ngày dự báo từ mốc 30/11/2026](reports/forecast.png)

[Bảng dự báo](reports/forecast.csv) · [Sai số chọn mô hình](reports/selection.csv) · [Sai số kiểm tra theo từng ngày](reports/holdout_by_lead.csv)

## Bốn phương pháp

| Phương pháp | Cách dự báo |
|---|---|
| Persistence | Lặp lại nhiệt độ của ngày mới nhất cho cả bảy ngày. |
| Climatology | Lấy trung bình các giá trị cùng ngày và tháng trong cửa sổ huấn luyện. |
| ARIMA(1,0,1) | Dùng nhiệt độ gần đây và sai số gần đây, với hai biến Fourier mô tả chu kỳ năm. |
| SARIMA(1,0,1)(1,0,0)₇ | Dùng hai biến Fourier như trên và thêm thành phần tự hồi quy ở độ trễ bảy ngày. |

Hai mô hình cuối được khớp bằng SARIMAX vì đều có biến lịch. Chu kỳ năm được biểu diễn bằng sin và cos của góc $2\pi t/365.2425$, với $t$ là số ngày từ 01/01/2000. Độ trễ bảy ngày là giả thuyết mô hình đem ra kiểm tra. Điểm MAE ngoài mẫu quyết định có nên dùng nó.

Với ARIMA(1,0,1), đặt $u_t = y_t - \beta_1\sin(2\pi t/365.2425) - \beta_2\cos(2\pi t/365.2425)$. Khi đó $u_t = c + \phi u_{t-1} + \epsilon_t + \theta\epsilon_{t-1}$. Trong ví dụ minh họa, nếu $c=6$, $\phi=0.8$, $u_t=27$, $\theta=0.2$ và sai số ngày gần nhất là $1$, dự báo thành phần $u$ ngày mai là $6+0.8\times27+0.2\times1=27.8$ °C. Sau đó cộng lại thành phần Fourier của ngày mai. Các hệ số minh họa là số giả định.

## Đánh giá

- Ở mỗi mốc, huấn luyện trên tối đa 1.096 ngày đã quan sát. Tạo đồng thời bảy dự báo. Tất cả biến lịch tương lai đều tính từ ngày, nên có sẵn tại mốc dự báo.
- Dùng các mốc cách nhau 28 ngày trong 2024–2025. Chọn mô hình có MAE trung bình thấp nhất. Sai số đo bằng °C.
- Dùng các mốc cách nhau 14 ngày trong 2026 để kiểm tra mô hình đã chọn với hai cách dự báo cơ sở. Báo cáo MAE và RMSE tổng thể và riêng cho từng số ngày dự báo trước.
- Báo cáo kiểm định Ljung–Box trên phần dư SARIMA sau khi cập nhật mô hình đến hết bản lưu. P-value nhỏ là dấu hiệu phần dư còn tự tương quan.
- Kết quả đầu tháng 12/2026 là dự báo hồi cứu từ mốc cố định. Các giá trị trong bảng là dự báo điểm. Dữ liệu tái phân tích có thể được phát hành trễ hoặc hiệu chỉnh sau ngày quan sát.

## Chạy lại với Python 3.12

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe forecast.py
~~~

Sau khi cài thư viện, chương trình đọc bản lưu JSON trên máy. Các bảng và biểu đồ được ghi vào thư mục reports.
