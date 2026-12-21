# PRODUCT REQUIREMENTS DOCUMENT (PRD)

# RIVISOR — AI-Powered Virtual Try-On SaaS Platform

**Document Version:** 1.0  
**Status:** Initial Product Requirements Baseline  
**Product Owner:** RIVISOR  
**Product Type:** Multi-Tenant B2B SaaS  
**Document Purpose:** Product definition, functional requirements, architecture requirements and development planning.

---

# 1. Executive Summary

RIVISOR Virtual Try-On is a multi-tenant, API-first SaaS platform that enables e-commerce merchants to offer customers a real-time AI-powered virtual clothing try-on experience directly through their existing websites.

The platform will allow shoppers to see themselves wearing selected garments through a live camera experience, without physically trying on the clothing.

RIVISOR will own and operate the entire virtual try-on infrastructure, including:

- Customer-facing try-on application.
- Camera access and live video experience.
- Garment catalogue and management.
- AI-powered virtual clothing transformation.
- Session management and authentication.
- Merchant onboarding and administration.
- Usage monitoring and subscription management.
- Infrastructure, processing and scalability.

Merchants will integrate the service into their websites without having to host or maintain the AI application.

The preferred integration will use custom-path reverse proxying, allowing customers to access the experience under the merchant's own domain.

Example:

`https://www.merchant.com/try-on/`

Customers must not be redirected to a RIVISOR-branded domain during the try-on experience.

A subdomain-based integration will be supported as a fallback.

The platform will initially target Western and Indian ethnic clothing, with the architecture designed to support additional garment categories in the future.

# 2. Product Vision

To provide e-commerce businesses with an easily integrable, scalable and secure AI-powered virtual try-on solution that improves the online shopping experience without requiring merchants to build or operate their own AI infrastructure.

## 2.1 Product Objectives

1. Enable merchants to integrate virtual try-on into their existing websites.
2. Provide a continuous live camera-based virtual try-on experience.
3. Support Western and Indian ethnic clothing.
4. Allow customers to try garments from individual product pages or browse the merchant's catalogue.
5. Centralise AI processing and application management within RIVISOR.
6. Support multiple merchants through a secure multi-tenant architecture.
7. Provide subscription-based access and usage-based monitoring.
8. Allow RIVISOR to update and improve the experience without requiring merchants to redeploy their applications for every platform update.

## 2.2 Business Objectives

- Establish a recurring-revenue SaaS business.
- Onboard merchants independently.
- Support configurable subscription plans.
- Monetise AI processing and session consumption.
- Minimise merchant integration and maintenance costs.
- Scale the platform across different e-commerce businesses.

# 3. Target Users and Personas

The platform will have three primary user groups.

## 3.1 RIVISOR Platform Administrator

The RIVISOR administrator manages the entire SaaS platform.

Responsibilities:

- Review merchant registration requests.
- Approve, reject, activate and suspend merchants.
- Configure subscription plans.
- Manage merchant credentials.
- Configure domain mappings.
- Monitor platform usage.
- Monitor AI service health.
- Manage billing and invoices.
- View platform-wide analytics.
- Investigate security and operational issues.

## 3.2 Merchant Administrator

The merchant administrator manages the merchant's integration and product catalogue.

Responsibilities:

- Manage merchant account information.
- Configure website integration.
- Register and manage garments.
- Upload product images.
- Map external product IDs to RIVISOR garment IDs.
- Configure garment eligibility.
- Manage product categories and variants.
- View session consumption.
- Monitor subscription usage.
- Access invoices and reports.

## 3.3 End Customer / Shopper

The shopper uses the virtual try-on experience through the merchant's website.

Responsibilities:

- Open the try-on experience.
- Grant camera permission.
- View their live camera feed.
- Select garments.
- Browse eligible products.
- Switch between garments.
- View AI-generated virtual try-on output.
- Close the experience.

Shoppers will not need to create a separate RIVISOR account.

# 4. Product Scope

