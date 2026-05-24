/**
 * Sample Express server — intentionally contains security anti-patterns
 * to demonstrate scanner detection.
 */

const express = require("express");
const cors = require("cors");

const app = express();

// FIXME auth: authentication middleware is missing
app.use(cors({ origin: "*" }));

app.use(express.json());

// Set permissive CORS header manually too
app.use((req, res, next) => {
  res.setHeader("Access-Control-Allow-Origin: *");
  next();
});

// TODO security: add rate limiting before production deployment
app.get("/api/health", (req, res) => {
  res.json({ status: "ok" });
});

// Dangerous: uses eval to parse user input
app.post("/api/calculate", (req, res) => {
  const { expression } = req.body;
  try {
    const result = eval(expression);
    res.json({ result });
  } catch (e) {
    res.status(400).json({ error: "Invalid expression" });
  }
});

// Fetch data from insecure endpoint
app.get("/api/external", async (req, res) => {
  const data = await fetch("http://insecure-api.example.com/data");
  res.json(await data.json());
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
