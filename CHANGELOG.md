# Changelog

All notable changes to AgriCore are documented in this file.

The project follows Semantic Versioning:

- MAJOR: incompatible changes
- MINOR: new functionality
- PATCH: backwards-compatible fixes

Releases are created from conventional commits on `main`. Use `feat` for MINOR
releases, `fix` or `perf` for PATCH releases, and `!` or a `BREAKING CHANGE:`
footer for MAJOR releases. Other commit types do not create a release. For each
release, the workflow versions the app, archives `Unreleased` here, generates
`frontend/public/release-notes.json` for the What's New panel, tags the release,
and publishes GitHub release notes.

# AgriCore

AgriCore is a modern farm management system designed to help farmers and farm managers manage agricultural operations, resources, finances, livestock, crops, inventory, and analytics.

## Architecture

- Frontend: Next.js + TypeScript
- Backend: FastAPI + Python
- Database: PostgreSQL
- ORM: SQLAlchemy
- Migrations: Alembic

## [Unreleased]
### Added
- Added a public home landing page for visitors.
- Increased access token lifetime to 24 hours.
- Added ledger expense entries for farm activities with costs, including a migration to link existing activity costs.
- Added activity references and synchronized them with their linked expenses.
- Added inventory category and category-specific unit dropdowns.
- Added total amount and expense-ledger synchronization for received inventory stock.
- Added owner-editable farm settings and corrected farm settings/member navigation.
- Added expiring, single-use farm invitations with email-bound acceptance.
- Added a per-account first-run tour and a global What's New panel.
- Added release-versioned What's New content generated from this changelog.
- Redesigned the farm members and settings pages to match the farm workspace.
- Added authenticated account profile settings with current-password verification and refresh-session revocation.
- Added optional Google Authenticator-compatible two-factor authentication with encrypted TOTP secrets and login verification.

### Fixed
- Routed browser API requests through the Next.js `/backend-api` proxy to avoid mixed-content and direct-browser CORS failures.
- Added a centralized API base URL and updated crop, field, farm member, layout, and password-reset requests to use the same-origin proxy.
- Made optional crop fields nullable in the database model and added an Alembic migration for `planting_date`, `expected_harvest_date`, `actual_harvest_date`, `area_hectares`, and `expected_yield`.
- Fixed crop creation when no actual harvest date or other optional crop details are provided.
- Added a focused crop regression test for creating a crop with no optional fields.
- Fixed field acreage validation at the exact remaining farm capacity.
- Prevented crop planting on fallow fields and rejected past planting or harvest dates.
- Redirected users to the login page when an authenticated API request returns `401`.
- Kept activity-linked expenses synchronized with activity cost, date, and category; those entries must be changed through their activity.

### Changed
- Updated API proxy documentation with `API_PROXY_TARGET` and the backwards-compatible `NEXT_PUBLIC_API_URL` fallback.

## [0.13.2] - 2026-11-05
## Fix
- Fixed database error in vercel. Changed env variable.
- Fixed database migration inconsistencies.
- Ran database migrations.

## [0.13.1] - 2026-10-28
## Fix
- Fixed CORs issue and cropi API registration endpoint.

## [0.13.0] - 2026-10-25

### Added
- **Farm reports API:** Added a farm overview report endpoint at `GET /api/v1/farms/{farm_id}/reports/overview`.
- **Report schemas:** Added structured schemas for farm information, field statistics, activity summaries, irrigation metrics, and financial summaries.
- **Report service:** Added aggregation of field, activity, irrigation, income, and expense data.
- **Date filtering:** Added optional start-date and end-date filters for activities, irrigation sessions, and financial transactions.
- **Currency-aware financial reporting:** Added income, expenses, and net balance summaries grouped by currency.
- **Frontend report types:** Added TypeScript interfaces for report data and date filters.
- **Report API client:** Added an authenticated frontend helper to request farm overview reports.
- **Farm Reports dashboard:** Added a responsive reports page at `/user/farms/[farmId]/reports`.
- **Field analytics:** Added total, active, fallow, and inactive field counts, alongside registered field area.
- **Activity analytics:** Added total activity counts and a breakdown by activity type.
- **Irrigation analytics:** Added irrigation session counts, total duration, and recorded water volume.
- **Financial analytics:** Added per-currency income, expense, and net balance summaries.
- **Date-filter controls:** Added date inputs, filter validation, and a clear-filters action.
- **User feedback states:** Added loading placeholders, error handling, retry controls, and empty-data messaging.

