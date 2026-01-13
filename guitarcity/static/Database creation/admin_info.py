import csv

class PreviewProduct:
    def __init__(self, data):
        self.name = data.get('name')
        self.nickname = data.get('nickname')
        self.brand = data.get('brand')
        self.description = data.get('description')
        self.image = data.get('image')
        self.price = float(data.get('price', 0))
        self.on_sale = str(data.get('on_sale', '')).strip().lower() == 'true'
        raw_value = data.get('sale_reduction', '').strip()
        self.sale_reduction = float(raw_value) if raw_value else 0.0
        self.is_new = str(data.get('is_new', '')).strip().lower() == 'true'
        self.stock = int(data.get('stock', 0))
        feature_lines = []
        for i in range(1, 26):
            key = f'f_{i}'
            value = data.get(key.strip(), '')
            if value and value.strip():
                feature_lines.append(value.strip())
        self.features = '\n'.join(feature_lines)
        self.category_slug = data.get('category_slug')

    def __repr__(self):
        return f"<{self.name} | {self.brand} | ${self.price} | New: {self.is_new} | Stock: {self.stock}>"

    def to_seed_format(self, category_var_name='cat_1'):
        return (
            f"Product(category_id={category_var_name}.id, "
            f"name='{self.name}', "
            f"nickname='{self.nickname}', "
            f"brand='{self.brand}', "
            f"description='{self.description}', "
            f"image='{self.image}', "
            f"price={self.price}, "
            f"on_sale={self.on_sale}, "
            f"sale_reduction={self.sale_reduction}, "
            f"is_new={self.is_new}, "
            f"stock={self.stock}, "
            f"features='{self.features}')"
            )

# Load and preview products
products = []

with open('products.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        row = {k.strip(): v for k, v in row.items()} 
        product = PreviewProduct(row)
        products.append(product)

with open('seed_output.py', 'w', encoding='utf-8') as out:
    for p in products:
        line = p.to_seed_format(category_var_name='cat_1')  # Customize var as needed
        out.write(line + '\n')

for p in products:
    print(p.to_seed_format())


