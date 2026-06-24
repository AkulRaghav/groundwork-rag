# Acme SaaS Platform Documentation

## Getting Started

Welcome to Acme SaaS Platform. This guide will help you set up your account and get started with our product.

To create an account:
1. Visit https://app.acme.io/signup
2. Enter your email address and create a password
3. Verify your email by clicking the link we send you
4. Complete your profile setup

After signing up, you'll be placed on the Free tier automatically. You can upgrade at any time from Settings > Billing.

## Pricing Plans

### Free Plan
- Up to 3 users
- 1 GB storage
- Community support only
- Basic analytics dashboard
- No API access

### Pro Plan ($29/month per user)
- Unlimited users
- 100 GB storage
- Priority email support (24-hour response time)
- Advanced analytics with custom reports
- Full API access
- Webhook integrations
- SSO via SAML 2.0

### Enterprise Plan ($99/month per user)
- Everything in Pro
- Unlimited storage
- Dedicated account manager
- Phone support (4-hour response time)
- Custom SLAs
- On-premise deployment option
- Advanced security: SOC 2, HIPAA compliance
- Custom integrations

## API Reference

### Authentication
All API requests require a Bearer token in the Authorization header:
```
Authorization: Bearer YOUR_API_KEY
```

You can generate API keys from Settings > API Keys. Each key can be scoped to specific permissions.

### Rate Limits
- Free: No API access
- Pro: 1000 requests/minute
- Enterprise: 10,000 requests/minute

If you exceed the rate limit, you'll receive a 429 response with a `Retry-After` header.

### Endpoints

#### GET /api/v1/users
Returns a list of users in your organization.

#### POST /api/v1/projects
Create a new project. Required fields: `name`, `description`.

#### GET /api/v1/analytics/summary
Returns analytics summary for the current billing period.

## Integrations

### Slack Integration
Connect Acme to your Slack workspace to receive notifications about:
- New user signups
- Project milestones
- Billing alerts

Setup: Go to Settings > Integrations > Slack, click "Connect", and authorize the Acme app.

### Webhook Configuration
You can configure webhooks to receive real-time event notifications. Supported events:
- `user.created`
- `project.created`
- `project.completed`
- `invoice.paid`

Webhook payloads are signed with HMAC-SHA256 using your webhook secret.

## Troubleshooting

### Common Issues

**Q: I can't log in after changing my password.**
A: Clear your browser cache and cookies, then try again. If the issue persists, use the "Forgot Password" flow.

**Q: My API key returns 403 Forbidden.**
A: Check that your API key has the required permissions for the endpoint you're calling. Also verify your plan includes API access (Pro or Enterprise only).

**Q: Webhook deliveries are failing.**
A: Ensure your webhook URL is publicly accessible and returns a 200 response within 5 seconds. Check the webhook logs in Settings > Integrations > Webhooks > Delivery Log.

## Data & Security

All data is encrypted at rest (AES-256) and in transit (TLS 1.3). We perform daily backups with 30-day retention. Enterprise customers can request custom backup schedules.

Our platform is SOC 2 Type II certified and HIPAA compliant (Enterprise plan only). We conduct annual third-party penetration testing.

## Contact Support

- **Email:** support@acme.io
- **Phone (Enterprise):** +1-800-ACME-HELP
- **Documentation:** https://docs.acme.io
- **Status page:** https://status.acme.io
