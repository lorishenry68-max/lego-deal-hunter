
MINIMUM_PROFIT = 20.0

def calculate_profit(
    purchase_price,
    resale_price,
    shipping_in=0,
    buying_fees=0,
    selling_fees=0,
    shipping_out=0,
    missing_parts=0
):
    total_cost = (
        purchase_price
        + shipping_in
        + buying_fees
        + selling_fees
        + shipping_out
        + missing_parts
    )

    profit = resale_price - total_cost

    return round(profit, 2)


def check_deal(profit):
    if profit >= MINIMUM_PROFIT:
        return "BONNE AFFAIRE"
    return "PAS ASSEZ RENTABLE"


if __name__ == "__main__":
    profit = calculate_profit(
        purchase_price=40,
        resale_price=85,
        shipping_in=5,
        buying_fees=0,
        selling_fees=10,
        shipping_out=5,
        missing_parts=0
    )

    print("Bénéfice net :", profit, "€")
    print(check_deal(profit))
