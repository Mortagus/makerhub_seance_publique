// Starts Swagger UI on our OpenAPI schema. A separate file, not an inline
// script, so that the strict CSP (default-src 'self') still applies to /docs.
window.ui = SwaggerUIBundle({
  url: "/openapi.json",
  dom_id: "#swagger-ui",
  deepLinking: true,
});