### Changed
- Centralized report requests in `frontend/src/lib/report-api.ts`.
- Kept report data types in `frontend/src/types/report.ts` to improve frontend maintainability.
- Kept financial summaries separated by currency to avoid combining incompatible monetary values.
- Used the existing AgriCore responsive Tailwind styling conventions for the Reports interface.

### Fixed
- Added frontend validation to prevent a report start date from being later than its end date.
- Added handling for missing farm identifiers and unavailable report data.

### Validation status
- Backend endpoint registration and import checks: previously reported as passing.
- Frontend report types and API client TypeScript check: previously reported as passing.
- Reports page TypeScript and lint checks: pending confirmation.
- Backend report-service and endpoint test coverage: pending confirmation.
- Reports navigation activation: pending completion of page validation.



## [0.12.0] - 2026-10-21

### Added
- **Irrigation record model**
  - Added the `IrrigationRecord` database model.
  - Added fields for farm, field, irrigation date, method, duration, water volume, and notes.
  - Included record identifiers and creation/update timestamps.
  - Added database constraints for positive irrigation duration and water volume.
  - Added a composite index to support farm-scoped date queries.
  - Registered the model with the application's model package.

- **Irrigation record schemas**
  - Added request and response schemas for creating, updating, and retrieving irrigation records.
  - Added structured validation for irrigation data.

- **Irrigation record repository**
  - Added database operations for creating, retrieving, listing, updating, and deleting irrigation records.
  - Added farm-scoped record retrieval to support tenant isolation.

- **Irrigation record service**
  - Added business logic for irrigation-record management.
  - Added validation to ensure the selected field belongs to the specified farm.
  - Added safeguards for invalid or missing required values.

- **Irrigation record API**
  - Added endpoints under `/api/v1/farms/{farm_id}/irrigation-records`.
  - Added support for creating, listing, retrieving, updating, and deleting records.
  - Integrated farm-membership and management-permission dependencies.

- **Database migration**
  - Prepared and applied the Alembic migration for the irrigation-record schema, subject to the migration verification completed locally.

- **Frontend integration work**
  - Added TypeScript interfaces for irrigation records and create/update requests.
  - Added an irrigation API client for communicating with the backend.
  - Improved shared API error handling to process unsuccessful HTTP responses and validation errors.
  - Began the irrigation-management page with record entry, history, editing, deletion, and water-usage summaries.

### Improved
- Improved error handling for API requests.
- Improved validation feedback for irrigation-record operations.
- Reinforced farm-scoped access patterns for irrigation data.

### Testing
- Verified irrigation service imports during development.
- Ran backend tests successfully at the reported development checkpoint.
- Frontend lint, build, and end-to-end irrigation workflows remain subject to final verification.

### Known Limitations
- The irrigation frontend is not considered complete until lint, build, and browser tests pass.
- Dedicated automated API tests for irrigation CRUD operations, permission enforcement, and cross-farm access must be verified.
- Ecommerce functionality and broader production-readiness checks remain outside this release's completed scope.

### Notes
- This release introduces irrigation tracking as a dedicated farm-management feature.
- Existing farm and field management workflows are intended to remain compatible.


## [0.11.0] - 2026-10-17

