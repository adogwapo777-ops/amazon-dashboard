"""Step 2 - Clean amazon.csv (Kaggle: karkavelrajaj/amazon-sales-dataset)."""
import pandas as pd

raw = pd.read_csv("amazon.csv")
log = [f"Raw data: {raw.shape[0]} rows x {raw.shape[1]} columns"]
df = raw.copy()

# 1. Remove currency symbols / commas / % and convert to numbers
for c in ["discounted_price", "actual_price"]:
    df[c] = df[c].str.replace("[₹,]", "", regex=True).astype(float)
df["discount_percentage"] = df["discount_percentage"].str.rstrip("%").astype(float)
df["rating"] = pd.to_numeric(df["rating"], errors="coerce")          # '|' -> NaN
df["rating_count"] = pd.to_numeric(df["rating_count"].str.replace(",", ""), errors="coerce")

# 2. Missing values (1 bad rating '|' + 2 blank rating_count)
before = len(df)
df = df.dropna(subset=["rating", "rating_count"])
log.append(f"Dropped {before - len(df)} rows with missing/invalid rating or rating_count")

# 3. Duplicates: same product_id appears more than once
before = len(df)
df = df.drop_duplicates(subset="product_id", keep="first")
log.append(f"Dropped {before - len(df)} repeated product_id rows (one row per product)")

# 4. Clean category: keep top-level category, make readable
df["main_category"] = (df["category"].str.split("|").str[0]
                       .str.replace("&", " & ").str.replace(r"(?<=[a-z])(?=[A-Z])", " ", regex=True))
df["sub_category"] = df["category"].str.split("|").str[-1].str.replace("&", " & ")

# 5. Derived metric + sanity checks
df["discount_amount"] = df["actual_price"] - df["discounted_price"]
assert (df["discounted_price"] <= df["actual_price"]).all()
assert df["rating"].between(1, 5).all()

keep = ["product_id", "product_name", "main_category", "sub_category", "actual_price",
        "discounted_price", "discount_amount", "discount_percentage", "rating", "rating_count"]
df = df[keep].reset_index(drop=True)
df.to_csv("amazon_clean.csv", index=False)
log.append(f"Clean data: {df.shape[0]} rows x {df.shape[1]} columns -> amazon_clean.csv")
print("\n".join(log))
print(df.dtypes)
print(df.main_category.value_counts())