## 4.1 In Scope — Initial Product

- Private merchant onboarding.
- Merchant approval and activation.
- Multi-tenant architecture.
- Merchant authentication.
- Custom-path reverse proxy integration.
- Merchant subdomain integration.
- Centrally hosted try-on application.
- Live camera access.
- AI-powered virtual try-on.
- Western clothing support.
- Indian ethnic clothing support.
- Garment catalogue management.
- Product-page integration.
- Catalogue browsing.
- Session creation and management.
- Secure token management.
- Subscription and usage management.
- Merchant dashboard.
- Platform administrator dashboard.
- Monitoring and audit logging.

## 4.2 Out of Scope — Initial Release

The following capabilities are not mandatory for the first release:

- Native Android and iOS applications.
- Physical body measurement guarantees.
- Guaranteed clothing size recommendations.
- Automatic checkout or payment processing on behalf of merchants.
- Merchant-owned AI model hosting.
- Custom AI model training for every merchant.
- Public, unauthenticated access to the RIVISOR try-on platform.
- Automatic integration with every e-commerce platform.
- Social sharing and community features.

These may be considered for subsequent releases.

# 5. User Experience Requirements

## 5.1 Overall Try-On Interface

The customer-facing experience shall provide three primary panels.

**Left Panel — Original Camera View**

- Display the customer's live camera feed.
- Request browser camera permission.
- Maintain the original camera preview.
- Support appropriate camera orientation and mirroring.
- Provide camera error and permission-denied messages.

**Centre Panel — AI Virtual Try-On**

- Display the same customer wearing the selected garment.
- Update the output continuously where supported by the selected AI technology.
- Track the customer's body movements.
- Maintain visual consistency during movement.
- Support garment switching without unnecessarily restarting the camera session.

**Right Panel — Garment Catalogue**

- Display eligible merchant garments.
- Support product thumbnails.
- Display product names and available variants.
- Support category-based browsing.
- Allow customers to select another garment.

The interface must be responsive and support desktop and mobile browsers.

## 5.2 Camera Requirements

- Camera access shall be initiated through the customer's browser.
- The customer must explicitly grant camera permission.
- Camera streams shall be processed through RIVISOR's AI/media infrastructure.
- The camera experience shall be managed by the RIVISOR-hosted application.
- Camera access shall stop when the session is terminated.
- Camera video shall not be stored by default.

## 5.3 Garment Switching

- Customers shall be able to switch garments during an active session.
- Switching garments shall not require a new merchant authentication request.
- The existing authorised session shall be reused.
- The AI processing service shall receive the newly selected garment reference.
- The application shall display appropriate loading and processing states.

# 6. Garment Selection and Entry Modes

The platform shall support two garment entry modes.

Both modes shall be available as standard platform capabilities.

## 6.1 Mode A — Product-Page Integration

This mode allows a customer to initiate virtual try-on from an individual merchant product page.

Example:

`https://www.merchant.com/products/dress-123`

The merchant displays a Try On button.

Expected workflow:

1. Customer opens a product page.
2. Customer clicks Try On.
3. Merchant identifies the selected product and variant.
4. Merchant initiates an authorised RIVISOR session.
5. RIVISOR validates the product reference.
6. Try-on experience opens with the selected garment preloaded.
7. Customer grants camera permission.
8. AI processing begins.

Requirements:

- Support merchant product identifiers.
- Support garment mapping.
- Support product variants.
- Validate garment ownership against the merchant tenant.
- Support direct entry into the try-on application with the selected garment.

## 6.2 Mode B — Catalogue Browsing

This mode allows customers to browse garments within the try-on application.

Expected workflow:

1. Customer opens the merchant's try-on experience.
2. RIVISOR loads the merchant's eligible garment catalogue.
3. Customer browses available garments.
4. Customer selects a garment.
5. RIVISOR loads the selected garment into the AI processing pipeline.
6. The virtual try-on output updates.

Requirements:

