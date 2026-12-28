# Dashboard on Myself

A personal KPI dashboard MVP. The frontend displays KPI values and targets; a FastAPI backend provides a PostgreSQL-backed API for managing them.

## Project Status

The frontend and backend foundations are in place. The frontend's API origin is configured in the `dashboard-api-base` meta tag in `dashboard-mvp.html`; the backend's allowed browser origins are configured with `FRONTEND_ORIGINS`. An in-memory mock API remains available by leaving the meta tag empty. The browser uses Auth0's SPA SDK to sign users in and sends access tokens to protected API routes.

The API verifies Auth0 access-token signatures, issuer, audience, expiry, subject, and the authorized client ID (`azp`, or `client_id` for the RFC 9068 token profile), then scopes dashboard records to the mapped internal user. The Auth0 tenant, SPA/API identifiers, local callback URLs, and user-delegated API access are configured. Local sign-in and first-account setup have been verified: the new account loads six default domains and starts with no KPIs. The local development database is at Alembic revision `20261225_02`. Cross-user isolation and deployed HTTPS checks are still required before relying on personal data. The regression suite uses a disposable PostgreSQL schema created per run, so each test session uses a clean, isolated dataset without needing a separate `TEST_DATABASE_URL`.

The PostgreSQL URL normalization bug was also fixed: the app and tests now convert a raw `postgresql://...` URL to `postgresql+psycopg://...` when needed, which avoids the `ModuleNotFoundError: No module named 'psycopg2'` issue during engine creation.

For a visual map of the current services, API interfaces, data relationships, feature milestones, and next steps, see [architecture.html](./architecture.html).

### MVP Readiness

The project is a working technical foundation, but it is not yet a shippable life-domain app MVP. The browser page has a life-domain overview and numeric/check-in KPI detail views, backed by monthly domain summaries. Check-in KPIs support daily, weekday, and start-date-anchored biweekly schedules, with manual Yes/No answers. API routes require an Auth0 access token and isolate data by user; local sign-in and initial account setup work. Complete cross-user isolation checks and deploy over HTTPS before relying on it with personal data. Legacy shared demo records are not automatically assigned to a signing-in account. Push notifications are not implemented.

The page can be opened in a browser today, but it is not yet installable as a Progressive Web App. A PWA still needs a web app manifest, app icons, HTTPS deployment, and service-worker behavior for caching/offline handling. The frontend also points to a local backend address during development, which is not reachable as-is from another device.

MVP work remaining:

- Verify isolation with at least two Auth0 accounts, repeat sign-in and ownership checks on deployed HTTPS origins, and decide how (or whether) to move development demo records into a real account.
- Plan a welcoming first-run experience: ask users for a preferred display name and use it in the header greeting; offer first-time users a choice to create their first KPI or take a short guided tour, with a way to skip. Persist onboarding state per user across visits and devices. Before implementation, decide whether skipping dismisses onboarding permanently or allows a later reminder.
- Refine and validate the mobile-first overview and domain-detail experience on real phone-sized screens.
- Prepare PWA installation assets and offline/error states, then deploy the frontend and API on secure, reachable origins.
- Expand frontend/mobile tests and pilot with sample data; address backups, monitoring, and account recovery before a broader public release.
- Add push reminders only after authenticated user flows and deployed HTTPS origins are in place.

The backend foundation and API pass the current regression suite (47 tests). The six-month roadmap below is a planning target, not a delivery commitment: aim for a secure private beta and a store-distribution decision, with a store submission only if the product and release-readiness gates are met. A paid public launch or revenue within that period is not assumed.

## Planned Product Pivot: Life-Domain Overview

The product direction is to evolve this KPI dashboard into a smartphone-first overview of a person's life. The home screen will show progress rings for life domains (for example, Health & Fitness, Productivity, Finance, Relationships, and Household), with a score and year-over-year trend for each. Selecting a domain will open a separate view of its individual KPIs and habits.

The first version is planned as an installable Progressive Web App (PWA), keeping the current frontend and FastAPI/PostgreSQL backend where practical. Domain scores will be aggregated from user-defined KPIs and habits. Each KPI belongs to exactly one life domain. Domains will start from a predefined set that users can rename and reorder.

### Agreed First-Pass Scoring Rules

- Start with Health & Fitness, Productivity, Finance, Relationships, Household, and Other. Each KPI belongs to exactly one domain.
- Keep both numeric KPIs and yes/no habits in KPI CRUD. A numeric KPI is scored against its positive target: higher-is-better uses `value / target`; lower-is-better uses `target / value` (a zero value is 100%). Clamp either result to 100%.
- A check-in KPI score is Yes answers divided by expected scheduled dates in the calendar month. The first supported schedules are daily, weekdays, and selected weekdays on an anchored every-two-weeks cycle. An unanswered past expected date counts as No.
- A domain score is the equal-weight average of the available KPI percentages. Numeric KPIs without a recorded value are excluded; if no KPI has a score, show no score.
- Compare the last completed calendar month with the preceding completed month for MoM, and with the matching month one year earlier for YoY. Show the difference in percentage points (for example, 53% to 65% is +12 pp).

