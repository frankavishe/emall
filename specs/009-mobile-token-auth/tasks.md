# Tasks: Mobile Token Mode

**Input**: [spec.md](./spec.md), [plan.md](./plan.md). Tracked from the mobile repo as tasks T008–T014 of `emall mobile/specs/001-foundation-auth/tasks.md`.

- [X] M001 Amend `.specify/memory/constitution.md` Principle III → v1.3.0 (native mobile body-token allowance), update the Sync Impact Report and Last Amended
- [X] M002 [P] Write `backend/tests/accounts/test_mobile_token_mode.py` covering spec acceptance scenarios 1–6 and the edge cases; confirm the tests fail before implementation
- [X] M003 Add `is_mobile_client`, `attach_refresh` and `read_refresh` to `TokenResponseMixin` in `backend/apps/accounts/views.py`
- [X] M004 Use the helpers in `RegisterCustomerView`, `RegisterVendorView`, `LoginView`, `RefreshView` and `LogoutView` (cookie cleared only for web); update the module docstring
- [X] M005 [P] `backend/.env.example`: `ALLOWED_HOSTS` includes `10.0.2.2`; add a note on `AWS_S3_CUSTOM_DOMAIN` for device-reachable media
- [ ] M006 Run `pytest tests/accounts` (all green), then the mobile-mode curl check