- Category-based filtering.
- Product image display.
- Product selection.
- Variant selection where applicable.
- Pagination or lazy loading.
- Tenant-specific catalogue access.
- Availability and eligibility checks.

## 6.3 Common Requirements

Both modes shall use the same:

- Merchant authentication mechanism.
- Session authorisation architecture.
- AI processing infrastructure.
- Camera interface.
- Session lifecycle.
- Usage tracking and billing mechanism.

The merchant shall control which products are eligible for virtual try-on.

# 7. Merchant Onboarding and Management

RIVISOR will provide a controlled merchant onboarding process.

Public access to the try-on service shall not be available.

## 7.1 Merchant Registration

Merchant registration shall capture:

- Business name.
- Business website.
- Business contact information.
- Technical contact information.
- Business category.
- Intended integration method.
- Subscription requirements.

## 7.2 Merchant Approval

The RIVISOR administrator shall be able to:

- Review registration requests.
- Approve merchants.
- Reject applications.
- Request additional information.
- Activate merchants.
- Suspend merchants.
- Deactivate merchant accounts.

Only approved and active merchants may use the platform.

## 7.3 Tenant Provisioning

Each approved merchant shall receive:

- Unique tenant ID.
- Merchant credentials.
- Configured subscription.
- Domain configuration.
- Garment catalogue space.
- Usage tracking configuration.
- Merchant dashboard access.

Every merchant shall have logically isolated resources.

# 8. Merchant Integration Architecture

## 8.1 Preferred Integration — Custom-Path Reverse Proxy

The preferred integration shall use the merchant's existing domain and a dedicated URL path.

Example:

`https://www.myntra.com/try-on/`

The merchant shall configure its reverse proxy to forward relevant requests to RIVISOR-hosted infrastructure.

Expected behaviour:

1. Customer visits the merchant's website.
2. Customer clicks Try On.
3. Browser navigates to the merchant's try-on path.
4. Merchant reverse proxy forwards application requests to RIVISOR.
5. RIVISOR serves the try-on application and associated services.
6. Customer remains on the merchant's domain.

The integration shall not require RIVISOR to host the application on the merchant's servers.

Technical requirements:

- Configurable application base path.
- Reverse proxy compatibility.
- Correct handling of static assets.
- API request routing.
- WebSocket and WebRTC signalling compatibility.
- Appropriate forwarded-header handling.
- Secure session bootstrap.
- Tenant and domain validation.

## 8.2 Fallback Integration — Merchant Subdomain

When custom-path reverse proxying is unavailable, RIVISOR shall support a merchant-specific subdomain.

Example:

`https://tryon.myntra.com/`

Requirements:

- Domain ownership verification.
- DNS configuration.
- TLS certificate provisioning.
- Tenant-to-domain mapping.
- Secure hostname validation.
- Application routing.

## 8.3 Integration Principle

RIVISOR shall host and operate the try-on application, AI infrastructure and internal services.

Merchants shall not be required to host the RIVISOR AI application.

The platform shall support centralised application updates without requiring merchants to install and maintain an npm SDK.

Optional future integrations may include CDN-based JavaScript integration and e-commerce platform plugins.

# 9. Authentication and Security Architecture

## 9.1 Security Model

The platform shall implement a hybrid session authorisation architecture.

The architecture shall separate:

1. Merchant authentication.
2. Shopper session authorisation.
3. Media connection authorisation.

## 9.2 Merchant Authentication

Merchant backends shall authenticate directly with RIVISOR.

Requirements:

- Unique merchant credentials.
- Secure credential storage.
- Server-to-server authentication.
- Credential rotation.
- Credential revocation.
- Subscription validation.
- Rate limiting.
- Authentication audit logging.

Permanent merchant credentials shall never be exposed to the browser.

## 9.3 Shopper Session Authorisation

Expected workflow:

