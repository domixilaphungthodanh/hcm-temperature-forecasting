# Nguồn dữ liệu

Open-Meteo Historical Weather API cung cấp nhiệt độ không khí trung bình ngày ở độ cao 2 m từ mô hình tái phân tích ERA5-Land của Copernicus. Điểm yêu cầu nằm tại 10,7769° Bắc và 106,7009° Đông. Giá trị đại diện cho điểm lưới gần tọa độ này. Múi giờ tổng hợp là Asia/Ho_Chi_Minh.

Tệp JSON được lưu trên máy ngày 23/12/2026. Dự án cố định mốc 30/11/2026 để chạy lại cùng một thí nghiệm dự báo hồi cứu. Mỗi kết quả dùng duy nhất chuỗi nhiệt độ quá khứ và các biến lịch tính được từ ngày dự báo.

- [Tài liệu Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- [Truy vấn tạo bản lưu](https://archive-api.open-meteo.com/v1/archive?latitude=10.7769&longitude=106.7009&start_date=2016-01-01&end_date=2026-11-30&daily=temperature_2m_mean&timezone=Asia%2FHo_Chi_Minh&models=era5_land)
