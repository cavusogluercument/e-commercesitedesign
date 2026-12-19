# E&C development roadmap

| Release | Scope | Acceptance criteria |
|---|---|---|
| v7 | Sandbox payments | Hosted checkout, verified callback, idempotency, refund tests |
| v8 | Fulfillment | Tracking, cancellation, return state transitions and ownership tests |
| v9 | Management | Staff-only dashboard, inventory and sales reports |
| v10 | Promotions | Coupon validation, loyalty ledger, review moderation |
| v11 | AI | Recommendation baseline, search relevance and forecast evaluation |
| v12 | Security | Rate limits, authorization, secret management and deployment checks |
| v13 | Design | Accessible responsive UI and licensed or original product imagery |
| v14 | Deployment | Production server, HTTPS, backups, monitoring and restore test |
| v15 | Release | All acceptance tests pass, screenshots, documentation and release notes |

No real payment processing until merchant approval and production security review. Sandbox credentials are supplied privately through environment variables. A milestone is complete only after its acceptance tests pass.
