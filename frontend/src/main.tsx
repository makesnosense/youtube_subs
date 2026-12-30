import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "../../backend/static/style.css";
import "./feed.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
