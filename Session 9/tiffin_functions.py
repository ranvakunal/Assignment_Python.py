# Session 9 - Functions: Sabarmati GharKaTiffin
# Kunal Ranva - Ahmedabad

def delivery_charge(distance_km, base=20, per_km=6):
    if distance_km <= 2:
        return base
    return base + (distance_km - 2) * per_km

print(delivery_charge(1.5))
print(delivery_charge(5))
print(delivery_charge(5, per_km=8))
print(delivery_charge(distance_km=10, base=30))

def weekly_summary(days, orders):
    total = 0
    busiest_day = days[0]
    highest_orders = orders[0]
    for idx in range(len(days)):
        total += orders[idx]
        if orders[idx] > highest_orders:
            highest_orders = orders[idx]
            busiest_day = days[idx]
    average = round(total / len(orders), 2)
    return total, average, busiest_day

days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
orders = [30, 40, 35, 50, 45, 60, 25]
total_orders, avg_orders, busiest = weekly_summary(days, orders)
print(total_orders, avg_orders, busiest)

midweek_days = ['Tue', 'Wed', 'Thu']
midweek_orders = [32, 48, 41]
mid_total, mid_avg, mid_busiest = weekly_summary(midweek_days, midweek_orders)
print(mid_total, mid_avg, mid_busiest)

def tiffin_report(days, orders, price=80, discount_rate=0.0):
    total_orders, avg_orders, busiest = weekly_summary(days, orders)
    revenue = total_orders * price * (1 - discount_rate)
    fees = total_orders * delivery_charge(5)
    print('Revenue:', revenue, 'Fees:', fees)
    return revenue, fees

tiffin_report(days, orders)
tiffin_report(days, orders, discount_rate=0.1)
