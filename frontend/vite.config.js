import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
export default defineConfig({plugins:[react()],server:{host:"127.0.0.1",proxy:{"/api":"http://127.0.0.1:8000","/admin":"http://127.0.0.1:8000","/media":"http://127.0.0.1:8000"}},test:{globals:true,environment:"jsdom",setupFiles:"./src/tests/setup.js",coverage:{provider:"v8",all:true,include:["src/**/*.{js,jsx}"],exclude:["src/tests/**"],thresholds:{lines:85,functions:85,branches:80,statements:85}}}});