### Added
- Added interactive farm visualization with a canvas for arranging field plots.
- Added rectangular and custom polygon field shapes.
- Added drag-and-drop positioning for field plots.
- Added rectangular plot resizing with canvas-boundary constraints.
- Added custom polygon drawing using canvas points.
- Added field labels, field status indicators, and crop counts.
- Added selected-field details, including area, soil type, description, and status.
- Added crop information displaying crop names, varieties, and statuses.
- Added illustrative crop-growth animation with play, pause, and reset controls.
- Added farm layout persistence through the farm layout API.
- Added frontend TypeScript types for layout data, canvas dimensions, and field geometry.
- Added a farm layout API client for loading and saving layouts.
- Added the `FarmLayout` database model and Alembic migration.
- Added Pydantic schemas for layout requests, responses, and geometry validation.
- Added `FarmLayoutRepository` for layout database operations.
- Added `FarmLayoutService` for layout persistence and field-ownership validation.
- Added farm layout endpoints:
  - `GET /api/v1/farms/{farm_id}/layout`
  - `PUT /api/v1/farms/{farm_id}/layout`

### Changed
- Integrated the farm layout router into the FastAPI application.
- Connected the visualization interface to existing field and crop APIs.
- Integrated the visualization page with existing farm navigation.
- Kept visualization geometry separate from the underlying field and crop records.
- Reused existing authentication and farm membership permissions.

### Security
- Applied existing farm membership permissions to layout retrieval.
- Applied existing owner/manager permissions to layout modifications.
- Validated that layout field IDs belong to the specified farm.
- Added schema validation for canvas dimensions, coordinate bounds, rectangle dimensions, polygon points, and duplicate field IDs.

### Documentation
- Documented the farm visualization feature and its API endpoints.
- Updated the project changelog for version 0.11.0.


## [0.10.0] - 2026-10-15

### Added — Farm Finance Management

- Added the financial transaction model for recording farm income and expenses.
- Added financial transaction schemas for creating, updating, and returning transaction records.
- Added financial transaction repository operations for creating, retrieving, listing, updating, and deleting transactions.
- Added financial transaction service logic for managing farm financial records.
- Added financial summary functionality for calculating income, expenses, and net balance.
- Added support for transaction categories, dates, descriptions, references, and currency codes.
- Added validation for positive transaction amounts and valid transaction types.
- Added validation to ensure income and expense categories match their respective transaction types.
- Added farm-scoped financial API endpoints for creating, listing, retrieving, updating, and deleting transactions.
- Added an API endpoint for retrieving financial summaries.
- Added frontend TypeScript types for financial transactions and summaries.
- Added an authenticated frontend financial API client.
- Added the farm finance management page with transaction creation, filtering, transaction history, and summary cards.

### Security

- Applied farm membership authorization to financial record access.
- Restricted financial record creation, updating, and deletion to authorized farm owners and managers.
- Enforced backend validation and authorization rather than relying on frontend controls.
- Scoped financial records to their associated farms.

### Frontend

- Added income and expense transaction forms.
- Added transaction type and category selection.
- Added transaction date, amount, currency, description, and reference fields.
- Added financial summary cards for income, expenses, and net balance.
- Added transaction filtering by type, category, and date range.
- Added loading, validation, success, and error states.
- Updated the shared API client to handle HTTP 204 No Content responses.

### Validation and Testing

- Verify financial transaction model and schema imports.
- Verify financial API route registration.
- Verify database migrations and resulting schema.
- Test transaction creation, retrieval, updating, and deletion.
- Test income and expense calculations.
- Test role-based permissions and cross-farm access protection.
- Run backend automated tests.
- Run frontend TypeScript checks and linting.
- Verify the frontend production build and manually test the finance page.

### Notes

- This release must not be considered production-ready until database migration verification, automated tests, permission checks, and frontend validation have passed.
- Record any incomplete functionality or additional fixes before finalizing this release.

## v0.9.0 — 2026-10-15

### Added — Livestock Management
- Added livestock data model and database migration.
- Added livestock schemas for creating, updating, and returning livestock records.
- Added repository and service layers for livestock data access and business logic.
- Added livestock API endpoints for creating, listing, retrieving, and updating records.
- Added farm-scoped livestock access and permission checks.
- Added the livestock frontend page at frontend/src/app/user/farms/[farmId]/livestock/page.tsx.
- Added livestock registration and editing forms.
- Added livestock overview statistics and record listing.
- Added search and filtering by species and status.
- Added support for Active, Sold, Deceased, and Missing statuses.