1. Shopper initiates the try-on experience.
2. Merchant backend authenticates with RIVISOR.
3. Merchant backend requests a try-on session.
4. RIVISOR validates merchant status and permissions.
5. RIVISOR creates a unique session.
6. RIVISOR issues temporary session credentials.
7. Merchant securely provides the session bootstrap information to the browser.
8. Browser establishes its authorised connection with RIVISOR.

The browser shall not receive merchant-level credentials.

## 9.4 Token Management

Different credentials shall be used for different purposes.

**Merchant Credentials**

Used for merchant backend authentication.

**Merchant Access Token**

Used for authorised merchant API requests.

**Try-On Session Token**

Used by the shopper's browser for restricted session operations.

**Media Connection Credentials**

Used for authorised media connections.

Requirements:

- Short-lived tokens.
- Restricted permissions.
- Appropriate audience validation.
- Tenant and session association.
- Expiry and revocation.
- Replay protection.
- Secure transmission.
- No permanent credentials in browser storage.

Exact token formats, lifetimes and renewal mechanisms shall be finalised during technical architecture design.

## 9.5 Domain and Origin Security

- Only verified merchant domains shall be authorised.
- Hostname validation shall be performed server-side.
- Browser origin checks shall be implemented as an additional security layer.
- Forwarded headers shall only be trusted from configured proxies.
- Arbitrary tenant identifiers supplied by the browser shall not establish tenant identity.
- Cross-tenant resource access shall be prohibited.

## 9.6 Session Security

Every session shall be associated with:

- Session ID.
- Tenant ID.
- Merchant identity.
- Permitted garment references.
- Session creation time.
- Expiry time.
- Session status.
- Access permissions.

RIVISOR shall support session termination, expiry and revocation.

# 10. Multi-Tenant Architecture

The platform shall support multiple independent merchants on shared SaaS infrastructure.

Each tenant shall have logically isolated:

- Merchant information.
- Garment catalogue.
- Product images.
- Session records.
- Customer references.
- Usage information.
- Subscription details.
- API credentials.
- Analytics and reports.

All resource access shall be validated against the authenticated tenant context.

The architecture shall support tenant-specific configuration without requiring modifications to the core platform code.

# 11. Garment Management

RIVISOR shall provide centralised garment management.

## 11.1 Garment Registration

Merchants shall be able to register garments through:

- Merchant dashboard.
- RIVISOR APIs.

## 11.2 Garment Information

Each garment may contain:

- Internal RIVISOR garment ID.
- Merchant product ID.
- Product name.
- Description.
- Garment category.
- Product images.
- Available colours.
- Available sizes.
- Product variants.
- Eligibility status.
- AI processing metadata.

## 11.3 Garment Categories

Initial categories shall include:

**Western Wear**

- Shirts.
- T-shirts.
- Trousers.
- Jeans.
- Dresses.
- Skirts.
- Jackets.
- Other supported clothing categories.

**Indian Ethnic Wear**

- Sarees.
- Kurtas.
- Kurtis.
- Lehengas.
- Salwar suits.
- Sherwanis.
- Other supported ethnic garments.

Support for each garment category shall be validated against the selected AI processing provider.

## 11.4 Image Processing

RIVISOR shall manage:

- Image upload.
- File validation.
- Format validation.
- Image optimisation.
- Image storage.
- Garment preprocessing.
- AI readiness validation.

# 12. AI and Media Processing Engine

The AI processing engine is the core technology component of the platform.

## 12.1 Functional Requirements

- Support live camera-based virtual try-on.
- Transform the selected garment onto the customer's appearance.
- Maintain body and movement consistency.
- Support garment switching.
- Support different garment categories.
- Return processed visual output.
- Support concurrent sessions.
- Monitor processing latency.
- Handle service failures.

## 12.2 AI Provider Abstraction

RIVISOR shall implement a provider-independent AI integration layer.

The platform shall not tightly couple business logic to a single AI provider.

Requirements:

- Provider-specific adapters.
- Standardised internal request and response contracts.
- Configurable provider selection.
- Provider health monitoring.
- Error handling.
- Usage tracking.
- Provider-specific configuration.

