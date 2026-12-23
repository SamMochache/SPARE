# SPARE Developer and Handover Guide

This document is for developers, technical support staff and administrators taking over SPARE. It explains the architecture, code locations, local setup, database, deployment, security and routine maintenance.

## 1. Project overview

SPARE is a two-part web application:

1. The **frontend** is a React single-page application. It displays screens, collects user input and calls the backend API.
2. The **backend** is a Django REST Framework application. It authenticates users, checks permissions, validates data, applies business rules and reads/writes the database.

The frontend must not be treated as the source of truth for prices, totals, permissions or stock. Those rules belong on the backend.

## 2. Technology and dependencies

- Python 3.11+ recommended; Django dependencies are listed in `backend/requirements.txt`.
- Django 5.2 and Django REST Framework.
- Simple JWT for access/refresh authentication and refresh-token blacklisting.
- PostgreSQL for persistent shared data. Hosted production database is Neon.
- React 18, TypeScript, Vite 5 and React Router.
- Tailwind CSS, Lucide React, Framer Motion, Recharts and Sonner.
- Vercel for hosting/deployment.

Use the lockfile and package manager files in the repository when installing frontend dependencies. Do not casually upgrade major framework versions during unrelated work.

## 3. Architecture and request flow

A normal request follows this path:

1. A user interacts with a page under `frontend/src/pages/`.
2. The page calls the shared API client in `frontend/src/api/client.ts`.
3. The client sends a request to the configured `VITE_API_BASE_URL`, attaching the JWT access token for authenticated requests.
4. Django routes the URL through `backend/config/urls.py` into the relevant app's URL configuration and view.
5. The view checks authentication, role and branch access.
6. A serializer validates input and output.
7. Django models and database transactions apply the business operation.
8. The API returns JSON. The frontend updates the screen.

The frontend refresh client coordinates concurrent refresh requests because refresh-token rotation is enabled. Do not bypass the shared API client with ad-hoc fetch calls unless there is a clear reason and equivalent authentication/error handling is added.

## 4. Main code areas

### Frontend

- `src/App.tsx`: routes and authenticated application shell.
- `src/api/client.ts`: API base URL, bearer token, refresh flow and API errors.
- `src/contexts/AuthContext.tsx`: login, current-user state, logout and expired-session handling.
- `src/contexts/AppDataContext.tsx`: shared application data context.
- `src/components/`: reusable controls and layout.
- `src/pages/`: screen-level features.
- `src/data/navigation.ts`: navigation labels, paths and readiness descriptions.
- `public/`: static public assets.

### Backend

- `config/settings.py`: Django configuration and environment variables.
- `config/urls.py`: API routing, authentication, health and admin documentation.
- `apps/accounts/`: custom user model, branch model, staff and role/branch permissions.
- `apps/catalog/`: product and category records.
- `apps/inventory/`: current branch stock and stock movement audit records.
- `apps/purchasing/`: suppliers, purchase orders, order lines and goods receiving.
- `apps/sales/`: sales, sale lines, checkout and returns.
- `apps/customers/`: customer profiles and customer account entries.
- `apps/reporting/`: dashboard and report queries.
- `apps/core/`: shared application functionality, including notifications.

Within each Django app, inspect `models.py`, `serializers.py`, `views.py`, `permissions.py`, `urls.py` and `migrations/` as present. Models describe stored data; serializers validate and shape API data; views coordinate requests; permissions control access; migrations change the database schema.

## 5. Data model in plain language

- **Branch:** a physical shop/location.
- **User:** a staff login with a role and, for ordinary staff, a branch assignment.
- **Category and Product:** the catalogue and the identifiers/prices used by the POS and inventory.
- **StockBalance:** the current quantity of one product at one branch. There is one balance per branch/product pair.
- **StockMovement:** the history of receipts, sales, returns and adjustments. It is the audit trail for stock changes.
- **Supplier:** supplier contact and terms.
- **PurchaseOrder and PurchaseOrderItem:** what a branch orders, the ordered quantities, unit costs and received quantities.
- **Sale and SaleItem:** a completed transaction and a snapshot of the sold product/price.
- **SaleReturn and SaleReturnItem:** approved returned quantities and refund records.
- **Customer:** shared customer identity/profile.
- **CustomerAccountEntry:** a branch-attributed financial ledger entry for supported credit-sale operations.
- **Notification:** a message for an application user.