### Data Ownership and Future Social Features

The product's core data-ownership rule is that a person's data always belongs to that individual user. In v1, each user's domains, KPIs, facts, and check-ins must be private to that user by default and isolated by authenticated API access. The legacy shared demo account remains development-only and is not accessible through Auth0-authenticated API requests.

Social interaction is a possible v2 direction, not part of the current MVP:

- Let users optionally cheer on friends, encourage them, and celebrate streaks together.
- Explore common goals as explicit collaborative objects.
- Keep personal goals and check-in records owned by their individual users. Any sharing must be opt-in, limited to selected information, and revocable; joining a group must not grant access to someone's entire personal dashboard.

The first release does not need a social feed, messaging, friend graph, or group administration. Before designing those features, validate the desired sharing model with users and then add the smallest permission model that supports it.

### Mobile Distribution Strategy

The near-term strategy is web-first: continue with the current HTML/CSS/JavaScript frontend and FastAPI/PostgreSQL API, make the experience mobile-friendly, and target an installable PWA. The current project is not yet a PWA: it still needs HTTPS deployment, a manifest, app icons, and service-worker behavior.

Do not plan a full native rewrite now. If store distribution or native capabilities become important after the alpha, evaluate a Capacitor shell to reuse the web UI on iOS and Android; an Android Trusted Web Activity is another web-based distribution option. A store wrapper is not a guarantee of acceptance: the app still needs a useful, complete experience, and current store review rules must be checked before submission. Choose a full native client only if validated product needs cannot be served well by the PWA or a hybrid shell.

Store subscriptions also affect architecture and economics. If paid digital features are sold inside store-distributed apps, Apple and Google generally require their in-app billing systems, with regional exceptions and programs that can change. Decide pricing only after validating recurring user value, and verify the rules for the target storefronts before implementing billing.

### Six-Month Roadmap (Planning Window: January-June 2027)

This sequence is an estimate, not a promise. The primary goal is a safe, useful private beta; a public paid launch is not a prerequisite or guaranteed outcome.

1. **January - secure the private alpha.** The v1 ownership boundary is documented: each account accesses only its own data, with no social sharing. Auth0 tenant setup and local sign-in are complete; the API verifies access tokens and scopes dashboard queries by internal user. Next, test isolation with at least two accounts, configure the page API origin and backend CORS allowlist for deployed HTTPS origins, and verify ownership there. Decide whether development demo records should be transferred. Continue phone-sized UI validation and add focused frontend/API tests.
2. **February-March - make the web app installable and pilot it.** Add the PWA manifest, icons, and a service worker with clear offline and error states. Avoid offline writes until their synchronization and conflict behavior are designed. Add operational basics such as backups, monitoring, account recovery, and user data export/deletion. Invite a small group to use the app and measure whether the core overview and check-ins lead to repeat use.
3. **By the end of March - make a distribution decision.** Test the PWA on real iOS Safari and Android Chrome devices. If store presence is a real user or business requirement, build a small Capacitor proof of concept and test its login, navigation, and notification needs. Prefer the PWA if it meets user needs; do not commit to a native rewrite without evidence.
4. **April-May - deepen the chosen path.** Continue improving the PWA if it serves the beta. If store distribution is justified, package the web experience with Capacitor, implement only the required native integrations (for example, push notifications and deep links), and test through private iOS and Android release channels. Validate a pricing hypothesis before building subscriptions; if subscriptions are justified, design cross-platform entitlements and implement billing in line with the applicable store rules.
5. **June - apply a release gate.** Review stability, mobile usability, privacy disclosures, data isolation, backups, support and account deletion, and any billing flows. A private beta or initial store submission is a possible target only if these checks pass; review approval and revenue are not guaranteed. Keep social features outside v1 unless the product direction is explicitly revisited.

The initial implementation slice adds life domains, requires a domain and progress direction when creating a numeric KPI, and preserves existing KPI CRUD. Existing KPIs are migrated to Other so they can be reassigned instead of being classified by guesswork. The domain API supports renaming/reordering domains and returns monthly KPI scores with MoM/YoY trends. The browser overview and domain detail view are implemented; numeric and scheduled Yes/No check-in KPI tracking are supported. Push reminders and longer-term history/reporting remain subsequent work.

### Pivot Plan

