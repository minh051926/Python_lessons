def two_sum(nums, target):
    n = len(nums)
    for i in range(n-1):
        for j in range(i+1, n):
            if nums[i] + nums[j] == target:
                return [i, j]


nums1= [3,3]
target1 = 6
print(two_sum(nums1, target1))

