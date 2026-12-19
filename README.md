# Kitaplık — Modern Bookstore

A responsive Turkish-language bookstore storefront built with HTML, CSS and vanilla JavaScript.

## Features

- Search by book title or author, category filtering and price/rating sorting.
- Product details, favorites and persistent shopping cart.
- Stock-aware quantity controls and Turkish lira formatting.
- Responsive layout and native accessible dialogs.
- Simulated checkout; no real payments or backend.

## Run locally

```bash
git clone https://github.com/cavusogluercument/e-commercesitedesign.git
cd e-commercesitedesign
python -m http.server 8000
```

Open http://localhost:8000. An HTTP server is required to load the JSON catalog.

## Structure

- `index.html` — storefront markup
- `style.css` — responsive design
- `app.js` — catalog and shopping interactions
- `products.json` — sample book data
- `assets/images/books/` — existing cover images

## Validation

Run `node --check app.js` for syntax validation. Browser interaction testing is recommended before deployment.

## Author

Ercüment Çavuşoğlu · [GitHub](https://github.com/cavusogluercument)

Educational demonstration. Prices and inventory are sample data.