1. Agree on the initial domain list and define how domain progress and year-over-year change are calculated, including lower-is-better KPIs and missing data.
2. Add a user-owned life-domain model. Keep the existing `User`, `MetricCatalog`, `Fact`, `Goal`, and dashboard layout models where they remain useful.
3. Add a `domain_id` foreign key to `Goal`, the user-specific KPI/goal record, so each KPI has one domain assignment. Do not put this assignment on `MetricCatalog`, since a metric definition can be reused and domain ownership is per user's KPI.
4. Introduce versioned database migrations and migrate existing KPIs into appropriate domains, with a safe fallback for unclassified records.
5. Keep KPI create, read, update, and delete (CRUD) functionality. Extend KPI creation and updates to accept a domain, and include domain information in KPI responses.
6. Add API support for listing, renaming, and reordering a user's predefined domains, plus a domain-summary response containing its score, trend, and associated KPIs.
7. Change the home screen from individual KPI cards to one progress ring per life domain. The first UI slice is implemented: monthly numeric/check-in summaries appear on the overview, and selecting a domain opens its KPI view with recent check-in history.
8. Make the current frontend mobile-first and PWA-installable, including manifest, service worker, and appropriate mobile navigation and offline/error states.
9. Add scheduled yes/no check-ins as dated records and include them in progress calculations. The first daily, weekday, and biweekly schedules plus manual answers are implemented. Add push subscriptions and reminders after the core PWA and authenticated user flows are in place.
10. Expand backend and frontend tests for domain assignment, score aggregation, trends, check-in history, user-data isolation, and the new mobile flows; pilot with sample data before relying on migrated real data.

The existing PostgreSQL setup, FastAPI service, SQLAlchemy models, KPI CRUD, facts, and goals are intended to be retained and evolved rather than replaced. Auth0-backed user mapping and per-user API scoping are implemented, and local sign-in is verified; cross-user isolation on a deployed HTTPS setup must be completed before relying on personal data. Keep legacy demo records out of personal accounts unless a deliberate transfer is approved. Push notifications also require a secure deployed origin.

## Project Structure

- `dashboard-mvp.html`, `style.css`: Dashboard page and styling.
- `js/api.js`: API client and in-memory mock API.
- `js/state.js`: Frontend KPI state.
- `js/render.js`: KPI loading and rendering.
- `js/modal.js`: KPI form and modal interactions.
- `js/main.js`: Page initialization.
- `backend/app/main.py`: FastAPI routes and request/response models.
- `backend/app/models.py`: SQLAlchemy database models.
- `backend/app/db.py`, `backend/app/config.py`: Database connection and settings.
- `backend/alembic/`: Versioned database migrations.
- `backend/tests/`, `backend/TESTING.md`: Backend regression tests and test instructions.
- `backend/requirements-dev.txt`: Development-only test dependencies.
- `backend/create_schema.py`: Initializes a new schema or applies pending migrations.
- `backend/seed_demo_checkins.py`: Explicitly seeds the shared demo account with five weeks of sample check-in data.
- `backend/validate_db.py`: Checks database configuration and connectivity.
- `scripts/Stop-Backend.ps1`: Stops the local Uvicorn backend process.

## Requirements

- Python 3
- A reachable PostgreSQL database
- Windows PowerShell for the commands below

## Setup

From the project root, create and activate a virtual environment and install the backend dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Create a local `.env` file based on `.env.example`, then set `DATABASE_URL` to your PostgreSQL connection string. Keep credentials in `.env`; do not commit them.

### Configure Auth0 for the Browser

Create an Auth0 **Single Page Application** and an Auth0 **API**. Set the API signing algorithm to `RS256` and use its identifier as `AUTH0_AUDIENCE`. Add these local URLs to the SPA's allowed callback and logout URLs:

- `http://127.0.0.1:5500/dashboard-mvp.html`
- `http://localhost:5500/dashboard-mvp.html`

Add `http://127.0.0.1:5500` and `http://localhost:5500` as allowed web origins, then put the tenant domain, SPA client ID, API identifier, and local frontend origins in `.env` as `AUTH0_DOMAIN`, `AUTH0_CLIENT_ID`, `AUTH0_AUDIENCE`, and `FRONTEND_ORIGINS`. For deployment, add the deployed frontend URL to Auth0's allowed callback, logout, and web-origin lists; set `FRONTEND_ORIGINS` to a JSON array containing that exact origin; and update the `dashboard-api-base` meta tag to the deployed API origin. The client ID is public; **do not add an Auth0 client secret to the SPA or commit it**. The API returns only those public client settings from `/api/auth/config`.

The dashboard uses user-delegated Authorization Code + PKCE, not machine-to-machine access. In the Auth0 API's **Application Access Policy**, allow user-delegated access for the SPA. If the policy is set to per-app authorization, grant user-delegated access to the SPA application; machine-to-machine access is not needed for this dashboard.

Existing shared demo data is not automatically assigned to the first person who signs in. That avoids silently making one account the owner of data intended for development/testing.

Create the database schema or apply pending migrations from the `backend` directory:

