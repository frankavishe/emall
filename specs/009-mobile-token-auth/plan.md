# Implementation Plan: Mobile Token Mode

**Branch**: `feature/mobile-token-auth` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

## Summary
Add an opt-in mode, triggered by the `X-Client: mobile` header, to the token handling in `apps/accounts/views.py`. All refresh-token placement already goes through `TokenResponseMixin`, so the change is three helper methods plus a handful of call-site swaps in the register, login, refresh and logout views. The web cookie flow is untouched.

## Technical Context
**Language/Version**: Python 3.12, Django 5.1, DRF 3.15, djangorestframework-simplejwt
**Testing**: pytest (`backend/tests/accounts`)
**Scope**: one view module, one new test module, `.env.example`, and a constitution amendment.

## Constitution Check
| Principle | Assessment | Status |
|---|---|---|
| I. Role Separation | No permission changes. | PASS |
| II. Vendor Approval Gate | Not touched. | PASS |
| III. Data & Payment Security | Amended to **v1.3.0**: native clients sending `X-Client: mobile` may receive and send the refresh token in JSON bodies, and must store it only in OS secure storage. Browsers keep the httpOnly cookie. Rotation and blacklisting are unchanged. | PASS (with amendment) |
| IV. Real Core, Mocked Edges | Real auth, nothing mocked. | PASS |
| V. Spec-Driven, Staged | specify → plan → tasks; one reviewable chunk; tests run. | PASS |
| VI. Simplicity | Three helpers in the existing mixin; no new app or endpoint. | PASS |

## Design
- `TokenResponseMixin.is_mobile_client(request)` checks `request.headers.get("X-Client", "").strip().lower() == "mobile"`.
- `TokenResponseMixin.attach_refresh(request, response, refresh)`:
  - mobile: `response.data["refresh"] = refresh`
  - web: `set_refresh_cookie(response, refresh)`
- `TokenResponseMixin.read_refresh(request)`:
  - mobile: `request.data.get("refresh")`, or `None` if it isn't a string
  - web: the cookie
- `LogoutView` clears the cookie only for web.
- `merge_guest_cart` (called after login and customer registration) is unchanged. It reads the guest-cart cookie, which mobile clients won't have in phase 001.

## Files
- `backend/apps/accounts/views.py`
- `backend/tests/accounts/test_mobile_token_mode.py` (new)
- `backend/.env.example`
- `.specify/memory/constitution.md` (v1.3.0)