Foreign keys protect transaction history from accidental deletion. Do not remove sales, returns, stock movements or account entries to correct a mistake. Use the supported business workflow or a reviewed data-repair procedure.

## 6. Branch scope and roles

Owners and Django superusers can access business-wide data where the relevant view permits it. Other staff are generally restricted to their assigned branch. Unassigned non-owner users should not be given operational access.

Roles include owner, manager, cashier, inventory and accountant. The definitive rules are in the backend permission classes and views, not just the frontend navigation.

Important business controls include:

- Branch staff must not read or change another branch's protected records.
- Owners must specify a branch for operations that require a physical location.
- Only authorised roles can create branches or manage staff at the relevant privilege level.
- Discounts and sales returns/refunds require owner/manager approval.
- Stock changes are performed through receiving, sale, return or adjustment operations, not by editing the stock balance directly.

When changing permissions, add or update backend tests. Hiding a button is not security.

## 7. Local development setup

### Requirements

- Git.
- Python compatible with Django 5.2 (Python 3.11 or later recommended).
- Node.js 18+ and npm.
- PostgreSQL for production-like testing. SQLite is available for quick local checks.

### Backend

```bash
git clone https://github.com/SamMochache/SPARE.git
cd SPARE/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env` in `backend/`:

```env
DJANGO_SECRET_KEY=use-a-long-random-secret
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173
CSRF_TRUSTED_ORIGINS=http://localhost:5173
# Use a dedicated local PostgreSQL database for integration work:
# DATABASE_URL=postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require
```

Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open Django admin at `http://localhost:8000/admin/`. Set the initial superuser's application role to `owner` in admin. A superuser has Django administrative privileges, but the app's role field is also used by business views. Keep the initial owner account secure and create separate staff accounts for daily use.

### Frontend

In another terminal:

```bash
cd SPARE/frontend
npm install
```

Create `.env.local`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Then:

```bash
npm run dev
```

Open the local Vite URL, normally `http://localhost:5173`.

## 8. Environment variables and secrets

| Variable | Used by | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | Backend | Secret used by Django cryptographic functions. Required in Vercel; keep private. |
| `DJANGO_DEBUG` | Backend | Enables debug mode only outside Vercel. Use false in production. |
| `DJANGO_ALLOWED_HOSTS` | Backend | Comma-separated hostnames accepted by Django. |
| `DATABASE_URL` | Backend | PostgreSQL connection URL. |
| `CORS_ALLOWED_ORIGINS` | Backend | Frontend origins allowed to call the API. |
| `CSRF_TRUSTED_ORIGINS` | Backend | Trusted origins for CSRF checks. |
| `API_ANON_RATE` | Backend | Anonymous API throttle, default `60/hour`. |
| `API_USER_RATE` | Backend | Authenticated API throttle, default `3000/day`. |
| `LOGIN_RATE` | Backend | Login throttle, default `5/minute`. |
| `TOKEN_REFRESH_RATE` | Backend | Refresh throttle, default `30/hour`. |
| `ACCESS_TOKEN_MINUTES` | Backend | Access token lifetime, default 15 minutes. |
| `REFRESH_TOKEN_DAYS` | Backend | Refresh token lifetime, default 7 days. |
| `VITE_API_BASE_URL` | Frontend build | Public base URL of the Django API. It is not a secret. |

Set backend variables in the hosting provider's environment-variable settings. Set the frontend variable in the frontend build environment. Changing a frontend `VITE_*` variable normally requires a new frontend build/deployment.