### Validation
- Backend compilation and API route registration checks passed, if confirmed during testing.
- Frontend TypeScript checks passed, if confirmed during testing.
- Record any additional automated or manual tests completed for this release.

### Notes
- Livestock deletion and dedicated livestock transaction/history tracking are not included in this entry.
- Keep the changelog updated as additional features and fixes are implemented.



## [0.8.0] - 2026-10-15

### Added

- Added inventory item schemas for creating, updating, and returning inventory records.
- Added inventory item repository operations for creation, retrieval, filtering, searching, updating, and deactivation.
- Added inventory transaction repository for recording and retrieving stock movements.
- Added inventory service logic for stock receipts, stock usage, and positive or negative stock adjustments.
- Added stock validation to prevent transactions that would result in a negative inventory balance.
- Added database row locking for inventory updates to help prevent conflicting concurrent stock movements.
- Added farm-scoped inventory API endpoints for listing, creating, retrieving, updating, and deactivating inventory items.
- Added endpoints for recording and retrieving transactions for individual inventory items.
- Added TypeScript inventory types and request interfaces.
- Added a frontend inventory API client with authenticated requests, query filtering, and inventory transaction support.
- Started the inventory management page for stock monitoring, item creation, stock movements, and transaction history.

### Changed
- Changed inventory creation so initial stock is introduced through a transaction rather than by directly setting the stock balance.
- Organized inventory functionality into models, schemas, repositories, services, and API routes.
- Kept inventory operations scoped to the relevant farm and subject to backend authorization checks.

### Fixed
- Fixed TypeScript filter-query typing in the inventory API client by making the query builder generic.
- Verified that the inventory API routes appear in the FastAPI OpenAPI schema.
- Verified that the frontend TypeScript check passes after the query-builder correction.

### Notes
- Frontend functional testing and the production build must be completed before declaring this release production-ready.
- Database migration status and automated inventory integration-test results should be verified before release.

## [0.7.0] - 2026-10-13
### Added

- Introduced the Farm Activities feature for recording and tracking farm operations.
- Added support for the following activity types:
    - Planting
    - Irrigation
    - Fertilization
    - Spraying
    - Weeding
    - Pest control
    - Harvesting
    - Land preparation
    - Maintenance
    - Other activities
- Added activity details, including title, date, description, quantity, unit, and cost.
- Added optional associations between activities, farms, fields, and crops.
- Added backend API endpoints for creating, listing, retrieving, updating, and deleting farm activities.
- Added request and response schemas for activity data validation.
- Added repository and service layers for farm activity operations.
- Added farm membership and role-based permission checks for activity management.
- Added validation to ensure associated fields and crops belong to the correct farm.
- Added a frontend page for recording, viewing, editing, and deleting farm activities.
- Added activity history, loading states, empty states, success messages, error messages, and activity cost summaries.
- Added frontend validation for required fields, quantities, and costs.

### Security
- Restricted activity creation, updating, and deletion to authorized farm managers and owners.
- Restricted activity access to authorized farm members.
- Added farm-scoped activity retrieval to prevent access to activities belonging to another farm.
- Added validation for field and crop associations.
- Validation and Testing
- Planned API tests for permissions, farm isolation, invalid inputs, and activity CRUD operations.
- Planned frontend checks using TypeScript, linting, and a production build.

### Notes
- Activity costs represent recorded costs and are not a complete farm accounting or profit calculation.
- Automated tests, migration verification, and production-build checks must pass before this release is considered complete.


## [0.6.0] - 2026-09-15

### Added

- Added Crop domain model with crop lifecycle statuses:
  - PLANNED
  - PLANTED
  - GROWING
  - HARVESTED
  - FAILED
  - CANCELLED
- Added Crop database migration.
- Added Crop-to-Field relationship.
- Added Crop Pydantic schemas for creation, updates, and responses.
- Added Crop repository layer.
- Added Crop service layer.
- Added Crop API endpoints for:
  - Creating crops
  - Listing crops
  - Retrieving a crop
  - Updating crops
  - Deleting crops
