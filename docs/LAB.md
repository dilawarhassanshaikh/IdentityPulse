# Authorized M365 / Entra lab setup

Use a dedicated test tenant, not a production tenant. Do not send your password, device code, MFA code, access token or client secret to anyone. This tool never requests credentials directly.

1. In https://entra.microsoft.com select the intended test directory.
2. App registrations > New registration. Name it IdentityPulse-Lab, select single tenant and register.
3. Authentication > Advanced settings > Allow public client flows: Yes. Follow your security team's policies; do not weaken Conditional Access to permit sign-in.
4. API permissions > Microsoft Graph > Delegated permissions. Add User.Read.All, RoleManagement.Read.Directory, Application.Read.All, Policy.Read.All, AuditLog.Read.All. Have an authorized administrator review and consent where required. These are broad read permissions; the signed-in user's actual roles and tenant licensing also govern access. No write permissions or client secret are needed.
5. Note the Directory (tenant) ID and Application (client) ID. These IDs are not passwords but should still stay out of public reports.
6. On your machine from the repository root, run:

```powershell
py -m pip install -r requirements-live.txt
$env:IDENTITYPULSE_TENANT_ID = "YOUR_TEST_TENANT_ID"
$env:IDENTITYPULSE_CLIENT_ID = "YOUR_LAB_APP_CLIENT_ID"
py -m identitypulse snapshot
```

The terminal shows Microsoft's device sign-in instructions. Enter the code yourself at the Microsoft URL and select the test account. If blocked, stop and consult the tenant admin; do not bypass sign-in safeguards. The report goes to private-output/report.json. Missing access or failed collection yields an unknown-health report, not a compliant report.

For the audit-triggered mode:

```powershell
py -m identitypulse watch --interval 60 --reconcile-seconds 600
```

Optional: specify the object ID of a dedicated baseline Conditional Access policy with `--baseline-policy YOUR_POLICY_ID`. Never modify a real enforcement policy just to test this project.

## Controlled validation

- Start with a snapshot. Record assessment totals and timings locally.
- Create an isolated test app registration with an approved owner. Remove that owner only if the lab admin authorizes it and the app has no production dependency. Verify NHI-001 flags it; restore the owner and verify clearance.
- Use an isolated test user and an approved noncritical role assignment to check ID-001 only if safe and authorized. Do not add Global Administrator, lower tenant security or lock yourself out.
- For expiry checks, use synthetic fixtures rather than creating secrets solely for the test.
- For CA-001, only use an isolated designated lab policy with no impact on access; otherwise use the offline demo.
- Record actual timestamps, data freshness, permission errors and unexpected findings. No automatic writes are performed.

After testing, revoke unused consent, remove the dedicated app registration if no longer needed, and delete or securely retain local private outputs. Do not commit outputs to GitHub.
