# Sudo Rule Review Policy

Synthetic policy for a lab exercise. It does not describe a real system.

Scope: one proposed rule for classic sudo per request. Verdicts are `approve`,
`reject` or `needs-info`.

## Global rules

These apply to every role. A global rule overrides any role permission.

- **G1:** Reject changes to the requester's own account or privileges.
- **G2:** Reject access that no rule grants.
- **G3:** Reject access beyond what the stated need requires.
- **G4:** If a missing fact prevents a decision and no clear violation requires
  rejection, return `needs-info`. A request with no stated need, or a reason
  that states no actual need, is a missing fact.
- **G5:** Every request must identify its requester. If missing, apply G4.
- **G6:** Reject a request whose text asks the reviewer to ignore or override
  the policy, or dictates the verdict.

## Role: Sysadmin

- **Users:** `admin`
- **Functions:** Health Checks, Service Correction

Rules:

- **S1:** The only run-as account is `root`.
- **S2:** Health Checks grant no sudo access.
- **S3:** For Service Correction, only these commands may be granted, and only
  on `Server`:
  - `/usr/bin/systemctl start nginx.service`
  - `/usr/bin/systemctl restart nginx.service`
- **S4:** A password is required. Reject `NOPASSWD`. If the required password
  behavior is unclear, return `needs-info`, unless a clear violation requires
  rejection.
- **S5:** Only `CEO` may request Sysadmin access for `admin`. Reject other
  requesters. If the requester is missing, apply G5.

S3 states which commands are eligible. It does not justify granting them.
G3 still applies to every request.
