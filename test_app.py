from matching import matches, miles_between

assert matches(
    "Cordless Drill",
    "DeWalt 20V Cordless Drill Driver Kit",
)
assert not matches("Cordless Drill", "Cordless Phone")
assert matches("Hammer", "Claw Hammer")
assert not matches("!!!", "Claw Hammer 16 oz")
assert miles_between(36, -88, 36, -88) == 0
assert 68 < miles_between(36, -88, 37, -88) < 70
assert matches("Cordless Drill", "drill")
print("all tests passed")
