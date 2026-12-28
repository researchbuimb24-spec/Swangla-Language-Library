# Administrator & Researcher Onboarding Guide (v0.7.0)

No default accounts, sample users, or hardcoded passwords exist in this repository.

## 1. Initial Administrator Creation
Set `SWANGLA_ADMIN_PASSWORD` in your environment (or enter interactively via hidden prompt):
```powershell
$env:SWANGLA_ADMIN_PASSWORD = "<strong-password-at-least-8-chars>"
python -m swangla.cli init-admin --username lead_admin --user-id admin-001
Remove-Item Env:SWANGLA_ADMIN_PASSWORD
```
`bootstrap_admin()` refuses to create a second administrator if one already exists.

## 2. Creating Researchers, Reviewers, and Contributors
```powershell
python -m swangla.cli create-user --user-id res-001 --username researcher1 --role researcher
python -m swangla.cli create-user --user-id rev-001 --username reviewer1 --role reviewer
python -m swangla.cli create-user --user-id con-001 --username contributor1 --role community_contributor
```
*(Prompts interactively for password using `getpass`, or reads `SWANGLA_NEW_USER_PASSWORD`.)*

## 3. Roles & Permissions
| Role | Dictionary Read | Submit | Review / Decide | `community_verified` | `documented` | Promotion Execute / Rollback | User Mgmt |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `admin` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `researcher` | ✅ | ✅ | Read | — | ✅ | Preview | — |
| `reviewer` | ✅ | ✅ | ✅ | ✅ | — | Preview | — |
| `community_contributor` | ✅ | ✅ | — | — | — | — | — |

## 4. Password Reset & Account Deactivation
```powershell
python -m swangla.cli reset-password --user-id rev-001 --actor admin-001
python -m swangla.cli deactivate-user --user-id rev-001 --actor admin-001
```
Both actions **immediately revoke all active session tokens** and log an entry to `auth_audit_log`.
