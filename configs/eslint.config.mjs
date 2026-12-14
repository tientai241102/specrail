// Chuẩn std-code cho TypeScript/JavaScript. Dùng: eslint -c <đường-dẫn-file-này> <src>
// Cần @typescript-eslint/parser và @typescript-eslint/eslint-plugin trong repo khi lint file .ts/.tsx.
import tsParser from "@typescript-eslint/parser";
import tsPlugin from "@typescript-eslint/eslint-plugin";

export default [
  {
    files: ["**/*.{ts,tsx,js,jsx,mjs,cjs}"],
    ignores: ["**/node_modules/**", "**/dist/**", "**/build/**", "**/coverage/**"],
    languageOptions: { parser: tsParser, ecmaVersion: "latest", sourceType: "module" },
    plugins: { "@typescript-eslint": tsPlugin },
    rules: {
      "max-lines-per-function": ["error", { max: 30, skipBlankLines: true, skipComments: true }],
      "max-depth": ["error", 2],
      "max-lines": ["error", { max: 500 }],
      complexity: ["error", 10],
      "max-params": ["warn", 4],
      "no-console": "error",
      "no-empty": ["error", { allowEmptyCatch: false }],
      "no-unused-vars": "off",
      "@typescript-eslint/no-unused-vars": "error",
      "@typescript-eslint/no-explicit-any": "error",
      "@typescript-eslint/ban-ts-comment": "error",
      "no-restricted-syntax": [
        "error",
        { selector: "TemplateLiteral[quasis.0.value.raw=/\\b(SELECT|INSERT|UPDATE|DELETE)\\b/]", message: "SQL phải parameterized (D1)" },
      ],
    },
  },
  {
    files: ["**/*.{test,spec}.{ts,tsx,js}", "**/tests/**", "**/__tests__/**"],
    rules: { "max-lines-per-function": "off" },
  },
];
