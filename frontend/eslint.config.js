import js from "@eslint/js"; import globals from "globals";
export default [js.configs.recommended,{files:["src/**/*.{js,jsx}"],languageOptions:{globals:{...globals.browser,...globals.node},parserOptions:{ecmaVersion:"latest",sourceType:"module",ecmaFeatures:{jsx:true}}},rules:{"no-unused-vars":["error",{argsIgnorePattern:"^_"}]}}];