- Added farm membership authorization for Crop operations.
- Added Crop frontend types and API client.
- Added Crop management page.
- Added Create Crop form.
- Added Edit Crop functionality.
- Added Delete Crop functionality.
- Added crop status display and production summaries.
- Added client-side Crop form validation.
- Added loading, error, and saving states.

### Security

- Restricted Crop creation, updating, and deletion to farm owners and managers.
- Allowed farm members with valid membership to read crops.
- Enforced field ownership through farm membership authorization.
- Prevented cross-field and cross-farm Crop access.
- Maintained backend validation as the authoritative security boundary.

### Testing

- Added Crop API tests covering:
  - Owner creation
  - Manager creation
  - Worker creation rejection
  - Viewer creation rejection
  - Owner listing
  - Manager listing
  - Worker listing
  - Viewer listing
  - Owner updating
  - Manager updating
  - Worker updating rejection
  - Viewer updating rejection
  - Owner deletion
  - Manager deletion
  - Worker deletion rejection
  - Viewer deletion rejection
  - Cross-farm access protection
  - Input validation
  - Unauthenticated access

### Frontend

- Added responsive Crop management UI using Next.js and Tailwind CSS.
- Added reusable Create/Edit Crop form behavior.
- Added user-friendly validation and API error handling.
- Added Crop management navigation from the Field page.

### Maintenance

- Completed Crop feature implementation across backend and frontend.
- Updated project version to v0.6.0.


## [0.5.0] - 2026-09-15

### Added

- Added Field domain model for managing individual farm fields.
- Added Field status lifecycle:
  - ACTIVE
  - FALLOW
  - INACTIVE
- Added Field-to-Farm relationship.
- Added database migration for the `fields` table.
- Added Field Pydantic schemas for creation, updates, and responses.
- Added Field repository layer.
- Added Field service layer.
- Added Field API endpoints for:
  - Creating fields
  - Listing fields
  - Retrieving a field
  - Updating fields
  - Deleting fields
- Added Field frontend types and API client.
- Added Field management page.
- Added Field creation and editing functionality.
- Added Field deletion functionality.
- Added Field status display.
- Added responsive Field management UI using Next.js and Tailwind CSS.

### Security

- Restricted Field creation, updating, and deletion to farm owners and managers.
- Allowed authorized farm members to view fields.
- Enforced farm membership before allowing Field access.
- Prevented users from accessing fields belonging to farms where they are not members.
- Added field-to-farm ownership checks for individual Field operations.
- Maintained backend authorization as the authoritative security boundary.

### Validation

- Added Field name length validation.
- Added positive `area_hectares` validation.
- Added maximum area validation.
- Added soil type length validation.
- Added description length validation.
- Added Field status validation.

### Testing

- Added Field API tests covering:
  - Owner field creation
  - Manager field creation
  - Worker creation rejection
  - Viewer creation rejection
  - Owner field listing
  - Manager field listing
  - Worker field listing
  - Viewer field listing
  - Field retrieval
  - Field updating
  - Field deletion
  - Cross-farm access protection
  - Input validation
  - Unauthenticated access

### Frontend

- Added Field management navigation from the Farm management interface.
- Added responsive Field cards and management controls.
- Added Field status badges.
- Added Field information display including:
  - Field name
  - Area
  - Soil type
  - Status
  - Description
- Added navigation from Fields to Crop management.

### Maintenance

- Completed Field management implementation across backend and frontend.
- Established the Field foundation for the Crop management module.


## [0.4.0] - 2026-09-13

### Added

- Added FarmMembership domain model.
- Added FarmRole enumeration.
- Added OWNER, MANAGER, WORKER and VIEWER roles.
- Added farm membership database migration.
- Added automatic OWNER membership when creating a farm.
- Added farm member repository.
- Added farm member service.
- Added farm member API endpoints.
- Added member listing.
- Added member addition.
- Added member role management.
- Added member removal.
- Added frontend farm-member types.
- Added frontend membership API client.
- Added farm members management UI.

### Security

- Added server-side farm membership authorization.
- Restricted member management to farm owners.
- Prevented managers, workers and viewers from modifying memberships.
- Prevented removal or reassignment of the farm owner.
- Prevented duplicate farm memberships.
- Farm membership access remains protected by authentication.

