
import pandas as pd


def read_orders(path="data/raw/orders.csv"):
    """Read the raw orders CSV."""
    return pd.read_csv(path)


def read_tickets(path="data/raw/tickets.csv"):
    """Read the raw tickets CSV."""
    return pd.read_csv(path)


def audit_orders(df):
    """Return a structured audit of the orders DataFrame."""
    return {
        "shape": df.shape,
        "data_types": df.dtypes,
        "missing_values": df.isnull().sum(),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_description": df.describe()
    }


def clean_orders(df):
    """
    Remove exact duplicate rows, parse dates, impute missing values,
    and flag high-value outliers using the IQR rule.
    """
    cleaned = df.copy()

    # Remove exact duplicate rows, keeping the first occurrence
    cleaned = cleaned.drop_duplicates(keep="first").copy()

    # Convert dates using the specified day-month-year format
    cleaned["order_date"] = pd.to_datetime(
        cleaned["order_date"],
        format="%d-%m-%Y"
    )

    # Fill missing values using column medians
    cleaned["restaurant_rating"] = cleaned["restaurant_rating"].fillna(
        cleaned["restaurant_rating"].median()
    )

    cleaned["customer_age"] = cleaned["customer_age"].fillna(
        cleaned["customer_age"].median()
    )

    # Identify high-value orders using the IQR rule
    q1 = cleaned["order_value_inr"].quantile(0.25)
    q3 = cleaned["order_value_inr"].quantile(0.75)
    iqr = q3 - q1

    upper_fence = q3 + 1.5 * iqr
    lower_fence = q1 - 1.5 * iqr

    cleaned["is_high_value_order"] = (
        (cleaned["order_value_inr"] < lower_fence) |
        (cleaned["order_value_inr"] > upper_fence)
    )

    return cleaned