Never place a database password, Django secret, provider key or private token in frontend variables, source code, screenshots, issue comments or commits. Rotate credentials immediately if exposed.

## 9. Database and migrations

Django migrations are the version-controlled history of database schema changes.

When changing a model:

1. Update the model in the correct app.
2. Run `python manage.py makemigrations`.
3. Read the generated migration and confirm dependencies/operations.
4. Run `python manage.py migrate` against a disposable local database.
5. Run tests and inspect migration status.
6. Commit the model and migration together.

Useful commands:

```bash
python manage.py showmigrations
python manage.py makemigrations --check --dry-run
python manage.py migrate --plan
python manage.py migrate
```

Never manually delete or edit rows in `django_migrations` to resolve a migration conflict. Do not run destructive SQL in production without a verified backup, a reviewed plan and explicit approval. Take a Neon restore point/snapshot before risky schema or data work.

## 10. API map

All application API routes are under `/api/v1/`.

| Area | Main route(s) |
|---|---|
| Authentication | `auth/token/`, `auth/token/refresh/`, `auth/logout/`, `auth/me/` |
| Staff and branches | `auth/users/`, `auth/branches/` |
| Categories and products | `categories/`, `products/` |
| Inventory | `stock-balances/`, `stock-movements/`, `stock/` |
| Suppliers and purchase orders | `suppliers/`, `purchase-orders/` |
| Sales and checkout | `sales/`, `sales/checkout/`, `sales/{id}/returns/` |
| Customers | `customers/` |
| Reports | `reports/dashboard/`, `reports/sales/`, `reports/inventory/`, `reports/top-products/` |
| Health | `health/` |

For the exact methods, serializers and request fields, inspect the relevant app's `urls.py`, `views.py` and `serializers.py`. API schema and Swagger UI are configured at `/api/schema/` and `/api/docs/` and are restricted to Django administrators.

## 11. Core business rules developers must preserve

- Use `Decimal` for money; never use floating-point arithmetic for currency.
- Calculate prices and sale totals on the server. Treat browser values as untrusted.
- Checkout validates active products and stock, applies authorised discounts, writes the sale and sale lines, decreases stock and writes stock movements inside a database transaction.
- Checkout supports an idempotency key to reduce duplicate sales on retries. Preserve this behaviour.
- A purchase order does not change stock when created or marked ordered. Receiving goods updates stock and movement history.
- Manual stock receiving is for stock without a SPARE purchase order. Do not receive the same goods through both paths.
- Stock adjustments require a reason and must not create negative stock.
- Returns must not exceed sold/remaining quantities or the sale amount. Returns add stock back and write movement records.
- M-Pesa references are stored as unverified. Do not describe them as paid/verified without merchant-side reconciliation or a real provider integration.
- Customer profiles are shared, while financial account entries are branch-attributed. Preserve branch scope in queries and permission checks.
- Do not delete historical transactions to repair business mistakes. Add a traceable correction workflow.

## 12. Production deployment

SPARE is deployed using Vercel and a hosted PostgreSQL database. The exact project names, team IDs, domains and credentials are environment-specific; keep them in the organisation's Vercel/Neon accounts, not in this guide.

Before deployment:

1. Confirm the correct Git repository and target branch are linked to Vercel.
2. Confirm the backend and frontend root directories/build settings match the repository layout.
3. Configure all required backend environment variables, including a strong `DJANGO_SECRET_KEY`, `DATABASE_URL`, allowed hosts and CORS/CSRF origins.
4. Configure `VITE_API_BASE_URL` for the public backend URL.
5. Confirm the production database is the intended Neon project/branch.
6. Apply migrations using the approved deployment procedure.
7. Run backend checks and frontend lint/build.
8. Test login, branch access, product listing, stock receiving, checkout and reports in a safe environment.
9. Review Vercel deployment logs and database health before announcing the release.

Vercel deployments may run asynchronously. A created deployment or preview URL is not proof that build, migrations or end-to-end tests succeeded. Verify the deployment state and test the application.

