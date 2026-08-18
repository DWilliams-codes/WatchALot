/* eslint-disable no-unused-vars -- core ESLint has no JSX usage awareness. */
import React from "react"; import {createRoot} from "react-dom/client"; import {BrowserRouter} from "react-router-dom"; import App from "./App"; import "./styles.css";
export function mountApp(root=document.getElementById("root")){return createRoot(root).render(<React.StrictMode><BrowserRouter><App/></BrowserRouter></React.StrictMode>)}
const root=document.getElementById("root");if(root)mountApp(root);
