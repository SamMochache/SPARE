# SPARE — Automotive Parts Management

SPARE is a web application for managing an automotive spare-parts business. It brings together point-of-sale sales, products, branch stock, purchasing, suppliers, customers, staff access and business reports.

This repository is the source of truth for the application. A new developer should be able to understand, run, maintain and deploy SPARE by following the guides below. A shop owner or staff member can use the operating guide without needing to understand the code.

## Start here

| If you are… | Read this |
|---|---|
| A shop owner, manager, cashier, inventory clerk or accountant | [User and operations guide](docs/USER_GUIDE.md) |
| A developer taking over the project | [Developer and handover guide](docs/DEVELOPER_GUIDE.md) |
| Responsible for production hosting and recovery | [Developer guide — configuration, deployment and backups](docs/DEVELOPER_GUIDE.md#configuration-and-secrets) |

## What the application contains

- **Dashboard and reports:** business overview, sales summaries and inventory information.
- **Point of Sale (POS):** record counter sales, calculate totals on the server and reduce branch stock.
- **Products and categories:** maintain product names, SKU, brand, barcode, category and prices.
- **Inventory:** see stock by branch, receive stock without a purchase order, make controlled adjustments and review movement history.
- **Purchasing:** maintain suppliers, create purchase orders and receive all or part of an order into a branch.
- **Sales history and returns:** review completed sales and record authorised returns/refunds.
- **Customers:** maintain customer profiles and branch-attributed customer account entries.
- **Staff and branches:** manage staff accounts, roles, branch assignment and branch records.
- **Settings:** access account/profile settings.

The application is under active development. The customer directory is connected to the API, but the POS customer picker is still prototype data. Credit limits and credit-sale ledger entries exist, but complete credit payment collection, balances and statements are not yet a finished customer-account workflow. M-Pesa references can be recorded but are not verified against Safaricom. Card and bank payments are recorded as methods; no payment-provider settlement integration is included. VAT calculation and KRA eTIMS integration are not implemented. See the guides for operational cautions.

## Technology

| Area | Technology | Purpose |
|---|---|---|
| Frontend | React 18, TypeScript, Vite | Browser interface |
| Styling and UI | Tailwind CSS, Lucide icons, Framer Motion | Layout, icons and interactions |
| Charts | Recharts | Dashboard/report visualisations |
| Backend | Python, Django 5.2, Django REST Framework | Business rules and API |
| Authentication | Simple JWT | Access and refresh tokens |
| API documentation | drf-spectacular / Swagger UI | API schema and developer reference |
| Database | PostgreSQL (Neon in hosted environments) | Persistent application data |
| Production hosting | Vercel | Application deployment |

## Repository structure

```text
SPARE/
├── frontend/                 # React + TypeScript web application
│   ├── public/               # Static assets, including favicon
│   └── src/
│       ├── api/              # Shared API client and request handling
│       ├── components/       # Reusable UI and application layout
│       ├── contexts/         # Authentication and shared app state
│       ├── data/             # Navigation and static UI definitions
│       ├── pages/             # Dashboard and application screens
│       └── ...
├── backend/                  # Django REST API
│   ├── config/               # Settings, root URLs, WSGI and ASGI
│   ├── apps/
│   │   ├── accounts/         # Users, roles, branches and permissions
│   │   ├── catalog/          # Categories and products
│   │   ├── core/             # Shared services and notifications
│   │   ├── customers/        # Customer profiles and account entries
│   │   ├── inventory/        # Stock balances and stock movements
│   │   ├── purchasing/       # Suppliers and purchase orders
│   │   ├── reporting/        # Dashboard and reporting endpoints
│   │   └── sales/            # Sales, sale items and returns
│   ├── manage.py
│   └── requirements.txt
└── docs/
    ├── USER_GUIDE.md         # How to operate the application
    └── DEVELOPER_GUIDE.md    # How to develop, deploy and maintain it
```

## Run locally

You need Git, Node.js/npm and Python installed. PostgreSQL is recommended for realistic development. SQLite is available for quick local checks only.

### 1. Get the code

```bash
git clone https://github.com/SamMochache/SPARE.git
cd SPARE
```

### 2. Start the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

Create `.env` in `backend/` and configure at least:

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173
CSRF_TRUSTED_ORIGINS=http://localhost:5173
# For PostgreSQL, add DATABASE_URL. Example format:
# DATABASE_URL=postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require
```

Do not commit real secrets or database credentials. For local development, use a separate database from production.

Then run:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs at `http://localhost:8000`. The Django admin is at `http://localhost:8000/admin/`. The first superuser can sign into the API, but set the account's application role to `owner` in Django admin before using owner-only business screens. Keep owner accounts unassigned to a branch unless there is a specific operational reason to assign one.

### 3. Start the frontend

Open a second terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Start the app:

```bash
npm run dev
```

Open the Vite URL shown in the terminal, normally `http://localhost:5173`, and sign in with the backend account.

### Useful checks

Run from `backend/`:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Run from `frontend/`:

```bash
npm run lint
npm run build
```

## API and security

- API routes are versioned under `/api/v1/`.
- JWT login: `POST /api/v1/auth/token/`.
- Token refresh: `POST /api/v1/auth/token/refresh/`.
- Current signed-in user: `GET /api/v1/auth/me/`.
- Logout/refresh-token blacklist: `POST /api/v1/auth/logout/`.
- Health endpoint: `/api/v1/health/`.
- API schema and Swagger UI are restricted to Django administrators in the configured deployment.
- Most API endpoints require authentication. The backend, not the browser, is responsible for permissions, branch scoping, validation, stock updates and sale totals.
- Access tokens are short-lived; the frontend refreshes sessions when an API request receives an authentication failure. Refresh-token rotation is enabled.

Never expose `.env`, database URLs, JWT secrets or production credentials. Do not use the Django development server as the production server.

## Business workflow at a glance

1. An owner creates branches and staff accounts.
2. Staff maintain categories and products.
3. Inventory is added either by receiving a purchase order or by recording a manual stock receipt.
4. Cashiers record sales in POS. The backend checks stock and prices and creates stock movements.
5. Managers/owners review sales and authorise returns.
6. Owners and authorised staff review reports for their permitted branch scope.

**Avoid double receiving:** if stock is received against a purchase order, do not also use the manual inventory receipt for the same goods. Both workflows update the same stock balance.

## Documentation and project ownership

The documentation in `docs/` is intended to be maintained alongside the code. When a feature, environment variable, API route, permission or operating procedure changes, update the relevant guide in the same pull request. Keep production access in organisation-managed accounts, use more than one trusted administrator, and store credentials in the hosting provider's secret manager rather than in this repository.

For full setup, architecture, deployment, troubleshooting and handover instructions, see the [Developer and handover guide](docs/DEVELOPER_GUIDE.md). For daily business operations, see the [User and operations guide](docs/USER_GUIDE.md).