## 13. Backups and recovery

- Keep production data in the managed PostgreSQL/Neon database, not local SQLite.
- Configure Neon snapshots/restore history according to the active plan and business recovery requirements.
- Before destructive maintenance, create a manual snapshot/restore point and confirm the target branch/database.
- Restrict who can restore, delete branches or change backup schedules.
- Test restoration on a separate branch when possible. A backup that has never been tested may not be recoverable when needed.
- Backups protect data; Git protects source code. Neither replaces the other.

Record the snapshot date, database branch, person responsible and reason for the restore point in the organisation's operations log. Do not store database credentials in that log.

## 14. Routine maintenance

### Every change

- Work on a feature branch; do not experiment directly on production.
- Keep changes focused and readable.
- Add or update backend tests for business rules and permissions.
- Update documentation when behaviour, routes, configuration or workflows change.
- Open a pull request and review the diff before merging.

### Before a release

```bash
# backend
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test

# frontend
npm run lint
npm run build
```

Also verify migration plan, deployment logs, environment variables and core workflows. Report tests that were not run honestly; do not label an untested release as verified.

### Ongoing

- Review error logs and failed requests.
- Review inactive staff accounts and remove access when staff leave.
- Rotate credentials after staff/contractor changes or suspected exposure.
- Monitor database usage, connection limits and backup retention.
- Review low-stock and unusual stock movements with the business.
- Keep dependencies updated through planned, tested changes.

## 15. Troubleshooting

| Symptom | What to check |
|---|---|
| Frontend cannot reach API | `VITE_API_BASE_URL`, backend deployment health, CORS origins and network. |
| API returns 401 | Login/session expiry, token refresh endpoint and browser network response. |
| API returns 403 | User role, active status and branch assignment; inspect backend permission class. |
| Product/stock missing | Active status, selected branch and branch-scoped API response. |
| Checkout rejected | Product active status, stock, current selling price, discount permission and payment fields. |
| Purchase order cannot be received | Order status, outstanding quantities, active supplier/branch and product state. |
| Migration fails | Inspect migration graph and `migrate --plan`; do not fake migrations without a reviewed recovery plan. |
| Vercel deployment fails | Inspect build logs, root directory, install/build command and required environment variables. |
| Duplicate sale concern | Search sale history before retrying; inspect idempotency key and server response. |

## 16. Handover checklist

A project is not independent of one developer until the organisation controls the access and operating knowledge.

- [ ] At least two trusted people have appropriate owner/admin access.
- [ ] GitHub repository ownership and branch protection/review arrangements are organisation-managed.
- [ ] Vercel team/project access is not tied to one person's personal account.
- [ ] Neon project ownership, billing and recovery access are organisation-managed.
- [ ] Production secrets are stored in provider secret managers and access is documented securely.
- [ ] Domain registrar and DNS access are organisation-managed.
- [ ] A tested database restore procedure exists.
- [ ] Staff onboarding and offboarding procedures are documented.
- [ ] User guide reflects the live application.
- [ ] Developer guide and environment variables are kept current.
- [ ] Known limitations and unfinished features are visible to future developers and business users.

Do not put passwords or recovery codes in this repository. Store them in an approved password manager and grant access to more than one authorised person.

## 17. Current limitations and future work

The following are not complete production capabilities and must not be represented as implemented:

- Live Safaricom M-Pesa API integration and automatic payment verification/reconciliation.
- Bank/card terminal or payment gateway integration.
- KRA eTIMS and complete VAT/tax calculation/persistence.
- Complete customer credit-account workflow, payment collection and statements.
- Complete supplier invoice and accounts-payable workflow.
- Inter-branch stock transfers and approval workflows.
- Advanced reorder automation and some reporting/export capabilities.
- Full end-to-end test coverage and release automation.

When implementing a future feature, update its backend model/API, frontend workflow, tests, permission rules and this documentation together.
