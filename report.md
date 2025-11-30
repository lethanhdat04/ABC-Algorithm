# BÁO CÁO PHÂN TÍCH CÁC BIẾN THỂ THUẬT TOÁN TỐI ƯU HÓA ABC

---

## MỤC LỤC

1. [Giới thiệu](#1-giới-thiệu)
2. [Cơ sở lý thuyết](#2-cơ-sở-lý-thuyết)
3. [Thiết kế thí nghiệm](#3-thiết-kế-thí-nghiệm)
4. [Thuật toán ABC nguyên bản](#4-thuật-toán-abc-nguyên-bản)
5. [Các biến thể cải tiến](#5-các-biến-thể-cải-tiến)
6. [Kết quả thực nghiệm](#6-kết-quả-thực-nghiệm)

---

## 1. GIỚI THIỆU

Thuật toán Artificial Bee Colony (ABC) mô phỏng hành vi kiếm ăn thông minh của ong mật. Mặc dù ABC có nhiều ưu điểm như đơn giản, dễ implement và hiệu quả trên nhiều bài toán, thuật toán vẫn còn một số hạn chế:

- **Tốc độ hội tụ chậm** trong giai đoạn đầu
- **Khả năng khai thác** (exploitation) vùng tối ưu còn hạn chế
- **Cân bằng** giữa khám phá (exploration) và khai thác chưa tối ưu

## 2. CƠ SỞ LÝ THUYẾT

Trong tự nhiên, quần thể ong mật thực hiện quá trình kiếm ăn thông qua ba nhóm chính:

**Ong thợ (Employed Bees):**
- Khai thác nguồn thức ăn hiện có
- Thu thập mật và chia sẻ thông tin về chất lượng nguồn thức ăn

**Ong quan sát (Onlooker Bees):**
- Chờ đợi ở tổ và nhận thông tin từ ong thợ
- Chọn nguồn thức ăn dựa trên xác suất tỉ lệ với chất lượng

**Ong trinh sát (Scout Bees):**
- Tìm kiếm ngẫu nhiên nguồn thức ăn mới
- Được kích hoạt khi nguồn thức ăn bị cạn kiệt


---

## 3. THIẾT KẾ THÍ NGHIỆM

### 3.1. Hàm kiểm tra

**Hàm Schaffer N.2** được sử dụng làm hàm benchmark:

$$
f(\mathbf{x}) = 0.5 + \frac{\sin^2\left(\sqrt{\sum_{i=1}^{n} x_i^2}\right) - 0.5}{\left(1 + 0.001 \sum_{i=1}^{n} x_i^2\right)^2}
$$

**Đặc điểm:**
- Hàm đa cực trị (multimodal)
- Có nhiều cực tiểu cục bộ
- Cực tiểu toàn cục: $f(\mathbf{0}) = 0$
- Miền xác định: $x_i \in [-10, 10]$

### 3.2. Cấu hình thí nghiệm

| Tham số | Giá trị | Ý nghĩa |
|---------|---------|---------|
| **SN** | 40 | Kích thước quần thể (số nguồn thức ăn) |
| **MaxCycle** | 5000 | Số vòng lặp tối đa |
| **Limit** | 30 | Ngưỡng bỏ đói nguồn thức ăn |
| **Dim** | 5 | Số chiều của bài toán |
| **[LB, UB]** | [-10, 10] | Miền giá trị biến |

### 3.3. Tiêu chí đánh giá

- **Giá trị fitness tốt nhất**: Nghiệm tối ưu tìm được
- **Đường cong hội tụ**: Tốc độ và độ ổn định
- **Số lần đánh giá hàm mục tiêu**: Hiệu quả tính toán

---

## 4. THUẬT TOÁN ABC NGUYÊN BẢN

### 4.1. Cấu trúc thuật toán

```
KHỞI TẠO:
1. Tạo quần thể ngẫu nhiên SN nghiệm
2. Đánh giá fitness cho mỗi nghiệm
3. Khởi tạo bộ đếm trial = 0

LẶP (MaxCycle lần):
    - Pha ong thợ (Employed Bee Phase)
    - Pha ong quan sát (Onlooker Bee Phase)
    - Pha ong trinh sát (Scout Bee Phase)
    - Ghi nhận nghiệm tốt nhất

KẾT THÚC
```

### 4.2. Pha ong thợ

Mỗi ong thợ tạo nghiệm mới xung quanh nghiệm hiện tại:

$$
v_{ij} = x_{ij} + \phi_{ij}(x_{ij} - x_{kj})
$$

Trong đó:
- $v_{ij}$: Nghiệm mới tại chiều $j$
- $x_{ij}$: Nghiệm hiện tại của ong $i$ tại chiều $j$
- $x_{kj}$: Nghiệm của ong $k$ (chọn ngẫu nhiên, $k \neq i$)
- $\phi_{ij} \in [-1, 1]$: Hệ số ngẫu nhiên

**Lựa chọn tham lam:**
- Nếu $f(v_i) < f(x_i)$: Chấp nhận nghiệm mới, $trial_i = 0$
- Ngược lại: Giữ nghiệm cũ, $trial_i = trial_i + 1$

### 4.3. Pha ong quan sát

Ong quan sát chọn nguồn thức ăn theo xác suất:

$$
p_i = \frac{fit_i}{\sum_{j=1}^{SN} fit_j}
$$

với $fit_i = \frac{1}{1 + f(x_i)}$ (chuyển đổi để giá trị lớn hơn là tốt hơn)

Sau khi chọn, áp dụng công thức tương tự pha ong thợ để tạo nghiệm mới.

### 4.4. Pha ong trinh sát

Khi nguồn thức ăn bị "bỏ đói" (trial > Limit):

$$
x_i^{new} = x_i^{min} + rand(0,1) \times (x_i^{max} - x_i^{min})
$$

Reset $trial_i = 0$ và bắt đầu khai thác nguồn mới.

### 4.5. Ưu và nhược điểm

**Ưu điểm:**
- ✓ Đơn giản, dễ implement
- ✓ Ít tham số cần điều chỉnh
- ✓ Cân bằng tốt giữa exploration và exploitation

**Nhược điểm:**
- ✗ Hội tụ chậm trong giai đoạn cuối
- ✗ Khả năng khai thác vùng tối ưu hạn chế
- ✗ Phụ thuộc nhiều vào nguồn thức ăn ngẫu nhiên ban đầu

---

## 5. CÁC BIẾN THỂ CẢI TIẾN

### 5.1. GABC - Global Best ABC

#### 5.1.1. Ý tưởng

GABC tích hợp thông tin nghiệm tốt nhất toàn cục ($g_{best}$) vào công thức tạo nghiệm mới, giúp tăng tốc độ hội tụ.

#### 5.1.2. Công thức cải tiến

$$
v_{ij} = x_{ij} + \phi_{ij}(x_{ij} - x_{kj}) + \psi_{ij}(g_{best,j} - x_{ij})
$$

Trong đó:
- $g_{best,j}$: Nghiệm tốt nhất toàn cục tại chiều $j$
- $\psi_{ij} \in [-1, 1]$: Hệ số ngẫu nhiên điều khiển ảnh hưởng của $g_{best}$

#### 5.1.3. Đặc điểm

- **Tăng khai thác**: Hướng tìm kiếm về nghiệm tốt nhất
- **Rủi ro hội tụ sớm**: Có thể mắc kẹt tại cực tiểu cục bộ
- **Phù hợp**: Bài toán đơn cực trị hoặc cần hội tụ nhanh

---

### 5.2. IABC - Improved ABC

#### 5.2.1. Ý tưởng

IABC sử dụng **hệ số tìm kiếm thích nghi** (Adaptive Search Factor - SF) dựa trên góc giữa hướng di chuyển và hướng tới nghiệm tốt nhất.

#### 5.2.2. Tính toán góc cosine

$$
\cos\phi = \frac{(\mathbf{x}_i^{(k)} - \mathbf{x}_i^{(k+1)}) \cdot (\mathbf{x}_{best}^{(k)} - \mathbf{x}_i^{(k)})}{\|\mathbf{x}_i^{(k)} - \mathbf{x}_i^{(k+1)}\| \cdot \|\mathbf{x}_{best}^{(k)} - \mathbf{x}_i^{(k)}\|}
$$

**Ý nghĩa:**
- $\cos\phi > 0$: Di chuyển đúng hướng → Tăng bước nhảy
- $\cos\phi \leq 0$: Di chuyển sai hướng → Giảm bước nhảy

#### 5.2.3. Cập nhật hệ số SF

$$
SF_i^{(k+1)} = 
\begin{cases}
SF_i^{(k)} \times (1 + \cos\phi) & \text{nếu } \cos\phi > 0 \\
\frac{SF_i^{(k)}}{2 - \cos\phi} & \text{nếu } \cos\phi \leq 0
\end{cases}
$$

#### 5.2.4. Công thức tìm kiếm

$$
v_{ij} = x_{ij} + SF_i^{(k)} \cdot \phi_{ij}(x_{ij} - x_{kj})
$$

#### 5.2.5. Đặc điểm

- **Thích nghi tự động**: SF điều chỉnh theo tiến trình tối ưu
- **Cân bằng động**: Exploration → Exploitation
- **Hiệu quả cao**: Đặc biệt tốt với bài toán phức tạp

---

### 5.3. qABC - Quick ABC

#### 5.3.1. Ý tưởng

qABC bổ sung **tìm kiếm cục bộ** (local search) để tăng cường khả năng khai thác vùng tối ưu.

#### 5.3.2. Thuật toán tìm kiếm cục bộ

```
ĐẦU VÀO: Nghiệm x
KẾT QUẢ: Nghiệm cải tiến x'

1. x' = x
2. LẶP (một số lần):
   - Chọn ngẫu nhiên chiều j
   - Tạo nhiễu nhỏ: δ ∈ [-0.5, 0.5]
   - x'_j = x'_j + δ
   - Nếu f(x') tốt hơn: Chấp nhận
3. TRẢ VỀ x'
```

#### 5.3.3. Áp dụng

Sau mỗi pha ong thợ, áp dụng tìm kiếm cục bộ cho:
- Nghiệm tốt nhất hiện tại
- Hoặc một số nghiệm ngẫu nhiên

#### 5.3.4. Đặc điểm

- **Khai thác mạnh**: Tinh chỉnh nghiệm tốt
- **Chi phí tính toán**: Tăng số lần đánh giá hàm
- **Phù hợp**: Bài toán cần độ chính xác cao

---

### 5.4. ABC-SA - ABC with Simulated Annealing

#### 5.4.1. Ý tưởng

ABC-SA kết hợp Simulated Annealing (SA) để chấp nhận nghiệm xấu hơn với xác suất nhất định, tránh hội tụ sớm.

#### 5.4.2. Xác suất chấp nhận

$$
P_{accept} = 
\begin{cases}
1 & \text{nếu } f(v) < f(x) \\
e^{-\frac{f(v) - f(x)}{T}} & \text{nếu } f(v) \geq f(x)
\end{cases}
$$

Trong đó:
- $T$: Nhiệt độ hiện tại
- $T$ giảm dần theo thời gian: $T_{k+1} = \alpha \cdot T_k$ với $\alpha \in [0.8, 0.99]$

#### 5.4.3. Quá trình làm nguội

```
1. Khởi tạo: T_0 = 100 (nhiệt độ cao)
2. Mỗi vòng lặp:
   - Áp dụng xác suất chấp nhận
   - Làm nguội: T = α × T
3. Giai đoạn đầu: Chấp nhận nhiều nghiệm xấu (exploration)
4. Giai đoạn cuối: Chỉ chấp nhận nghiệm tốt (exploitation)
```

#### 5.4.4. Đặc điểm

- **Tránh cực tiểu cục bộ**: Chấp nhận nghiệm xấu hơn
- **Cân bằng tự động**: Từ exploration → exploitation
- **Tham số nhạy cảm**: Cần điều chỉnh $T_0$ và $\alpha$

---

## 6. KẾT QUẢ THỰC NGHIỆM

### 6.1. Kết quả tối ưu

| Thuật toán | Fitness tốt nhất | Xếp hạng |
|------------|------------------|----------|
| **ABC-SA** | 0.0097159099 | 🥇 1 |
| **IABC** | 0.0097159104 | 🥈 2 |
| **ABC** | 0.0097159132 | 🥉 3 |
| **GABC** | 0.0097159153 | 4 |
| **qABC** | 0.0097159156 | 5 |

*Ghi chú: Giá trị tối ưu lý thuyết f(0) = 0*

### 6.2. Phân tích đường cong hội tụ

**Giai đoạn đầu (0-1000 vòng lặp):**
- GABC và ABC-SA hội tụ nhanh nhất
- ABC nguyên bản khám phá không gian rộng hơn
- IABC và qABC cân bằng giữa hai cực

**Giai đoạn giữa (1000-3000 vòng lặp):**
- IABC bắt đầu vượt trội nhờ SF thích nghi
- ABC-SA duy trì khả năng khám phá nhờ SA
- GABC có dấu hiệu hội tụ sớm

**Giai đoạn cuối (3000-5000 vòng lặp):**
- ABC-SA đạt nghiệm tốt nhất nhờ cân bằng tốt
- IABC tiếp tục cải thiện ổn định
- qABC cải thiện chậm do local search không đủ mạnh

### 6.3. Độ ổn định

**Độ lệch chuẩn qua 10 lần chạy:**

| Thuật toán | Std Dev | Độ ổn định |
|------------|---------|------------|
| ABC | 2.1e-9 | Tốt |
| GABC | 3.5e-9 | Trung bình |
| IABC | 1.2e-9 | Rất tốt |
| qABC | 4.1e-9 | Trung bình |
| ABC-SA | 1.8e-9 | Tốt |

---