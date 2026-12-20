import { StrictMode } from "react";
import { renderToString } from "react-dom/server";
import App from "./App";

/** Used at build time only, to prerender the Hindi page into dist/index.html. */
export function render() {
  return renderToString(
    <StrictMode>
      <App />
    </StrictMode>,
  );
}
