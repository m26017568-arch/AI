# frame and form

A minimal, mobile-friendly Django clothing store with Cash on Delivery checkout (PKR), built-in Django admin dashboard (`/admin`), Supabase Postgres (transaction pooler), and Vercel deployment config.

## Features
- Responsive product catalog with category filters and search
- Product detail pages with size selection
- Session-based shopping bag (add, update quantity, remove)
- Cash on Delivery checkout in PKR (name, phone, address)
- Product images managed via direct HTTPS links (no file uploads)
- Built-in Django admin (`/admin`) dashboard showing total orders, pending orders, total sales, delivered sales, active products, and inline order status management
- 8 sample clothing products via `python manage.py seed_products`

## Quick Setup After Pasting `DATABASE_URL`

1. Open `.env` and paste your Supabase **Transaction pooler** URL (port `6543`) after `DATABASE_URL=`.
2. Run migrations, add the 8 sample products, and create your admin account:
   ```powershell
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py seed_products
   .\.venv\Scripts\python.exe manage.py createsuperuser
   ```
3. Run locally:
   ```powershell
   .\.venv\Scripts\python.exe manage.py runserver
   ```
   Open `http://127.0.0.1:8000` for the store and `http://127.0.0.1:8000/admin` for your dashboard.

## Deploying to Vercel
1. Push this project to GitHub (`.env` is ignored automatically via `.gitignore`).
2. Import the repo in Vercel.
3. Add these Environment Variables in Vercel **Project Settings → Environment Variables**:
   - `DATABASE_URL` (your Supabase transaction pooler connection string, port `6543`)
   - `SECRET_KEY` (same secret key or a new long random string)
   - `DEBUG` = `False`
4. Deploy. Static files are served via WhiteNoise and the Django app runs through `frame_and_form/wsgi.py`.
