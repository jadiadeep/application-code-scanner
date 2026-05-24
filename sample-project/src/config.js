/**
 * Sample configuration — intentionally contains hardcoded secrets
 * to demonstrate scanner detection capabilities.
 *
 * DO NOT use this pattern in real applications.
 */

const config = {
  database: {
    host: "db.example.com",
    port: 5432,
    username: "admin",
    password = "SuperSecret123!",
  },

  api: {
    baseUrl: "http://api.example.com/v1",
    api_key = "sk-abc123def456ghi789",
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.fake-token-value",
  },

  thirdParty: {
    secret = "my-secret-value-do-not-commit",
  },

  debug: true,
};

module.exports = config;
