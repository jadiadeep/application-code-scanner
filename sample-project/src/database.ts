/**
 * Sample database connection — intentionally contains credentials.
 */

interface DbConfig {
  host: string;
  port: number;
  password: string;
}

const dbConfig: DbConfig = {
  host: "production-db.internal.example.com",
  port: 5432,
  password: "Pr0duction-P@ssw0rd!",
};

// TODO security: migrate to environment variable-based config
// temporary bypass of connection pooling limits for load test

export function getConnection() {
  const connectionString = `postgres://admin:${dbConfig.password}@${dbConfig.host}:${dbConfig.port}/app`;
  return connectionString;
}

export default dbConfig;
