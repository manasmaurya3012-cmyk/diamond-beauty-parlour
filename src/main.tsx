import { StrictMode } from "react";
import { createRoot, hydrateRoot } from "react-dom/client";
import App from "./App";
import "./index.css";

const root = document.getElementById("root")!;
const app = (
  <StrictMode>
    <App />
  </StrictMode>
);

// The production build ships prerendered HTML: hydrate it. In dev, render fresh.
if (root.firstElementChild) hydrateRoot(root, app);
else createRoot(root).render(app);

(window as unknown as { __dbpReady?: boolean }).__dbpReady = true;
