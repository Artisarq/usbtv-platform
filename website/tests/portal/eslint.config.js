// ESLint (configuracion plana) para el JavaScript del portal: navegador, sin dependencias.
const globals = require("globals");
module.exports = [
  { files: ["**/*.js"], languageOptions: { ecmaVersion: 2018, sourceType: "script", globals: { ...globals.browser } },
    rules: { "no-unused-vars": "error", "no-undef": "error", eqeqeq: "error", "no-var": "off", strict: ["error", "function"] } },
];
