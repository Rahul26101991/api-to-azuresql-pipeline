# API to Azure SQL Pipeline

An end-to-end cloud and data ingestion pipeline that extracts JSON records from a REST API, normalizes schema variations, and loads them idempotently into an **Azure SQL Database** (`dbo.posts`). Infrastructure is provisioned via **Terraform**, and data ingestion is handled using **Python** (`requests`, `pyodbc`, `ODBC Driver 18`).

---

## Current Architecture

1. **Infrastructure as Code (Terraform)**: Provisions the Azure Resource Group, Azure SQL Server, and Azure SQL Database using `main.tf`, `provider.tf`, and `variables.tf`.
2. **Data Extraction & Normalization (`fetch_api.py`)**: Fetches records from the REST API, handles JSON key variations (`user_id` vs. `userId`, `post_id` vs. `id`), trims whitespace, and filters target records.
3. **Schema Setup & Idempotent Load (`create-table.py`, `load_posts.py`)**: Creates the `dbo.posts` table and performs duplicate-safe inserts using `IF NOT EXISTS` checks.
4. **Repository Security & Hygiene (`.gitignore`)**: Prevents sensitive local files (`.env`, `terraform.tfvars`, `*.tfstate*`, `.terraform/`, `.venv/`) from being committed to version control.

### Planned Roadmap
* **Azure Key Vault Integration**: Replacing local `.env` credentials with runtime secret retrieval from Azure Key Vault.
* **CI/CD Automation (GitHub Actions)**: Automating Terraform validation/deployment and scheduled or event-driven Python ingestion workflows.

---

## Key Trade-offs & Best Recommendations

### 1. Duplicate Handling: `IF NOT EXISTS` vs. Unique Constraints / `MERGE`
* **Current Approach (`IF NOT EXISTS`)**: Simple, readable, and effective for single-threaded runs, though vulnerable to race conditions under concurrent writes.
* **Best Recommendation**: Enforce a `PRIMARY KEY` or `UNIQUE` constraint on `post_id` at the database schema level and use T-SQL `MERGE` or conflict-safe batch upserts for production workloads.

### 2. Provisioning & Execution: Terraform `local-exec` vs. Decoupled Pipeline Steps
* **Trade-off**: Using Terraform `local-exec` provisioners enables single-command deployment (`terraform apply` + script execution), but tightly couples infrastructure state with data ingestion. Re-running data loads should not require invoking Terraform.
* **Best Recommendation**: Keep Terraform strictly responsible for infrastructure provisioning (SQL Server, Database, Key Vault, RBAC) and orchestrate data ingestion separately via **GitHub Actions** or a dedicated scheduler.

### 3. Secret Management: `.env` / `tfvars` vs. Azure Key Vault + OIDC
* **Trade-off**: Local `.env` and `terraform.tfvars` files speed up initial prototyping, but increase credential sprawl risk. Local `terraform.tfstate` also stores sensitive values in plaintext.
* **Best Recommendation**: Store database credentials in **Azure Key Vault**, authenticate workloads using `DefaultAzureCredential` or GitHub Actions OIDC (workload identity federation), and migrate Terraform state to an encrypted remote backend (e.g., Azure Storage with state locking).

---

## OS & Architectural Considerations

* **Cross-OS Portability**: Local development runs on Windows PowerShell with `.venv` and `ODBC Driver 18 for SQL Server`, whereas CI/CD runners typically execute on Linux (`ubuntu-latest`). Paths (`pathlib`), environment variables, and ODBC driver installation steps should remain OS-agnostic.
* **Network & Security Boundaries**: Connections enforce TLS (`Encrypt=yes`, `TrustServerCertificate=no`). Firewall rules must explicitly balance local development IP access with cloud runner connectivity (or private endpoints in production).
* **Separation of Concerns**: Keeping extraction (`fetch_api.py`), DDL (`create-table.py`), and database loading (`load_posts.py`) modular simplifies unit testing, logging, and failure recovery.

---

## Testing Status

### Completed Verification
* **API Extraction & Schema Mapping**: Verified `fetch_api.py` against live endpoints, confirming accurate normalization across `userId`/`user_id` and `id`/`post_id` fields.
* **End-to-End Ingestion**: Executed `load_posts.py` to populate `dbo.posts` (10 rows) and verified data integrity directly in the Azure Portal Query Editor.
* **Idempotency Testing**: Re-ran `load_posts.py` multiple times and confirmed row counts remained stable at `10` with zero duplicate entries.
* **Teardown & Git Hygiene**: Verified clean infrastructure teardown via `terraform destroy` and confirmed via `git status` that secrets and state files remain excluded from Git.

### Upcoming Test Coverage
* **Unit Tests (`pytest`)**: Mock API payloads to test edge cases (`userId` vs. `user_id`, empty responses, malformed records) in isolation.
* **Key Vault Integration Tests**: Validate `SecretClient` authentication and end-to-end database connectivity without `.env` dependencies.
* **GitHub Actions Pipeline Runs**: Validate workflow authentication, secret injection, and automated execution logs.