The architecture shall allow future AI provider changes without requiring modifications to every individual platform module.

## 12.3 Media Processing

The media infrastructure shall support:

- Browser-to-RIVISOR communication.
- WebRTC or other suitable real-time transport.
- Signalling.
- Stream lifecycle management.
- Session termination.
- Processing and connection monitoring.

Continuous video traffic should not be routed unnecessarily through merchant backends or ordinary API functions.

## 12.4 AI Quality and Latency

The product shall balance visual realism and processing latency.

Initial engineering targets for evaluation:

| Metric | Initial target |
|---|---|
| Camera capture | 24–30 FPS where supported |
| AI preview | 15–30 FPS target |
| Camera-to-output latency | Under 1 second target |
| Garment switching | Under 3 seconds target |
| Initial session duration | 5 minutes configurable |

These are provisional engineering targets, not guaranteed provider capabilities.

They must be validated through technical proofs of concept.

# 13. Session Management

RIVISOR shall centrally manage try-on sessions.

## 13.1 Session Creation

A session shall be created only after successful merchant authentication and authorisation.

## 13.2 Session Lifecycle

Expected states:

- Created.
- Authorised.
- Connecting.
- Active.
- Processing.
- Completed.
- Expired.
- Failed.
- Terminated.

## 13.3 Session Operations

- Create session.
- Retrieve session status.
- Renew authorised session access where supported.
- Change selected garment.
- Terminate session.
- Revoke session.

## 13.4 Session Monitoring

The platform shall track:

- Session creation.
- Session duration.
- Connection status.
- Processing duration.
- Garment changes.
- Errors.
- Termination reason.
- Resource consumption.

# 14. API Requirements

The platform shall follow an API-first architecture.

All merchant-facing APIs shall be versioned.

Initial illustrative endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /v1/tryon/sessions | Create try-on session |
| GET | /v1/tryon/sessions/{id} | Retrieve session |
| DELETE | /v1/tryon/sessions/{id} | Terminate session |
| POST | /v1/garments | Register garment |
| GET | /v1/garments | Retrieve garment catalogue |
| GET | /v1/garments/{id} | Retrieve garment |
| PATCH | /v1/garments/{id} | Update garment |
| DELETE | /v1/garments/{id} | Remove garment |
| GET | /v1/usage | Retrieve merchant usage |

Additional API groups shall be defined for:

- Merchant authentication.
- Domain management.
- Subscription management.
- Billing.
- Analytics.
- Product mapping.
- Session bootstrap.
- Media signalling.

All APIs shall enforce authentication, authorisation, validation and tenant isolation.

# 15. Merchant Portal

RIVISOR shall provide a merchant-facing dashboard.

## 15.1 Dashboard

Display:

- Merchant account status.
- Subscription information.
- Total try-on sessions.
- Active sessions.
- Usage consumption.
- Remaining quotas.
- Recent activity.

## 15.2 Garment Management

- Add garment.
- Upload images.
- Edit garment.
- Delete garment.
- Manage categories.
- Manage variants.
- Enable or disable try-on eligibility.
- Map merchant product IDs.

## 15.3 Integration Management

- View integration instructions.
- Register domains.
- Verify domains.
- View integration status.
- Manage credentials.
- Rotate credentials.
- View integration logs.

## 15.4 Billing and Subscription

- View current subscription.
- View usage.
- View invoices.
- View payment history.
- Request plan changes.

# 16. RIVISOR Platform Administration

The platform administrator shall have centralised control.

## 16.1 Merchant Management

- View merchants.
- Approve merchants.
- Reject merchants.
- Activate merchants.
- Suspend merchants.
- Deactivate merchants.
- View tenant information.

## 16.2 Subscription Management

- Create plans.
- Configure quotas.
- Configure pricing.
- Assign subscriptions.
- Change subscriptions.
- Suspend access for policy or billing violations.

## 16.3 Platform Monitoring

