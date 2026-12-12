# CaterAgain

Catering supplier rating app for corporate event teams. Office managers maintain a private supplier catalog and rate past deliveries. Supplier rankings are planned to be implemented.

## What runs locally

| Component | Role |
| --- | --- |
| Kong | Routes API and Swagger requests on port `8000`. |
| Supplier Catalog | Lets office managers add, find, and update suppliers in their company's catalog. |
| Delivery Evaluations | Verifies supplier access through Catalog before saving delivery ratings for the caller's company. |
| PostgreSQL | Stores data in the `catalog`, `evaluations`, and `keycloak` schemas. |
| Keycloak | Authenticates office managers and includes their assigned `company_id` in access tokens. The Admin Console is on port `8081`. |

## Start the stack

Install Docker with Compose. From the repository root, create a `.env` file with the following values and replace the password placeholders.

```dotenv
POSTGRES_DB=suppliercatalog
POSTGRES_USER=postgres
POSTGRES_PASSWORD=replace-with-local-database-password
KEYCLOAK_ADMIN_USERNAME=admin
KEYCLOAK_ADMIN_PASSWORD=replace-with-local-admin-password
```

Keep `.env` out of Git. Use placeholders in `.env.example`.

```sh
docker compose up -d --build
docker compose ps
```

- [Supplier Catalog Swagger](http://127.0.0.1:8000/suppliers/docs)
- [Delivery Evaluations Swagger](http://127.0.0.1:8000/evaluations/docs)
- [Keycloak Admin Console](http://127.0.0.1:8081/admin/)

When PostgreSQL initializes a fresh data volume, the scripts in [`postgres/init/`](postgres/init/) create the schemas. Catalog and Evaluations create their tables at startup. Keycloak imports the realm from [`keycloak/configs/cater-again-realm.json`](keycloak/configs/cater-again-realm.json) when the realm is first created.

### Database upgrades

For an existing deployment, apply pending database changes before starting the updated services. PostgreSQL runs the initialization scripts only when it initializes an empty data directory. If an existing database lacks the `evaluations` schema, apply [`03-create-evaluations.sql`](postgres/init/03-create-evaluations.sql) before starting Delivery Evaluations.

Review the scripts in [`postgres/migrations/`](postgres/migrations/) against your current schema. If you’re adding company scoping to existing supplier records, map each record to its actual company before enforcing the `company_id` constraint. The supplied backfill uses a demo company ID and must be adapted for existing company data.

## Set up demo users

Sign in to the Keycloak Admin Console with the admin credentials from `.env` and select the **cater-again** realm.

1. Under **Realm settings → User profile**, check that the `company_id` attribute is enabled, required in the admin context, and viewable and editable by admins only.
2. Under **Clients → cater-again-client → Client scopes → cater-again-client-dedicated → Mappers**, check that a **User Attribute** mapper adds `company_id` as a string claim to access tokens and that an **Audience** mapper adds `cater-again-client` to the access token audience. Add either mapper if it’s missing.
3. Under **Users**, create the demo accounts below. Give each user a first name, last name, unique demo email, and a local demo password with **Temporary** turned off.

| Username | Company ID |
| --- | --- |
| `manager-a` | `company-a` |
| `manager-b` | `company-b` |

## Authorize in Swagger

1. Open **PowerShell** in the repository root.
2. Run the token helper and enter the password you set for `manager-a`.

   ```powershell
   .\scripts\get-demo-token-manager-a.ps1 -Username manager-a
   ```

   The helper uses the demo client’s Direct Access Grants to request a token from local Keycloak and copies the access token to your clipboard.
3. Open the Swagger page for the service you want to test. Click **Authorize**, paste the token into **Value** without adding `Bearer`, then click **Authorize** and close the dialog.
4. Repeat the Swagger authorization step on the other service’s page when switching between Catalog and Evaluations.

To test Company B, click **Authorize → Logout** in Swagger, rerun the same script with `-Username manager-b`, and paste the new token. If the token expires, run the helper again and replace it in Swagger.

## Use the supplier API

Open [Supplier Catalog Swagger](http://127.0.0.1:8000/suppliers/docs) and authorize as `manager-a`.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/suppliers/create` | Add a supplier to your company’s catalog. |
| GET | `/suppliers/list` | List suppliers with optional `offset` and `limit`. |
| GET | `/suppliers/search?name=cater` | Find suppliers by a case-insensitive partial name. |
| GET | `/suppliers/{supplier_id}` | Retrieve a supplier by ID. |
| PATCH | `/suppliers/{supplier_id}` | Update selected supplier fields. |

Example body for **POST `/suppliers/create`**:

```json
{
  "name": "Demo Catering",
  "category": "Food",
  "description": "Lunch catering for company workshops"
}
```

A successful request returns **201 Created**. Keep the supplier ID for the evaluation example.

## Use the evaluations API

Open [Delivery Evaluations Swagger](http://127.0.0.1:8000/evaluations/docs) and authorize as `manager-a`.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/evaluations/create` | Rate a supplier in your company’s catalog. |
| GET | `/evaluations/list` | List up to 100 evaluations for your company in ID order. Pass the last returned ID as `after_id` to fetch the next page. |

Example body for **POST `/evaluations/create`**. Replace `1` with the supplier ID from Catalog.

```json
{
  "supplier_id": 1,
  "rating": 5,
  "comment": "Delivered on time"
}
```

Ratings must be whole numbers from 1 to 5. The comment is optional. A successful request returns **201 Created**. Call **GET `/evaluations/list`** to confirm the evaluation appears.

## Verify company isolation

1. Call either list endpoint without a token. Expect **401 Unauthorized**.
2. Authorize as `manager-a`. Create a supplier and an evaluation for that supplier. Confirm they appear in Company A’s lists.
3. Switch both Swagger pages to `manager-b`. Company A’s supplier should be absent from Catalog’s list and search results, and its evaluation should be absent from the evaluations list.
4. As `manager-b`, request the Company A supplier by ID and try to submit an evaluation for it. Both requests should return **404 Not Found**.

Both services get `company_id` from the validated access token. A valid token without a usable company ID receives **403 Forbidden**.

## Local commands

| Command | Purpose |
| --- | --- |
| `docker compose logs --tail=50 supplier-catalog` | Inspect Catalog startup and request errors. |
| `docker compose logs --tail=50 delivery-evaluations` | Inspect Evaluations startup and request errors. |
| `docker compose logs --tail=50 keycloak` | Inspect Keycloak startup and realm import. |
| `docker compose up -d --build` | Rebuild application images and start the stack. |
| `docker compose down` | Remove containers and the Compose network while retaining the PostgreSQL volume. |

If Docker reports a port bind error, check that host ports `8000` and `8081` are available. If you change Keycloak’s host port, update the expected issuer in both API services and the URL in the token helper. The internal signing-key URL continues to use `keycloak:8080`.