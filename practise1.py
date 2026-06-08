# a = int(input("Nhap vao so thu nhat: "))
# b = int(input("Nhap vao so thu hai: "))
# print("Tong hai so la:", a + b)
# print("Tich cua hai so la: ", a * b)
# Cho người dùng nhập 2 số a và b, a < b
# tính tổng từ a -> b
# Ví dụ: nhập 4 và 6
# tổng là 4 + 5 + 6 = 15
tong = 0
n = int(input("Nhap vao so bat ki: "))
for i in range(n):
    print(i, end=" ")
    tong = tong + i + 1
print(tong)