- Total merchants.
- Active merchants.
- Concurrent sessions.
- AI processing consumption.
- Infrastructure consumption.
- Error rates.
- Service health.
- Provider availability.

## 16.4 Security Administration

- Credential revocation.
- Session revocation.
- Domain management.
- Audit log review.
- Suspicious activity monitoring.

# 17. Subscription and Billing

The platform shall support configurable subscription plans.

Possible billing dimensions:

- Monthly subscription.
- Number of try-on sessions.
- Session duration.
- AI processing consumption.
- Additional usage.
- Merchant-specific pricing.

The final pricing model shall be determined through commercial research and AI infrastructure cost analysis.

The platform shall support:

- Plan assignment.
- Quota enforcement.
- Usage calculation.
- Billing periods.
- Invoice generation.
- Subscription renewal.
- Suspension and reactivation.

# 18. Privacy and Data Protection

Privacy shall be a core architectural requirement.

## 18.1 Camera Privacy

- Camera permission shall be obtained through the browser.
- Camera video shall not be stored by default.
- Camera access shall stop when the experience ends.
- Optional recording or retention shall require appropriate explicit consent.

## 18.2 Data Isolation

Merchant data shall be isolated from other tenants.

## 18.3 Data Retention

Retention policies shall be defined separately for:

- Merchant information.
- Garment images.
- Session metadata.
- Generated visual content.
- Operational logs.
- Security audit records.

## 18.4 Security Compliance

The platform shall be designed with appropriate security controls, encryption, access management, auditability and applicable privacy requirements.

Applicable legal and regulatory requirements shall be assessed before commercial launch.

# 19. Non-Functional Requirements

## 19.1 Scalability

- Support multiple merchants.
- Support concurrent try-on sessions.
- Scale AI processing independently.
- Scale media infrastructure independently.
- Scale API services independently.
- Support horizontal scaling where appropriate.

## 19.2 Performance

- Minimise session startup time.
- Minimise camera-to-output latency.
- Minimise garment switching time.
- Avoid unnecessary network requests.
- Optimise image delivery.
- Support efficient media transport.

## 19.3 Availability

The platform shall define availability targets before production launch.

AI provider outages and media service failures shall be monitored and handled gracefully.

## 19.4 Maintainability

- Modular architecture.
- Separation of business logic and provider integrations.
- Versioned APIs.
- Centralised configuration.
- Structured logging.
- Automated testing.
- CI/CD.

## 19.5 Browser Compatibility

The initial release shall target modern desktop and mobile browsers that support the required camera and media APIs.

Exact browser and device support shall be validated during testing.

# 20. High-Level Technical Architecture

The platform shall follow a modular, API-first architecture.

Major logical components:

1. API Gateway.
2. Merchant Authentication.
3. Tenant Management.
4. Domain and Integration Management.
5. Garment Management.
6. Try-On Session Management.
7. AI Provider Integration.
8. Media Processing.
9. Usage and Billing.
10. Analytics and Monitoring.
11. Merchant Portal.
12. Platform Administration Portal.

## 20.1 Control Plane

Responsible for:

- Merchant authentication.
- Tenant management.
- Session creation.
- Permissions.
- Domain management.
- Subscription management.
- Usage and billing.
- Administration.

## 20.2 Data Plane

Responsible for:

- Browser media connections.
- Camera stream processing.
- AI virtual try-on.
- Generated output delivery.
- Media session lifecycle.

The control plane and data plane shall be independently scalable.

## 20.3 Deployment

The platform shall support cloud deployment using AWS or Azure.

Final infrastructure selection shall follow technical validation, cost analysis and AI provider compatibility assessment.

The architecture shall avoid unnecessary dependency on a specific cloud provider.

# 21. Testing and Acceptance Criteria

The platform shall undergo functional, security, performance and integration testing.

## 21.1 Merchant Onboarding

- Unapproved merchants cannot create sessions.
- Approved merchants can authenticate.
- Suspended merchants cannot create new sessions.
- Merchant credentials can be rotated and revoked.