### Testing

- Added farm membership authorization tests.
- Added role permission tests.
- Added duplicate membership tests.
- Added owner protection tests.
- Added frontend lint and production build checks.


## [0.3.0] - 2026-09-21

### Added

- Added Farm domain model.
- Added Farm database migration.
- Added Farm creation API.
- Added Farm listing API.
- Added Farm retrieval API.
- Added Farm update API.
- Added Farm deletion API.
- Added Farm service layer.
- Added Farm repository.
- Added Farm request and response schemas.
- Added farm ownership authorization.
- Added frontend Farm types.
- Added frontend Farm API client.
- Added My Farms page.
- Added farm creation form.
- Added farm listing UI.
- Connected dashboard farm count to the backend.

### Security

- Farm resources are protected by authentication.
- Farm access is restricted to the authenticated farm owner.
- Users cannot access another user's farm by changing the farm ID.
- Unauthorized farm resources return a non-disclosing 404 response.
- Farm ownership is enforced server-side rather than relying on frontend restrictions.

### Testing

- Added Farm API test coverage.
- Added ownership authorization test coverage.
- Added validation tests for Farm input.
- Verified frontend production build.


## [0.2.1] - 2026-08-28

### Added

- Added server-side refresh token sessions.
- Added refresh token hashing.
- Added refresh token rotation.
- Added refresh token revocation.
- Added logout endpoint.
- Added refresh endpoint.
- Added authentication API client to Next.js.
- Added login page.
- Added registration page.
- Added authenticated dashboard.
- Added frontend authentication types.
- Added frontend environment configuration.

### Changed

- Changed refresh tokens from long-lived JWTs to server-tracked opaque tokens.
- Updated authentication service to support token rotation.
- Updated frontend architecture to communicate with the FastAPI API.

### Security

- Refresh tokens are stored as SHA-256 hashes.
- Refresh tokens can be revoked.
- Refresh tokens are rotated after use.
- Authentication secrets remain environment-based.
- Passwords continue to use Argon2 hashing.
- Frontend does not receive password hashes.

## [0.2.0] - 2026-08-28

### Added

- Added user registration.
- Added user login.
- Added JWT access tokens.
- Added JWT refresh tokens.
- Added authenticated `/me` endpoint.
- Added Argon2 password hashing.
- Added authentication configuration.
- Added authentication dependencies.
- Added user repository.
- Added authentication service.
- Added login and registration schemas.
- Added account activation status.
- Added authentication unit tests.

### Changed

- Updated the User model with `is_active`.
- Updated application configuration to support JWT settings.
- Updated API version configuration to `0.2.0`.

### Security

- Passwords are never stored in plaintext.
- Password hashes are never returned through API responses.
- Access tokens are short-lived.
- Authentication errors avoid unnecessarily revealing account information.
- JWT secrets are loaded from environment variables.
- Authentication endpoints validate incoming data.

## [0.1.1] - 2026-08-28

### Added

- Added Docker Compose PostgreSQL development environment.
- Added FarmRole enum.
- Added database health check configuration.
- Added automated API health test.
- Added database schema constraints.
- Added farm membership uniqueness constraint.
- Added database indexes for farm memberships.
- Added positive-value validation for farm and field areas.
- Added application version module.

### Changed

- Improved farm and field measurement precision.
- Improved timestamp handling.
- Updated farm membership roles to use a controlled enum.
- Standardized local PostgreSQL development around Docker.

### Security

- Kept database credentials outside source-controlled files.
- Added `.env.example` for safe environment configuration.

## [0.1.0] - 2026-08-27

### Added

- Initialized AgriCore repository.
- Created monorepo structure.
- Added FastAPI backend.
- Added Next.js frontend.
- Added Python virtual environment.
- Added PostgreSQL development database.
- Added SQLAlchemy.
- Added Alembic migrations.
- Created initial User model.
- Created Farm model.
- Created FarmMembership model.
- Created Field model.
- Added API health-check endpoint.
- Added initial project documentation.
- Added Git configuration.





