# E&C — Modern Bookstore

A responsive Turkish-language bookstore storefront built with HTML, CSS and vanilla JavaScript.

[![Storefront checks](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/ci.yml/badge.svg)](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/ci.yml)
[![Browser smoke tests](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/browser.yml/badge.svg)](https://github.com/cavusogluercument/e-commercesitedesign/actions/workflows/browser.yml)

**Live demo:** https://cavusogluercument.github.io/e-commercesitedesign/

**Browser screenshots:** [Download the screenshot artifact from the successful run](https://github.com/cavusogluercument/e-commercesitedesign/actions/runs/50505685543).

## Retail-inspired storefront

E&C uses an original blue-and-white visual identity inspired by modern book retailers. The storefront includes a rotating campaign banner with pause controls, popular books ranked by review count, category navigation, calculated discount badges, a maximum-price filter and detailed product dialogs.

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

## Browser testing

```bash
npm install --no-save playwright
npx playwright install chromium
# Start the local HTTP server in a separate terminal
node tests/browser.cjs
```

Screenshots are generated in `screenshots/`. Current workflow artifacts are available under the Actions tab.

## Structure

- `index.html` — storefront markup
- `style.css` — responsive design
- `app.js` — catalog and shopping interactions
- `products.json` — sample book data
- `assets/images/books/` — existing cover images

## Validation

Run `node --check app.js` for syntax validation. Playwright smoke tests cover search, details, favorites, cart persistence, simulated checkout and mobile overflow. The browser workflow also captures desktop, mobile and cart screenshots as an artifact.

## Author

Ercüment Çavuşoğlu · [GitHub](https://github.com/cavusogluercument)

Educational demonstration. Prices and inventory are sample data.

## Multi-department catalog

The demo now contains 100 products across books, stationery, music, games and technology. Non-book items are fictional examples with shared category illustrations, not real offers. Dedicated product pages use `product.html?id=1` style URLs and share the local browser cart with the storefront. No account authentication, payment processing or server-side order storage is provided.

### Expanded demo catalog
100 entries: 12 books and 22 entries each in stationery, music, games and technology. Non-book images remain category placeholders; prices and inventory are illustrative.
