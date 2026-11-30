# TripSense — Flask travel planner and booking starter

A full-stack college-project starter with Flask, SQLite, user/admin roles, saved travel plans, package booking records, invoice PDF generation, optional OpenAI itinerary generation and optional Razorpay TEST checkout.

## 1. Requirements
- Python 3.10 or newer
- VS Code
- Internet for Bootstrap, fonts, sample destination photos and optional providers

## 2. Open in VS Code
1. Extract `TripSense.zip`.
2. VS Code → File → Open Folder → choose the `TripSense` folder.
3. Open Terminal → New Terminal.

## 3. Create virtual environment
Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again. Or use Command Prompt: `.venv\Scripts\activate.bat`.

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 4. Install dependencies and environment
```bash
pip install -r requirements.txt
```
Copy `.env.example` to `.env`. Set a long random `SECRET_KEY`. Optional:
- `OPENAI_API_KEY`: enables personalized AI itinerary generation. Without it, planner clearly labels its generated sample as demo mode.
- `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`: Razorpay TEST credentials from your Razorpay dashboard. No payment is marked successful unless the server verifies the payment signature.
- `ADMIN_EMAIL`: set this to the email you will register with, before registering. That account receives the admin role. Never expose this setting or admin credentials publicly.

## 5. Initialize the database
```bash
flask --app app init-db
```
This creates `database/tripsense.db` and adds sample destinations/packages.

## 6. Run
```bash
python app.py
```
Open http://127.0.0.1:5000

## 7. First login / admin access
- Register a normal account at `/register`.
- To create the first admin safely for a local demo: stop the app, set `ADMIN_EMAIL=your-register-email@example.com` in `.env`, then register that email. The role is assigned only during registration. If you already registered it, use a database admin operation rather than exposing an admin signup page.
- Admin dashboard: `http://127.0.0.1:5000/admin/`
- Non-admin users receive HTTP 403 when attempting admin routes.

## 8. Test the booking flow
1. Register/login.
2. On the homepage, select a package → View & book.
3. Choose date and traveller count → Continue to payment.
4. Without Razorpay test credentials, the app explicitly reports payments are disabled and does not confirm the booking.
5. With valid Razorpay TEST keys, create an order and complete a test checkout. The server verifies the signature before changing booking status to Confirmed.
6. View history in My Dashboard; download invoice PDF.

## 9. AI itinerary
Open AI Planner while logged in, enter trip details and generate. With a valid OpenAI key, output is generated in the chosen language. Without a key, a labelled sample itinerary is generated. AI suggestions are not live hotel inventory, transport schedules, weather data or reservations.

## Current scope / production checklist
- Forgot-password route is intentionally informational until a secure email token flow and mail provider are configured.
- Language selector stores the chosen preference; complete website translation catalogs are not included yet. AI itinerary output supports the chosen language.
- Maps, live weather, email confirmation and review submission are extension points, not represented as active integrations.
- Admin supports basic create/delete for destinations and packages, user listing, booking status updates and analytics. Add/edit forms, audit logs, CSRF protection, rate limiting, production migrations and stronger deployment configuration before public production use.
- Cancellation of a confirmed/paid booking is intentionally not automatic; refunds require provider-side processing and review.
- Set `FLASK_DEBUG=false`, a secure secret, HTTPS, production database, backups and a production WSGI server before deployment.
