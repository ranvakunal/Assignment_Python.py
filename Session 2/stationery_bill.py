"""
Kunal Ranva
December 7, 2026
Shop: Sabarmati Paper & Pen Co.
"""

notebook_qty = 5
notebook_rate = 62
pen_box_qty = 2
pen_box_rate = 148
file_qty = 1
file_rate = 165


print("Notebooks amount:", notebook_qty * notebook_rate)


print("Pen boxes amount:", pen_box_qty * pen_box_rate)


print("Files amount:", file_qty * file_rate)

subtotal = (
    notebook_qty * notebook_rate
    + pen_box_qty * pen_box_rate
    + file_qty * file_rate
)
discount_rate = 0.05
discount_amount = subtotal * discount_rate
gst_rate = 0.05
final_bill = (subtotal - discount_amount) * (1 + gst_rate)

print("Subtotal:", subtotal)
print("Discount rate:", discount_rate)
print("Discount amount:", discount_amount)
print("GST rate:", gst_rate)
print("Final bill:", final_bill)

notebook_rate = 64
subtotal = (
    notebook_qty * notebook_rate
    + pen_box_qty * pen_box_rate
    + file_qty * file_rate
)
discount_amount = subtotal * discount_rate
final_bill = (subtotal - discount_amount) * (1 + gst_rate)
print("Final bill after notebook rate update:", final_bill)

bill_status = 0
print("Bill status:", bill_status)
bill_status = "PAID"
print("Bill status:", bill_status)
