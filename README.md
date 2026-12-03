# Session 05 — Exercise 04: Xác minh Hibernate DDL-Auto

Bốn ứng dụng Spring Boot 3.5.14 / Java 17 sử dụng Spring Data JPA và PostgreSQL. Mỗi ứng dụng đặt `spring.jpa.hibernate.ddl-auto=update` trong `src/main/resources/application.properties`.

User service có các entity User, UserAddress và UserWallet, ánh xạ thành users, user_addresses, user_wallets. Address và wallet tham chiếu users bằng khóa ngoại; wallet có quan hệ một-một. Các dịch vụ khác có bảng restaurants, orders và notifications trong database riêng. Entity là mô hình tối giản phục vụ bài kiểm chứng, không phải hệ thống nghiệp vụ đầy đủ.

## Chuẩn bị và chạy

Yêu cầu JDK 17, Docker và container PostgreSQL quickbite-db từ các bài trước. Nếu chưa có database container, tự tạo với mật khẩu local và image postgres:15-alpine. Không đưa mật khẩu thật lên Git.

```bash
cp .env.example .env
# Sửa *_DB_PASSWORD để khớp database local
bash prepare-db.sh
# Trên macOS, chọn JDK 17 trước khi build:
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
bash build.sh
docker compose up -d --build --wait
```

prepare-db.sh chỉ tạo database còn thiếu, không tạo bảng. Bảng do Hibernate sinh từ entity khi backend khởi động. Script không xóa database hay dữ liệu có sẵn.

.env dùng chung DB_HOST, DB_PORT và các nhóm USER_*, RESTAURANT_*, ORDER_*, NOTIFICATION_* theo bài 3. .env được Git bỏ qua; .env.example chỉ chứa CHANGE_ME. Các database là quickbite_user_db, quickbite_restaurant_db, quickbite_order_db, quickbite_notification_db.

Cổng mặc định 18081–18084 để chạy song song bài 2 trên máy này; có thể sửa *_SERVER_PORT trong .env. Image dùng tag exercise04 và Compose project quickbite-exercise04, tách biệt với bài trước.

## Kiểm chứng

```bash
docker exec -it quickbite-db psql -U postgres -d quickbite_user_db -c "\dt"
python3 homework/session_05/exercise_04/verify.py
```

Script kiểm tra 4 backend healthy, bảng và khóa ngoại, kết nối database qua HTTP, rồi thêm một dòng thử với email UUID và kiểm tra dòng đó còn tồn tại sau khi restart user service. Script chỉ xóa dòng thử do chính nó tạo.

`ddl-auto=update` bổ sung cấu trúc còn thiếu khi khởi động; dữ liệu được giữ qua restart. Thay đổi schema phức tạp trong production nên quản lý bằng migration có phiên bản.

## Bằng chứng

Các file trong homework/session_05/exercise_04 gồm trạng thái bảng trước khi chạy, danh sách bảng sau khi chạy, log Hibernate, trạng thái Compose và verification.txt. Ảnh chụp Terminal thực tế do người dùng cung cấp, hiển thị đủ users, user_addresses và user_wallets trong quickbite_user_db:

![Hibernate tự tạo 3 bảng](homework/session_05/exercise_04/table_generation.png)
