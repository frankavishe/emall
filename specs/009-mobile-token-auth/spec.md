# Feature Specification: Mobile Token Mode

**Feature Branch**: `feature/mobile-token-auth`

**Created**: 2026-11-30

**Status**: Draft

**Input**: The MangiMall Flutter app (separate repo `emall mobile`, spec `001-foundation-auth`) needs a native-friendly way to hold its session. Today the refresh token travels only as an httpOnly cookie, which suits browsers but not native apps.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Mobile app keeps a secure session (Priority: P1)

The MangiMall mobile app signs a user in and keeps them signed in for up to 7 days. It renews short-lived access silently and ends the session on sign-out. The app does this without a browser cookie jar, holding the renewal credential in the phone's secure storage instead.

**Why this priority**: the mobile app cannot ship sign-in without it.

**Independent Test**: call the login, refresh and logout endpoints with the header `X-Client: mobile` and check that tokens travel in JSON bodies only. Then repeat the same calls without the header and check the browser flow still works exactly as before.

**Acceptance Scenarios**:

1. **Given** a registered user, **When** they log in with `X-Client: mobile`, **Then** the response body contains `access`, `refresh` and `user`, and no refresh cookie is set.
2. **Given** a customer or vendor registration with `X-Client: mobile`, **When** it succeeds, **Then** the body contains `refresh` and no cookie is set.
3. **Given** a valid refresh token, **When** it is posted in the body to `auth/refresh` with `X-Client: mobile`, **Then** a new `access` and a *different* (rotated) `refresh` are returned, and reusing the old token returns `401`.
4. **Given** a refresh token, **When** it is posted to `auth/logout` with `X-Client: mobile`, **Then** the response is `204` and that token can no longer refresh.
5. **Given** a browser client with no header, **When** it uses any auth endpoint, **Then** behaviour is unchanged: cookie only, and no refresh token in any body.
6. **Given** `X-Client: mobile` with only a cookie and no body token, **When** it calls `auth/refresh`, **Then** the response is `401`, because the two modes never mix.

### Edge Cases
- Refresh in mobile mode with no `refresh` in the body returns `401 {"detail": "Refresh token missing."}`.
- Logout in mobile mode with a missing or invalid token still returns `204`, so it is idempotent.
- The header value is case-insensitive (`Mobile` and `MOBILE` both work). Any other value is treated as web.

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: A request MUST be treated as mobile mode only when it carries the header `X-Client: mobile` (case-insensitive value).
- **FR-002**: In mobile mode, login, customer registration and vendor registration MUST return the refresh token in the JSON body as `refresh`, and MUST NOT set the refresh cookie.
- **FR-003**: In mobile mode, refresh MUST read the token from the JSON body field `refresh`, and MUST return both `access` and the rotated `refresh` in the body.
- **FR-004**: In mobile mode, logout MUST blacklist the token sent in the body field `refresh`.
- **FR-005**: Refresh-token rotation and blacklist-after-rotation MUST apply identically in both modes.
- **FR-006**: Web (cookie) behaviour MUST remain byte-for-byte compatible. The existing tests MUST pass unchanged.
- **FR-007**: The development configuration example MUST allow the Android emulator host `10.0.2.2`.

## Success Criteria *(mandatory)*
- **SC-001**: All existing account tests pass unchanged.
- **SC-002**: The new mobile-mode tests cover every acceptance scenario above and pass.

## Assumptions
- **Constitution**: Principle III is amended to v1.3.0 to allow body tokens for native clients that keep them in OS secure storage.
- **Transport**: in production the mobile app talks to `https://api.mangimall.com/api/` over HTTPS.
- **Contract source**: the mobile repo's `specs/001-foundation-auth/contracts/mobile-token-mode.md`.