## 21.2 Domain Integration

- Custom-path integration works through a merchant reverse proxy.
- The browser remains on the merchant's domain.
- Subdomain integration works as a fallback.
- Unverified domains cannot access merchant-specific services.

## 21.3 Session Security

- Invalid credentials are rejected.
- Expired session tokens are rejected.
- Revoked sessions cannot continue accessing protected resources.
- Tokens cannot access another tenant's resources.
- Permanent merchant secrets are not exposed in browser code.

## 21.4 Camera Experience

- Camera permission is requested.
- Permission denial is handled gracefully.
- The camera feed is displayed.
- Session termination stops camera access.

## 21.5 Garment Catalogue

- Merchant garments are displayed correctly.
- Customers can select garments.
- Product-page integration preselects the correct garment.
- Catalogue browsing displays eligible garments.
- Cross-tenant garment access is rejected.

## 21.6 AI Processing

- Selected garments are processed correctly.
- Output quality is evaluated.
- Garment switching works.
- Session failures are handled gracefully.
- Latency targets are measured under representative loads.

## 21.7 Billing

- Usage is recorded against the correct merchant.
- Subscription quotas are enforced.
- Usage reports match session records.

# 22. Future Roadmap

Potential future enhancements:

- Shopify integration.
- WooCommerce integration.
- Magento integration.
- Dedicated merchant plugins.
- CDN-based JavaScript SDK.
- Advanced analytics.
- AI-assisted product recommendations.
- Personalised styling.
- Multiple garment combinations.
- Additional garment categories.
- Mobile application support.
- Regional AI infrastructure.
- Merchant-specific customisation.
- Advanced subscription and pricing models.

# 23. Open Decisions and Technical Validation

The following items require further investigation before implementation.

| Area | Decision required |
|---|---|
| AI provider | Select provider after testing live try-on quality, latency and pricing |
| Indian ethnic wear | Validate sarees, lehengas, kurtas and other garment categories |
| Media infrastructure | Select WebRTC/media infrastructure |
| Cloud provider | Select AWS, Azure or a hybrid approach |
| Token strategy | Finalise token formats, lifetimes, scopes and renewal |
| Session bootstrap | Finalise secure browser credential delivery |
| Database | Select relational and caching technologies |
| Storage | Select garment and generated-content storage |
| Subscription | Finalise commercial pricing and metering |
| Performance | Validate latency and concurrency targets |
| Privacy | Finalise retention and consent policies |
| Merchant integration | Define reverse-proxy configuration templates |

# 24. Product Principles and Final Decisions

The following decisions form the baseline for the product.

1. RIVISOR Virtual Try-On shall be a private, merchant-enrolled SaaS platform.
2. Only approved merchants may access the service.
3. Every merchant shall have an isolated tenant identity.
4. RIVISOR shall host and operate the complete try-on application and AI infrastructure.
5. Custom-path reverse proxying shall be the preferred merchant integration method.
6. Merchant subdomain integration shall be supported as a fallback.
7. Customers shall remain on the merchant's domain during the try-on experience.
8. RIVISOR shall manage the camera interface and garment catalogue experience.
9. Customers shall access their device camera through browser permissions.
10. Merchants shall provide and manage their eligible product data through RIVISOR.
11. Both product-page integration and catalogue-browsing modes shall be supported.
12. Merchant authentication shall happen server-to-server.
13. Shopper sessions shall use restricted, short-lived credentials.
14. Browser-to-AI/media communication shall be direct wherever technically supported.
15. Merchant secrets shall never be exposed to the browser.
16. Camera video shall not be retained by default.
17. AI provider integration shall be abstracted to avoid vendor lock-in.
18. AI processing, session management and control-plane services shall be independently scalable.
19. Usage and billing shall be tracked independently for every merchant.
20. Centralised platform updates shall not require merchants to redeploy their applications for routine RIVISOR-side changes.

---

**End of Product Requirements Document — Version 1.0**