```powershell
Set-Location backend
python create_schema.py
```

## Run the Application

### Backend

From the `backend` directory, with the project virtual environment active:

```powershell
python -m uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`. Check `http://127.0.0.1:8000/health` for the health endpoint and `http://127.0.0.1:8000/docs` for FastAPI's interactive API documentation.

### Frontend

With the backend running, serve the frontend from the project root so browser requests are sent from an allowed local web origin:

```powershell
python -m http.server 5500 --bind 127.0.0.1
```

Open `http://127.0.0.1:5500/dashboard-mvp.html`. `dashboard-mvp.html` points to the local FastAPI backend at `http://127.0.0.1:8000`; clear the `dashboard-api-base` meta tag's `content` value to use the in-memory mock instead.

To load the requested five-week examples into the shared demo account, apply the schema migration first, then run this explicitly from `backend`:

```powershell
python seed_demo_checkins.py
```

The script adds Steps (target 8,000) and Glasses of water (target 8), with daily Yes/No answers. Re-running it fills in missing sample dates without replacing existing answers. These are demo records in the shared account, not private user data.

## Testing

From the `backend` directory, install development dependencies and run the suite:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The VS Code task **Run Backend Tests** runs the suite with the project's virtual environment. See [backend/TESTING.md](backend/TESTING.md) for coverage and the separate PostgreSQL test-database requirements.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Check that the API is running. |
| `GET` | `/api/auth/config` | Return the public Auth0 SPA configuration (never a client secret). |
| `GET` | `/api/domains` | List the authenticated user's life domains in display order. |
| `PATCH` | `/api/domains/{domain_id}` | Rename a life domain. |
| `PUT` | `/api/domains/order` | Set the complete life-domain order using domain IDs. |
| `GET` | `/api/domains/{domain_id}/summary` | Return the domain's last-completed-month score, MoM/YoY changes, and KPIs. |
| `GET` | `/api/kpis` | List KPIs for the authenticated user. |
| `POST` | `/api/kpis` | Create a KPI. |
| `PUT` | `/api/kpis/{kpi_id}` | Update KPI details or its check-in schedule. |
| `POST` | `/api/kpis/{kpi_id}/checkins` | Record or correct a scheduled Yes/No answer for a date. |
| `DELETE` | `/api/kpis/{kpi_id}` | Delete a KPI. |

A numeric KPI response contains `id`, `metric_type`, `name`, `domain_id`, `domain_name`, `direction`, `value`, `has_value`, `target`, and `unit`. `has_value` distinguishes an actual zero reading from a KPI with no recorded value yet. For a check-in KPI, create with `tracking_mode: "checkin"`, a cadence (`daily`, `weekdays`, or `biweekly`), and a `schedule_start_date`; biweekly KPIs also require selected weekdays numbered Monday=0 through Sunday=6. Existing KPIs default to numeric tracking.

Except for `GET /health` and the public `GET /api/auth/config`, API routes require `Authorization: Bearer <Auth0 access token>`. The API validates the Auth0 issuer, API audience, signature, expiry, subject, and authorized client ID (`azp` in Auth0's default token profile or `client_id` in RFC 9068). It maps the verified subject to an internal user and never accepts a user ID from the browser as the authorization identity.

The domain summary selects the latest numeric fact for each KPI within each completed UTC calendar month. A check-in KPI is scored as Yes answers divided by scheduled dates in that calendar month; past unanswered scheduled dates count as No. The domain averages available KPI scores equally and reports MoM/YoY score differences in percentage points. Numeric progress is capped at 100%; a zero value for an `at_most` KPI scores 100%.

## Data Model

The database models cover users, life domains, metric definitions, recorded facts, scheduled goals, check-in answers, dashboard layouts, external connections, and sync runs. Each goal/KPI references one life domain and stores either numeric tracking or its check-in schedule; editable KPI names and units are stored on the user-owned goal rather than the shared metric definition. The pair of Auth0 `iss` and `sub` claims maps to a unique internal user; each protected request resolves that identity and scopes related rows by `user_id`. Existing shared demo-account data remains unassigned and is not exposed to new Auth0 accounts. External data synchronization is not implemented as a user-facing flow.

## Known Limitations

- The frontend uses mock data when the `dashboard-api-base` meta tag in `dashboard-mvp.html` is empty; the checked-in page points to the local API.
- The local Auth0 sign-in flow works, but cross-user isolation and production HTTPS origins are not yet verified. Never put an Auth0 client secret in browser code.
- Preferred-name capture and the first-login choice to create a KPI or take a short tour are planned but not implemented. The user chose to persist onboarding per account; whether a skipped onboarding should reappear later remains undecided.
- Existing records under the legacy shared demo account are not automatically transferred to the first authenticated user.
- The VS Code backend tasks currently contain machine-specific paths and may need adjustment to work on another computer.